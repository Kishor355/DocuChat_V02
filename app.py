"""
DocuChat AI — Main Application
Upload documents and ask questions. Answers come only from your documents.

Optimizations over the original version:
- Graceful setup screen when credentials are missing (no more import crash)
- Live API connection status in the sidebar
- Streaming answers (token-by-token) with a non-streaming fallback
- Clickable example questions after processing
- Chat transcript download
- Per-answer latency + chunk count
- File count / size validation with clear messages
"""

import time

import streamlit as st

from config import settings
from document_processor import DocumentProcessor
from rag_engine import RAGEngine, friendly_error
from ui_components import (
    get_file_extensions,
    inject_custom_css,
    render_connection_status,
    render_divider,
    render_document_list,
    render_example_questions,
    render_header,
    render_engine_badges,
    render_sidebar_brand,
    render_sidebar_credit,
    render_source_citations,
    render_stats,
    render_status,
    render_welcome,
)

EXAMPLE_QUESTIONS = [
    "Summarize these documents",
    "What are the key points?",
    "List the main topics covered",
]

# ── Page Config ─────────────────────────────────────────────────
st.set_page_config(
    page_title="DocuChat AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ─────────────────────────────────────────────────────────
inject_custom_css()

# ── Session State ───────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "rag_engine" not in st.session_state:
    st.session_state.rag_engine = None
if "processor" not in st.session_state:
    st.session_state.processor = DocumentProcessor()
if "uploaded_names" not in st.session_state:
    st.session_state.uploaded_names = []
if "ready" not in st.session_state:
    st.session_state.ready = False
if "total_chunks" not in st.session_state:
    st.session_state.total_chunks = 0
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "answer_mode" not in st.session_state:
    st.session_state.answer_mode = "ai" if settings.configured else "local"
if "conn_checked" not in st.session_state:
    st.session_state.conn_checked = False
    st.session_state.conn_ok = None
    st.session_state.conn_msg = ""


def get_rag() -> RAGEngine:
    if st.session_state.rag_engine is None:
        st.session_state.rag_engine = RAGEngine(
            settings=settings,
            embedding_backend="local",
            use_ai=st.session_state.answer_mode == "ai",
        )
    return st.session_state.rag_engine


def reset_all():
    st.session_state.messages = []
    st.session_state.uploaded_names = []
    st.session_state.ready = False
    st.session_state.total_chunks = 0
    st.session_state.pending_question = None
    st.session_state.processor.reset()
    if st.session_state.rag_engine:
        st.session_state.rag_engine.clear_all()
        st.session_state.rag_engine = None


# ── Sidebar ─────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_brand()

    mode_options = ["With AI", "Local only"]
    selected_mode = st.radio(
        "Choose answer mode",
        options=mode_options,
        index=0 if st.session_state.answer_mode == "ai" else 1,
        help=(
            "With AI: the cloud model writes answers using your documents. "
            "Local only: on-device vector search returns relevant passages "
            "without sending questions or documents to an AI service."
        ),
    )
    chosen_mode = "ai" if selected_mode == mode_options[0] else "local"
    if chosen_mode != st.session_state.answer_mode:
        st.session_state.answer_mode = chosen_mode
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.session_state.conn_checked = False
        st.session_state.conn_ok = None
        st.session_state.conn_msg = ""
        if st.session_state.rag_engine:
            st.session_state.rag_engine.set_use_ai(chosen_mode == "ai")
        st.rerun()

    if st.session_state.answer_mode == "ai":
        if st.session_state.conn_checked:
            render_connection_status(st.session_state.conn_ok, st.session_state.conn_msg)
        else:
            render_connection_status(None, "AI connection not checked")
        if st.button(
            "Test AI connection",
            use_container_width=True,
            disabled=not settings.configured,
        ):
            with st.spinner("Checking AI service..."):
                ok, msg = get_rag().test_connection()
            st.session_state.conn_ok = ok
            st.session_state.conn_msg = msg
            st.session_state.conn_checked = True
            st.rerun()
        if not settings.configured:
            st.warning(
                "AI mode needs BASE_URL, API_KEY, and MODEL_NAME in "
                ".streamlit/secrets.toml. Local only mode works without them."
            )
        elif st.session_state.conn_checked and not st.session_state.conn_ok:
            st.caption("AI requests may fail while the service is unavailable.")
    else:
        st.caption("Local only · files stay on this device · no cloud AI")

    render_divider()
    st.markdown("### Upload documents")
    st.caption(
        f"PDF, Word, Excel, CSV, TXT, Markdown "
        f"(max {settings.max_files} files, {settings.max_file_size_mb} MB each)"
    )

    uploaded_files = st.file_uploader(
        "Upload files",
        type=[ext.lstrip(".") for ext in get_file_extensions()],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    # Process button
    if uploaded_files:
        st.caption("First run downloads the local embedding model once (~90 MB).")
        if len(uploaded_files) > settings.max_files:
            st.warning(f"Too many files — max {settings.max_files}. Only the first {settings.max_files} will be used.")
            uploaded_files = uploaded_files[: settings.max_files]

        new_names = [f.name for f in uploaded_files]
        files_changed = set(new_names) != set(st.session_state.uploaded_names)

        if files_changed or not st.session_state.ready:
            if st.button("Process documents", use_container_width=True):
                progress = st.progress(0, text="Processing...")
                rag = get_rag()
                all_chunks, errors = [], []

                for i, file in enumerate(uploaded_files):
                    progress.progress(i / len(uploaded_files), text=f"Processing: {file.name}...")
                    try:
                        all_chunks.extend(st.session_state.processor.process_file(file))
                    except Exception as e:
                        errors.append(f"{file.name}: {e}")

                if all_chunks:
                    progress.progress(0.9, text="Building index...")
                    try:
                        rag.build_vector_store(all_chunks)
                        st.session_state.uploaded_names = new_names
                        st.session_state.ready = True
                        st.session_state.total_chunks = len(all_chunks)
                        st.session_state.messages = []
                        progress.progress(1.0, text="Done!")
                    except Exception as e:
                        progress.empty()
                        st.error(f"Failed to build index: {friendly_error(e)}")

                for err in errors:
                    st.warning(err)

                if st.session_state.ready:
                    st.rerun()

    # Show loaded docs
    if st.session_state.uploaded_names:
        render_divider()
        st.markdown("### Loaded documents")
        render_document_list(st.session_state.uploaded_names)
        render_stats(len(st.session_state.uploaded_names), st.session_state.total_chunks)

    # Action buttons
    if st.session_state.ready:
        render_divider()
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Clear chat", use_container_width=True):
                st.session_state.messages = []
                if st.session_state.rag_engine:
                    st.session_state.rag_engine.history = []
                st.rerun()
        with col2:
            if st.button("Reset all", use_container_width=True, key="reset1"):
                reset_all()
                st.rerun()

        if st.session_state.messages:
            transcript = "\n\n".join(
                f"**{m['role'].title()}**: {m['content']}" for m in st.session_state.messages
            )
            st.download_button(
                "⬇️ Download chat",
                transcript,
                file_name="docuchat-transcript.md",
                mime="text/markdown",
                use_container_width=True,
            )
    elif uploaded_files:
        render_divider()
        if st.button("Reset all", use_container_width=True, key="reset2"):
            reset_all()
            st.rerun()

    render_divider()
    st.caption(
        "Answers: cloud AI"
        if st.session_state.answer_mode == "ai"
        else "Answers: local document passages"
    )
    st.caption("Index: on-device vector search")
    render_sidebar_credit()


# ── Main Content ────────────────────────────────────────────────
render_header(st.session_state.answer_mode)
render_engine_badges(st.session_state.answer_mode)

if not st.session_state.ready:
    render_welcome(st.session_state.answer_mode)
    if not uploaded_files:
        render_status("<strong>Upload documents</strong> in the sidebar to get started.", "info")
    else:
        render_status("Files selected. Click <strong>Process documents</strong> in the sidebar.", "warning")
else:
    # Chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                render_source_citations(msg["sources"])

    # Chat input is pinned to the bottom by Streamlit regardless of where it
    # is called, so read it first: that tells us whether this pass is already
    # a conversation turn (the example chips must not linger next to it).
    chat_prompt = st.chat_input("Ask a question about your documents...")
    prompt = chat_prompt or st.session_state.pending_question
    st.session_state.pending_question = None

    # Example questions (only before the first question of a conversation)
    if not st.session_state.messages and not prompt:
        chosen = render_example_questions(EXAMPLE_QUESTIONS)
        if chosen:
            st.session_state.pending_question = chosen
            st.rerun()

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        rag = get_rag()
        started = time.time()
        with st.chat_message("assistant", avatar="🤖"):
            try:
                if st.session_state.answer_mode == "ai" and not settings.configured:
                    answer = "AI mode needs BASE_URL, API_KEY, and MODEL_NAME. Switch to Local only or configure these values."
                    sources = []
                    st.markdown(answer)
                elif st.session_state.answer_mode == "ai" and settings.enable_streaming:
                    stream, sources = rag.ask_stream(prompt)
                    answer = st.write_stream(stream)
                else:
                    answer, sources = rag.ask(prompt)
                    st.markdown(answer)
            except Exception as e:
                answer = f"⚠️ {friendly_error(e)}"
                st.markdown(answer)
                sources = []
            if sources:
                render_source_citations(sources)
            st.caption(f"⏱️ {time.time() - started:.1f}s · {len(sources)} chunks used")

        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "sources": sources}
        )
