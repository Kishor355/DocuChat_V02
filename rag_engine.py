"""
RAG Engine — Retrieval-Augmented Generation pipeline.

Uses local embeddings for indexing and, when selected, an OpenAI-compatible
endpoint for generated answers. The provider, endpoint and model come from
secrets only — no provider or model name appears anywhere in the source or UI.

Optimizations over the original version:
- SINGLE retrieval per question (the old code retrieved twice — once for
  display, once inside the chain — so shown sources could differ from the
  context actually used, and 2x embedding calls were wasted)
- MMR retrieval (diverse, non-redundant chunks) instead of plain similarity
- Conversation memory: follow-up questions are rewritten into standalone
  questions using chat history before retrieval
- Streaming answers token-by-token
- Retry with exponential backoff on transient API failures (429 / 5xx)
- Connection health-check for the sidebar status pill
"""

import logging
import time
import warnings
from typing import Iterator, List, Optional, Tuple

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from openai import OpenAI

from config import Settings, load_settings, require_settings

log = logging.getLogger("docuchat")

# langchain-community is sunset upstream; FAISS still lives there.
warnings.filterwarnings("ignore", message=".*langchain-community.*")
from langchain_community.vectorstores import FAISS  # noqa: E402

# ── Prompts ────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are DocuChat AI, a precise document assistant. Answer questions using ONLY the context from the user's uploaded documents.

Rules:
1. Use only the provided context. Never invent facts, dates, numbers, or names.
2. If the answer is not in the context, reply exactly: "I couldn't find this in the uploaded documents."
3. Cite the source inline like [Source: filename] whenever you use information from a document.
4. Prefer clear markdown: short paragraphs, bullet points for lists, bold for key terms.
5. If the question is ambiguous, answer the most likely interpretation and briefly note the assumption.

Conversation history (for follow-up questions):
{history}

Context:
{context}

Question: {question}

Answer:"""

QA_PROMPT = ChatPromptTemplate.from_template(SYSTEM_PROMPT)

REWRITE_PROMPT = ChatPromptTemplate.from_template(
    """Rewrite the follow-up question as a fully standalone question, using the
conversation history for context. Do not answer it — only rewrite it.
If it is already standalone, return it unchanged.

Conversation history:
{history}

Follow-up question: {question}

Standalone question:"""
)

# Words that usually signal a follow-up needing history.
_FOLLOW_UP_MARKERS = (
    "it", "that", "this", "them", "those", "these", "its", "their",
    "the same", "what about", "how about", "and ", "also", "more",
    "else", "again", "previous", "above", "earlier",
)


def _looks_like_follow_up(question: str) -> bool:
    """Heuristic: short questions / questions with pronouns need history."""
    q = question.strip().lower()
    if len(q.split()) <= 6:
        return True
    return any(f" {m} " in f" {q} " or q.startswith(m + " ") for m in _FOLLOW_UP_MARKERS)


def friendly_error(e: Exception) -> str:
    """
    Map raw API exceptions to user-facing text.

    Visitors must never learn which provider/model is behind the app, so the
    message is deliberately generic and never echoes the raw exception (which
    can contain the endpoint URL or model id). The full detail is written to
    the server log, where only the app owner can see it.
    """
    log.warning("AI request failed: %s: %s", type(e).__name__, e)

    msg = str(e)
    low = msg.lower()
    kind = type(e).__name__.lower()

    if "401" in msg or "403" in msg or "invalid api key" in low or "unauthorized" in low:
        return "The AI service rejected its credentials. Please try again later."
    if "404" in msg or "model_not_found" in low or "does not exist" in low:
        return "Sorry — this app is temporarily misconfigured. Please try again later."
    if "429" in msg or "rate limit" in low or "quota" in low:
        return "Too many requests right now. Please wait a moment and try again."
    if "insufficient" in low or "balance" in low:
        return "The AI service is temporarily unavailable. Please try again later."
    if "timeout" in low or "timed out" in low:
        return "The request took too long. Please try again."
    if (
        "connection" in low
        or "connect" in kind
        or "network" in low
        or "ssl" in low
        or "resolve" in low
    ):
        return "The AI service is unreachable right now. Please try again shortly."
    return "Something went wrong while generating an answer. Please try again."


# ── Embeddings ─────────────────────────────────────────────────────

class ApiEmbeddings(Embeddings):
    """
    Embedding wrapper for OpenAI-compatible embedding endpoints.
    Handles the required 'input_type' parameter for asymmetric models
    (query vs passage) and retries transient failures with backoff.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        batch_size: int = 50,
        max_retries: int = 3,
    ):
        self._client = OpenAI(base_url=base_url, api_key=api_key, timeout=60.0)
        self._model = model
        self._batch_size = batch_size
        self._max_retries = max_retries

    def _call_api(self, texts: List[str], input_type: str) -> List[List[float]]:
        """Embed texts in batches, retrying transient errors with backoff."""
        results: List[List[float]] = []
        for i in range(0, len(texts), self._batch_size):
            batch = texts[i : i + self._batch_size]
            last_err: Optional[Exception] = None
            for attempt in range(self._max_retries):
                try:
                    resp = self._client.embeddings.create(
                        input=batch,
                        model=self._model,
                        extra_body={"input_type": input_type, "truncate": "END"},
                    )
                    results.extend([d.embedding for d in resp.data])
                    last_err = None
                    break
                except Exception as e:  # noqa: BLE001 - retry then re-raise
                    last_err = e
                    if attempt < self._max_retries - 1:
                        time.sleep(2 ** attempt)  # 1s, 2s, 4s...
            if last_err is not None:
                raise last_err
        return results

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._call_api(texts, "passage")

    def embed_query(self, text: str) -> List[float]:
        return self._call_api([text], "query")[0]


