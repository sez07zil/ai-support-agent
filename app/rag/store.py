"""Persistent Chroma vector-store adapter."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any

import chromadb

from app.rag.chunking import TextChunk


QUERY_EXPANSIONS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("passwort", "password"), "password reset sign in account locked"),
    (("vpn", "remote access", "fernzugriff"), "VPN connection reconnect remote access"),
    (("email", "e-mail", "mail", "postfach"), "email mailbox synchronization"),
    (("anmelden", "login", "sign in", "konto"), "sign in account authentication"),
)


@dataclass(frozen=True)
class RetrievedChunk:
    """A knowledge-base match returned by semantic search."""

    content: str
    source: str
    chunk_index: int
    score: float


class ChromaStore:
    """Stores document chunks and their local embeddings in Chroma.

    Chroma's default embedding function creates the embeddings locally. Its model
    may be downloaded once on the first indexing operation; no API key is needed
    for retrieval.
    """

    def __init__(
        self,
        *,
        path: Path,
        collection_name: str,
        min_score: float = 0.0,
    ) -> None:
        if not 0.0 <= min_score <= 1.0:
            raise ValueError("min_score must be between 0 and 1")
        path.mkdir(parents=True, exist_ok=True)
        self._min_score = min_score
        self._client = chromadb.PersistentClient(path=str(path))
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def replace_document(self, *, source: str, chunks: list[TextChunk]) -> int:
        """Replace all indexed chunks for one source document."""

        self._collection.delete(where={"source": source})
        if not chunks:
            return 0

        source_hash = sha256(source.encode("utf-8")).hexdigest()[:16]
        self._collection.add(
            ids=[f"{source_hash}-{chunk.index}" for chunk in chunks],
            documents=[chunk.content for chunk in chunks],
            metadatas=[
                {"source": source, "chunk_index": chunk.index}
                for chunk in chunks
            ],
        )
        return len(chunks)

    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]:
        """Return the most semantically relevant chunks for a question."""

        document_count = self._collection.count()
        if document_count == 0:
            return []

        result: Any = self._collection.query(
            query_texts=[self._expand_query(question)],
            n_results=min(limit, document_count),
            include=["documents", "metadatas", "distances"],
        )
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]

        matches: list[RetrievedChunk] = []
        for document, metadata, distance in zip(documents, metadatas, distances, strict=True):
            score = round(max(0.0, 1.0 - float(distance)), 3)
            if score >= self._min_score:
                matches.append(
                    RetrievedChunk(
                        content=document,
                        source=metadata["source"],
                        chunk_index=int(metadata["chunk_index"]),
                        score=score,
                    )
                )
        return matches

    @staticmethod
    def _expand_query(question: str) -> str:
        """Add a few local English support terms for multilingual retrieval.

        Chroma's bundled embedding model is strongest with English support
        language. Keeping the original question and adding only matching support
        terms helps common German questions and small spelling mistakes without
        calling an external translation or LLM service.
        """

        normalized = question.casefold()
        additions = [
            expansion
            for keywords, expansion in QUERY_EXPANSIONS
            if any(keyword in normalized for keyword in keywords)
        ]
        return " ".join([question, *additions])

    def list_documents(self) -> list[tuple[str, int]]:
        """List indexed source names and their chunk counts."""

        result: Any = self._collection.get(include=["metadatas"])
        sources = [metadata["source"] for metadata in result["metadatas"]]
        return sorted(Counter(sources).items())
