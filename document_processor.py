"""
Document Processor — Loads, parses, and chunks documents.
Supports: PDF, Word (.docx), Excel (.xlsx), CSV, TXT, Markdown.

Optimizations over the original version:
- Markdown (.md) support
- CSV encoding fallback (utf-8 / utf-8-sig / latin-1 / cp1252)
- Excel/CSV row caps so huge sheets can't explode the token budget
- Per-file size limit + duplicate-content detection (SHA-256)
- PDF chunks carry page numbers in metadata for precise citations
- Legacy .doc / .xls dropped (they never worked with these parsers)
"""

import hashlib
import os
import tempfile
from typing import List, Tuple

import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from config import SUPPORTED_EXTENSIONS, settings

# Max rows serialized per sheet / CSV (keeps token usage sane).
MAX_TABLE_ROWS = 1000
# Encodings tried, in order, for plain-text and CSV files.
TEXT_ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")


class DocumentProcessor:
    """Processes uploaded documents into LangChain Document chunks."""

    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        # SHA-256 of file contents already indexed (duplicate detection).
        self._seen_hashes: set[str] = set()

    # ── Public API ───────────────────────────────────────────────

    def process_file(self, uploaded_file) -> List[Document]:
        """Process a single uploaded file into chunks."""
        filename = uploaded_file.name
        ext = os.path.splitext(filename)[1].lower()

        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type '{ext}'. "
                f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            )

        raw = uploaded_file.getbuffer()

        # Size limit (protects memory + API token budget).
        size_mb = len(raw) / (1024 * 1024)
        if size_mb > settings.max_file_size_mb:
            raise ValueError(
                f"'{filename}' is {size_mb:.1f} MB — "
                f"limit is {settings.max_file_size_mb} MB."
            )

        # Duplicate-content detection.
        digest = hashlib.sha256(raw).hexdigest()
        if digest in self._seen_hashes:
            raise ValueError(f"'{filename}' is a duplicate of an already-loaded file.")
        self._seen_hashes.add(digest)

        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(raw)
            tmp_path = tmp.name

        try:
            if ext == ".pdf":
                return self._process_pdf(tmp_path, filename)
            if ext == ".docx":
                text = self._load_word(tmp_path)
            elif ext == ".xlsx":
                text = self._load_excel(tmp_path)
            elif ext == ".csv":
                text = self._load_csv(tmp_path)
            else:  # .txt, .md
                text = self._load_text(tmp_path)

            if not text or not text.strip():
                raise ValueError(f"No text extracted from '{filename}'.")

            doc = Document(
                page_content=text,
                metadata={
                    "source": filename,
                    "file_type": SUPPORTED_EXTENSIONS.get(ext, "Unknown"),
                },
            )
            return self._split([doc])
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    def process_multiple_files(self, uploaded_files) -> Tuple[List[Document], List[str]]:
        """Process multiple files. Returns (chunks, errors)."""
        all_chunks, errors = [], []
        for f in uploaded_files:
            try:
                all_chunks.extend(self.process_file(f))
            except Exception as e:
                errors.append(f"{f.name}: {e}")
        return all_chunks, errors

    def reset(self):
        """Forget duplicate hashes (call when the index is cleared)."""
        self._seen_hashes.clear()

    # ── Splitting helpers ────────────────────────────────────────

    def _split(self, docs: List[Document]) -> List[Document]:
        chunks = self.splitter.split_documents(docs)
        # Number chunks per source document.
        counters: dict[str, int] = {}
        for chunk in chunks:
            src = chunk.metadata.get("source", "Unknown")
            idx = counters.get(src, 0)
            chunk.metadata["chunk_index"] = idx
            counters[src] = idx + 1
        for chunk in chunks:
            chunk.metadata["total_chunks"] = counters[chunk.metadata.get("source", "Unknown")]
        return chunks

    def _process_pdf(self, path: str, filename: str) -> List[Document]:
        """Extract per-page text so chunks know their page number."""
        from pypdf import PdfReader

        reader = PdfReader(path)
        page_docs: List[Document] = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                page_docs.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": filename,
                            "file_type": SUPPORTED_EXTENSIONS[".pdf"],
                            "page": i + 1,
                        },
                    )
                )
        if not page_docs:
            raise ValueError(f"No text extracted from '{filename}' (scanned PDF?).")
        return self._split(page_docs)

    # ── Loaders ──────────────────────────────────────────────────

    def _load_word(self, path: str) -> str:
        import docx2txt

        return docx2txt.process(path) or ""

    def _load_excel(self, path: str) -> str:
        sections = []
        xls = pd.ExcelFile(path)
        for sheet in xls.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet)
            if df.empty:
                continue
            sections.append(self._table_to_text(df, title=f"Sheet: {sheet}"))
        return "\n\n".join(sections)

    def _load_csv(self, path: str) -> str:
        df = None
        last_err: Exception | None = None
        for enc in TEXT_ENCODINGS:
            try:
                df = pd.read_csv(path, encoding=enc)
                break
            except (UnicodeDecodeError, UnicodeError) as e:
                last_err = e
                continue
        if df is None:
            raise ValueError(f"Could not decode CSV file ({last_err}).")
        if df.empty:
            return ""
        return self._table_to_text(df, title="CSV data")

    @staticmethod
    def _table_to_text(df: pd.DataFrame, title: str) -> str:
        """Serialize a DataFrame as row text (LLM-friendly, capped)."""
        total = len(df)
        shown = min(total, MAX_TABLE_ROWS)
        lines = [
            f"{title}",
            "=" * 40,
            f"Columns: {', '.join(str(c) for c in df.columns)}",
            f"Rows: {total}" + (f" (showing first {shown})" if total > shown else ""),
            "",
        ]
        for idx in range(shown):
            row = df.iloc[idx]
            row_text = " | ".join(
                f"{col}: {val}"
                for col, val in row.items()
                if pd.notna(val) and str(val).strip()
            )
            if row_text:
                lines.append(f"Row {idx + 1}: {row_text}")
        return "\n".join(lines)

    def _load_text(self, path: str) -> str:
        for enc in TEXT_ENCODINGS:
            try:
                with open(path, "r", encoding=enc) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue
        with open(path, "rb") as f:
            return f.read().decode("utf-8", errors="replace")