class LocalEmbeddings(Embeddings):
    """
    On-device embeddings via sentence-transformers.

    The model (~90 MB for MiniLM) downloads once on first use, then is
    cached. No API key, no per-call cost, and documents never leave the
    machine — a good default for Streamlit Community Cloud.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._inner = None

    def _load(self):
        if self._inner is None:
            try:
                from langchain_huggingface import HuggingFaceEmbeddings
            except ImportError as e:  # pragma: no cover - dependency guard
                raise RuntimeError(
                    "Local embeddings need `langchain-huggingface` and "
                    "`sentence-transformers`. Install the project requirements."
                ) from e
            try:
                self._inner = HuggingFaceEmbeddings(
                    model_name=self.model_name,
                    model_kwargs={"device": "cpu"},
                    encode_kwargs={"normalize_embeddings": True},
                )
            except Exception as e:  # noqa: BLE001 - surface a useful message
                raise RuntimeError(
                    f"Could not load the local embedding model "
                    f"'{self.model_name}'. The first run needs internet to "
                    f"download it. Details: {e}"
                ) from e
        return self._inner

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._load().embed_documents(texts)

    def embed_query(self, text: str) -> List[float]:
        return self._load().embed_query(text)


def build_embeddings(settings: Settings, backend: Optional[str] = None) -> Embeddings:
    """Return the embedding backend chosen in the UI (defaults to config)."""
    backend = (backend or settings.embedding_backend or "local").lower()
    if backend == "api":
        return ApiEmbeddings(
            base_url=settings.embedding_base_url or settings.base_url,
            api_key=settings.embedding_api_key or settings.api_key,
            model=settings.embedding_model,
        )
    return LocalEmbeddings(settings.local_embedding_model)


def embedding_label(settings: Settings, backend: Optional[str] = None) -> str:
    """Human-readable description of the active embedding backend."""
    backend = (backend or settings.embedding_backend or "local").lower()
    if backend == "api":
        return f"API · {settings.embedding_model}"
    return f"Local · {settings.local_embedding_model}"


# ── RAG Engine ─────────────────────────────────────────────────────

class RAGEngine:
    """Local vector search with optional LLM-generated answers."""

    def __init__(
        self,
        settings: Optional[Settings] = None,
        embeddings: Optional[Embeddings] = None,
        llm=None,
        embedding_backend: Optional[str] = None,
        use_ai: bool = True,
    ):
        self.settings = settings or (require_settings() if use_ai else load_settings())
        self.use_ai = use_ai
        self.embedding_backend = (embedding_backend or "local").lower()
        self.embeddings = embeddings or build_embeddings(
            self.settings, self.embedding_backend
        )
        self._llm_override = llm
        self.vector_store: Optional[FAISS] = None
        self.retriever = None
        self.llm = None
        self.chain = None
        # Conversation memory: list of {"question": str, "answer": str}
        self.history: List[dict] = []

    # ── Setup ────────────────────────────────────────────────────

    def build_vector_store(self, documents: List[Document]):
        """Build the FAISS vector store from document chunks."""
        if not documents:
            raise ValueError("No documents provided.")
        self.vector_store = FAISS.from_documents(documents, self.embeddings)
        self._build_chain()

    def _build_chain(self):
        """Build the local retriever and optional LLM chain."""
        self.retriever = self.vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": self.settings.retrieval_k,
                "fetch_k": self.settings.mmr_fetch_k,
                "lambda_mult": self.settings.mmr_lambda,
            },
        )
        if self.use_ai and (self.settings.configured or self._llm_override):
            self.llm = self._llm_override or ChatOpenAI(
                base_url=self.settings.base_url,
                api_key=self.settings.api_key,
                model=self.settings.model_name,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                timeout=120.0,
            )
            self.chain = QA_PROMPT | self.llm | StrOutputParser()
        else:
            self.llm = None
            self.chain = None

    def set_use_ai(self, use_ai: bool):
        """Switch answer mode without rebuilding the local vector index."""
        if self.use_ai == use_ai:
            return
        self.use_ai = use_ai
        self.history = []
        if self.vector_store is not None:
            self._build_chain()

    # ── Helpers ──────────────────────────────────────────────────

    def _format_docs(self, docs: List[Document]) -> str:
        parts = []
        for doc in docs:
            src = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page")
            label = f"[Source: {src}, page {page}]" if page else f"[Source: {src}]"
            parts.append(f"{label}\n{doc.page_content}")
        return "\n\n---\n\n".join(parts)

    def _format_history(self) -> str:
        if not self.history:
            return "(no previous conversation)"
        turns = self.history[-self.settings.history_turns :]
        lines = []
        for t in turns:
            lines.append(f"User: {t['question']}")
            lines.append(f"Assistant: {t['answer'][:500]}")
        return "\n".join(lines)

    def _rewrite_question(self, question: str) -> str:
        """Turn a follow-up into a standalone question using history."""
        if not self.history or not _looks_like_follow_up(question):
            return question
        try:
            rewritten = (REWRITE_PROMPT | self.llm | StrOutputParser()).invoke(
                {"history": self._format_history(), "question": question}
            )
            rewritten = rewritten.strip()
            return rewritten or question
        except Exception:
            return question  # never let rewriting break answering

    def _prepare(self, question: str) -> Tuple[str, List[Document], str]:
        """Rewrite (if needed) + retrieve ONCE. Returns (query, docs, context)."""
        query = self._rewrite_question(question) if self.use_ai else question
        docs = self.retriever.invoke(query)
        return query, docs, self._format_docs(docs)

    @staticmethod
    def _format_local_answer(docs: List[Document]) -> str:
        if not docs:
            return "No relevant passages were found in the uploaded documents."
        passages = "\n\n".join(
            f"**Passage {index}:**\n\n{doc.page_content.strip()}"
            for index, doc in enumerate(docs, start=1)
        )
        return (
            "Local search found these relevant passages "
            "(not AI-generated):\n\n"
            f"{passages}"
        )

    @staticmethod
    def _friendly_error(e: Exception) -> str:
        return friendly_error(e)

    # ── Ask (blocking) ───────────────────────────────────────────

    def ask(self, question: str) -> Tuple[str, List[Document]]:
        """Ask a question. Returns (answer, source_documents)."""
        if not self.retriever:
            return "Please upload documents first.", []
        if self.use_ai and not self.chain:
            if not self.settings.configured:
                return "Add BASE_URL, API_KEY, and MODEL_NAME to use AI answers, or switch to Local only.", []
            return "The AI answer engine is unavailable. Switch to Local only or try again.", []
        try:
            _, docs, context = self._prepare(question)
            if self.use_ai:
                answer = self.chain.invoke(
                    {
                        "context": context,
                        "question": question,
                        "history": self._format_history(),
                    }
                )
            else:
                answer = self._format_local_answer(docs)
            self.history.append({"question": question, "answer": answer})
            return answer, docs
        except Exception as e:  # noqa: BLE001
            return self._friendly_error(e), []

    # ── Ask (streaming) ──────────────────────────────────────────

    def ask_stream(
        self, question: str
    ) -> Tuple[Iterator[str], List[Document]]:
        """
        Start a streaming answer. Returns (token_generator, sources).
        Retrieval happens immediately (so sources are known up-front);
        tokens stream as the LLM produces them.
        """
        if not self.use_ai or not self.chain:
            answer, docs = self.ask(question)
            return iter([answer]), docs
        if not self.chain or not self.retriever:
            return iter(["Please upload documents first."]), []

        _, docs, context = self._prepare(question)
        history_text = self._format_history()
        answer_parts: List[str] = []

        def _gen() -> Iterator[str]:
            try:
                for chunk in self.chain.stream(
                    {
                        "context": context,
                        "question": question,
                        "history": history_text,
                    }
                ):
                    answer_parts.append(chunk)
                    yield chunk
            except Exception as e:  # noqa: BLE001
                yield self._friendly_error(e)
            finally:
                if answer_parts:
                    self.history.append(
                        {"question": question, "answer": "".join(answer_parts)}
                    )

        return _gen(), docs

    # ── Health check ─────────────────────────────────────────────

    def test_connection(self) -> Tuple[bool, str]:
        """
        Real connectivity check: send a 1-token chat request.

        Listing models is unreliable across OpenAI-compatible providers, so we
        exercise the exact model we will actually use.

        The returned message is shown to visitors, so it must stay generic —
        never include the endpoint or model name.
        """
        if not self.settings.configured:
            return False, "AI credentials are not configured"
        try:
            client = OpenAI(
                base_url=self.settings.base_url,
                api_key=self.settings.api_key,
                timeout=20.0,
            )
            client.chat.completions.create(
                model=self.settings.model_name,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1,
                temperature=0,
            )
            return True, "Connected to AI service"
        except Exception as e:  # noqa: BLE001
            return False, self._friendly_error(e)

    # ── Maintenance ──────────────────────────────────────────────

    def clear_all(self):
        self.vector_store = None
        self.retriever = None
        self.chain = None
        self.llm = None
        self.history = []

    def stats(self) -> dict:
        """Basic index stats for the UI."""
        n = 0
        if self.vector_store is not None:
            try:
                n = self.vector_store.index.ntotal
            except Exception:
                n = 0
        return {"vectors": n, "history_turns": len(self.history)}
