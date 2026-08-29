"""Safe ingestion of local text and Markdown knowledge-base documents."""

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.rag.chunking import chunk_text
from app.rag.store import ChromaStore


ALLOWED_SUFFIXES = {".md", ".pdf", ".txt"}
MAX_DOCUMENT_BYTES = 2 * 1024 * 1024


class DocumentIngestor:
    """Persists valid uploads and indexes them as retrievable chunks."""

    def __init__(
        self,
        *,
        store: ChromaStore,
        documents_path: Path,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        self._store = store
        self._documents_path = documents_path
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._documents_path.mkdir(parents=True, exist_ok=True)

    def ingest_upload(self, *, filename: str, content: bytes) -> int:
        """Validate, save, and index one text, Markdown, or PDF upload."""

        safe_name = Path(filename).name
        suffix = Path(safe_name).suffix.lower()
        if not safe_name or suffix not in ALLOWED_SUFFIXES:
            allowed = ", ".join(sorted(ALLOWED_SUFFIXES))
            raise ValueError(f"Only {allowed} files are supported.")
        if len(content) > MAX_DOCUMENT_BYTES:
            raise ValueError("A document must not exceed 2 MB.")

        text = self._extract_text(content=content, suffix=suffix)

        chunks = chunk_text(
            text,
            chunk_size=self._chunk_size,
            overlap=self._chunk_overlap,
        )
        if not chunks:
            raise ValueError("The document contains no indexable text.")

        (self._documents_path / safe_name).write_bytes(content)
        return self._store.replace_document(source=safe_name, chunks=chunks)

    def reindex_saved_documents(self) -> list[tuple[str, int]]:
        """Index all supported files already present in ``data/documents``."""

        indexed: list[tuple[str, int]] = []
        for path in sorted(self._documents_path.iterdir()):
            if path.is_file() and path.suffix.lower() in ALLOWED_SUFFIXES:
                chunk_count = self.ingest_upload(
                    filename=path.name,
                    content=path.read_bytes(),
                )
                indexed.append((path.name, chunk_count))
        return indexed

    @staticmethod
    def _extract_text(*, content: bytes, suffix: str) -> str:
        if suffix != ".pdf":
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError as error:
                raise ValueError("Text and Markdown documents must be UTF-8 encoded.") from error

        try:
            reader = PdfReader(BytesIO(content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as error:
            raise ValueError("The PDF could not be read as text.") from error
