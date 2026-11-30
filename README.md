# 📄 DocuChat AI — Intelligent Document Q&A

A document Q&A app built with **LangChain** and **Streamlit**. Choose cloud AI-generated answers grounded in your uploads, or local-only vector search that returns matching passages without an AI service.

## ✨ Features

- **Multi-Format Support** — PDF, Word (.docx), Excel (.xlsx), CSV, TXT, and Markdown files
- **AI-Powered RAG** — Semantic search with a FAISS vector store + LLM-written answers
- **Smart Retrieval** — MMR (Maximal Marginal Relevance) search returns diverse, non-redundant chunks
- **Conversation Memory** — Follow-up questions ("what about the second one?") are rewritten using chat history before retrieval
- **Streaming Answers** — Responses stream token-by-token for a snappy chat experience
- **Source Citations** — Every answer references the exact document chunks (with PDF page numbers) used
- **Resilient API Calls** — Automatic retries with exponential backoff on rate limits / transient failures
- **Two Answer Modes** — Cloud AI-generated answers or local-only search that returns matching document passages
- **Duplicate Detection** — Re-uploading the same file is detected via content hashing
- **Clean UI** — Light theme with example questions and transcript export

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Framework | Streamlit |
| RAG Pipeline | LangChain (LCEL) |
| Vector Store | FAISS |
| Embeddings | On-device (sentence-transformers) |
| LLM | Optional OpenAI-compatible chat API |

> **Model privacy:** the provider, endpoint and model name are **not** in this
> repository. They are supplied at runtime through Streamlit secrets, so
> neither the source code nor the UI reveals which model powers the app.
> See [Model privacy](#-model-privacy) below.

## 📁 Project Structure

```
├── app.py                  # Main Streamlit application
├── config.py               # Configuration & settings (secrets + env vars)
├── rag_engine.py           # RAG pipeline (embeddings + FAISS + LLM, streaming, memory)
├── document_processor.py   # Multi-format document parser
├── ui_components.py        # UI components & CSS
├── requirements.txt        # Python dependencies
├── run.sh / run.bat        # One-click launchers (macOS-Linux / Windows)
├── .streamlit/
│   ├── config.toml         # Streamlit theme & settings
│   └── secrets.toml.example# Template for your credentials
└── README.md
```

## 🚀 How to Run Locally

### Quick start (one click)

1. To use **With AI**, copy `.streamlit/secrets.toml.example` → `.streamlit/secrets.toml` and fill in your values. **Local only** works without API credentials.
2. Then run the launcher for your OS — it creates a virtualenv, installs dependencies and starts the app:

| OS | Command |
|----|---------|
| Windows | double-click `run.bat` |
| macOS / Linux | `./run.sh` |

The app opens at **http://localhost:8501**. Choose **With AI** for cloud-generated answers or **Local only** to search on-device and return relevant passages without calling an AI service.

### Manual setup
```bash
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 2. Configure Secrets (AI mode only)
Create `.streamlit/secrets.toml`:

```toml
BASE_URL = "https://your-ai-endpoint/v1"
API_KEY  = "your-api-key"
MODEL_NAME = "your-model"
```

Or use environment variables instead:

```bash
export BASE_URL="https://your-ai-endpoint/v1"
export API_KEY="your-api-key"
export MODEL_NAME="your-model"
```

Document embeddings always run on-device, so the app does not need a separate
embedding endpoint or model. The first indexing run downloads the local model
once. In **Local only** mode, questions return matching document passages
instead of sending them to an LLM for a generated answer.

### 3. Run
```bash
streamlit run app.py
```
Open **http://localhost:8501** in your browser.

## 🔒 Model Privacy

The app is designed so that **visitors never learn which model it uses**:

| Vector | Protection |
|--------|-----------|
| **Source code** | `config.py` contains no provider, endpoint or model name — only `BASE_URL` / `API_KEY` / `MODEL_NAME` keys read at runtime |
| **UI** | Badges show the selected answer mode and on-device index — no model names or provider branding |
| **Error messages** | Sanitised to generic text ("The AI service is unreachable…"); the raw exception is written to the **server log only** |
| **Browser network tab** | All model calls happen server-side in Streamlit — the visitor's browser never sees the endpoint, model id, or API key |
| **Secrets** | Held in the Streamlit dashboard; `.gitignore` blocks `.streamlit/secrets.toml` from ever being committed |

> If the repo is public, note that Streamlit's toolbar can link to it — keep
> the model details out of the repo (as done here) and rotate keys regularly.

## ⚙️ Optional Settings

All of these can be set in secrets or as environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BASE_URL` | *(AI mode)* | OpenAI-compatible chat endpoint |
| `API_KEY` | *(AI mode)* | API key |
| `MODEL_NAME` | *(AI mode)* | Chat model id |
| `LOCAL_EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | On-device embedding model |
| `CHUNK_SIZE` | `500` | Characters per chunk |
| `CHUNK_OVERLAP` | `100` | Overlap between chunks |
| `RETRIEVAL_K` | `6` | Chunks fed to the LLM per question |
| `MMR_LAMBDA` | `0.5` | MMR diversity (0 = diverse, 1 = relevant) |
| `LLM_TEMPERATURE` | `0.3` | LLM temperature |
| `LLM_MAX_TOKENS` | `2048` | Max answer length |
| `ENABLE_STREAMING` | `true` | Stream answers token-by-token |
| `HISTORY_TURNS` | `6` | Conversation turns kept for follow-ups |
| `MAX_FILE_SIZE_MB` | `25` | Per-file size limit |
| `MAX_FILES` | `10` | Max files per upload |

## 🌐 Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → select this repo and `app.py`.
3. In **Settings → Secrets**, add `BASE_URL`, `API_KEY` and `MODEL_NAME` to enable **With AI**. **Local only** needs no AI secrets.
4. Deploy — done.

## 🔐 Security

- API credentials live in **Streamlit Secrets** or environment variables (never in source code)
- `.gitignore` prevents any secrets from being committed
- Documents are processed in-memory only — nothing is stored permanently
- Uploads are size-limited and duplicate-checked before indexing
