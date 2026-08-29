"""Small, dependency-free text chunking utilities."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TextChunk:
    """A stable chunk of a source document."""

    index: int
    content: str


def chunk_text(text: str, *, chunk_size: int, overlap: int) -> list[TextChunk]:
    """Split text into readable, overlapping character chunks.

    Splitting near whitespace preserves words where possible. The small overlap
    lets a fact at a chunk boundary remain available to semantic search.
    """

    if overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    chunks: list[TextChunk] = []
    start = 0
    text_length = len(normalized)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        if end < text_length:
            whitespace = normalized.rfind(" ", start + chunk_size // 2, end)
            if whitespace > start:
                end = whitespace

        content = normalized[start:end].strip()
        if content:
            chunks.append(TextChunk(index=len(chunks), content=content))

        if end >= text_length:
            break
        start = max(end - overlap, start + 1)

    return chunks
