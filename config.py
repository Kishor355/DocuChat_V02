"""
Configuration — All app settings in one place.

Credentials are resolved in this order:
1. Streamlit secrets  (Streamlit Community Cloud dashboard, or
   .streamlit/secrets.toml for local development)
2. Environment variables  (BASE_URL, API_KEY, MODEL_NAME) — handy for
   local dev, Docker, Hugging Face Spaces, etc.

The model provider, endpoint and model name are supplied at runtime through
secrets — this file deliberately contains none of them, so the public source
does not disclose which model the app uses. Embeddings can run locally
on-device or through an API endpoint — chosen in the UI.
"""

import os
from dataclasses import dataclass

try:
    import streamlit as st

    _HAS_STREAMLIT = True
except Exception:  # pragma: no cover - streamlit always present in the app
    st = None  # type: ignore[assignment]
    _HAS_STREAMLIT = False


def _secret(key: str, default: str = "") -> str:
    """Read a value from Streamlit secrets, falling back to env vars."""
    if _HAS_STREAMLIT:
        try:
            value = st.secrets[key]
            if value:
                return str(value)
        except Exception:
            # No secrets file / key missing / not in a Streamlit run — fall through.
            pass
    return os.getenv(key, default)


def _secret_int(key: str, default: int) -> int:
    raw = _secret(key, "")
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


def _secret_float(key: str, default: float) -> float:
    raw = _secret(key, "")
    try:
        return float(raw) if raw else default
    except ValueError:
        return default


def _secret_bool(key: str, default: bool) -> bool:
    raw = _secret(key, "").strip().lower()
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    return default


@dataclass(frozen=True)
class Settings:
    """Immutable app configuration."""

    # ── Credentials (OpenAI-compatible endpoint) ─────────────────
    base_url: str
    api_key: str
    model_name: str

    # ── Embeddings ───────────────────────────────────────────────
    # Backend: "local" (on-device) or "api" (remote embeddings endpoint).
    embedding_backend: str = "local"
    # API embedding model — set via secrets when the API backend is used.
    embedding_model: str = ""
    # Local embedding model (downloaded on first use, then cached).
    local_embedding_model: str = "all-MiniLM-L6-v2"
    # Optional separate credentials for API embeddings.
    # Empty means "reuse base_url / api_key".
    embedding_base_url: str = ""
    embedding_api_key: str = ""

    # ── Chunking (sized for the 512-token embedding limit) ───────
    chunk_size: int = 500
    chunk_overlap: int = 100

    # ── Retrieval ────────────────────────────────────────────────
    retrieval_k: int = 6          # chunks fed to the LLM per question
    mmr_lambda: float = 0.5       # 0 = max diversity, 1 = max relevance
    mmr_fetch_k: int = 20         # candidate pool size for MMR

    # ── LLM ──────────────────────────────────────────────────────
    llm_temperature: float = 0.3
    llm_max_tokens: int = 2048
    enable_streaming: bool = True

    # ── Conversation memory ──────────────────────────────────────
    history_turns: int = 6        # turns kept for follow-up questions

    # ── Uploads ──────────────────────────────────────────────────
    max_file_size_mb: int = 25
    max_files: int = 10

    @property
    def configured(self) -> bool:
        """True when all credentials are present."""
        return bool(self.base_url and self.api_key and self.model_name)

    def missing(self) -> list[str]:
        """Names of credentials that still need to be set."""
        out = []
        if not self.base_url:
            out.append("BASE_URL")
        if not self.api_key:
            out.append("API_KEY")
        if not self.model_name:
            out.append("MODEL_NAME")
        return out


EMBEDDING_BACKENDS = ("local", "api")


def _embedding_backend() -> str:
    """Validated embedding backend: "local" or "api"."""
    raw = (_secret("EMBEDDING_BACKEND", "local") or "local").strip().lower()
    if raw in ("api", "remote", "cloud", "server"):
        return "api"
    return "local"


def load_settings() -> Settings:
    """Build Settings from secrets / environment (never raises)."""
    return Settings(
        base_url=_secret("BASE_URL", ""),
        api_key=_secret("API_KEY", ""),
        model_name=_secret("MODEL_NAME", ""),
        embedding_backend=_embedding_backend(),
        embedding_model=_secret("EMBEDDING_MODEL", ""),
        local_embedding_model=_secret("LOCAL_EMBEDDING_MODEL", "all-MiniLM-L6-v2"),
        embedding_base_url=_secret("EMBEDDING_BASE_URL", ""),
        embedding_api_key=_secret("EMBEDDING_API_KEY", ""),
        chunk_size=_secret_int("CHUNK_SIZE", 500),
        chunk_overlap=_secret_int("CHUNK_OVERLAP", 100),
        retrieval_k=_secret_int("RETRIEVAL_K", 6),
        mmr_lambda=_secret_float("MMR_LAMBDA", 0.5),
        mmr_fetch_k=_secret_int("MMR_FETCH_K", 20),
        llm_temperature=_secret_float("LLM_TEMPERATURE", 0.3),
        llm_max_tokens=_secret_int("LLM_MAX_TOKENS", 2048),
        enable_streaming=_secret_bool("ENABLE_STREAMING", True),
        history_turns=_secret_int("HISTORY_TURNS", 6),
        max_file_size_mb=_secret_int("MAX_FILE_SIZE_MB", 25),
        max_files=_secret_int("MAX_FILES", 10),
    )


# Module-level singleton used across the app.
settings = load_settings()


def require_settings() -> Settings:
    """Return settings, or raise a clear error explaining what to set."""
    if not settings.configured:
        missing = ", ".join(settings.missing())
        raise RuntimeError(
            f"Missing credentials: {missing}. "
            "Set them in Streamlit secrets or as environment variables."
        )
    return settings


# ── Legacy module-level constants (kept for backward compatibility) ──
BASE_URL = settings.base_url
API_KEY = settings.api_key
MODEL_NAME = settings.model_name
EMBEDDING_BACKEND = settings.embedding_backend
EMBEDDING_MODEL = settings.embedding_model
LOCAL_EMBEDDING_MODEL = settings.local_embedding_model
CHUNK_SIZE = settings.chunk_size
CHUNK_OVERLAP = settings.chunk_overlap
RETRIEVAL_K = settings.retrieval_k

# ── Supported File Types ────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {
    ".pdf": "PDF Document",
    ".docx": "Word Document",
    ".txt": "Text File",
    ".md": "Markdown File",
    ".csv": "CSV Spreadsheet",
    ".xlsx": "Excel Spreadsheet",
}
