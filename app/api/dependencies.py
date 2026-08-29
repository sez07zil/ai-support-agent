"""Factories for the application's long-lived services."""

from functools import lru_cache

from app.agent.agent import SupportAgent
from app.agent.llm import OpenAIAnswerGenerator
from app.core.config import get_settings
from app.rag.ingest import DocumentIngestor
from app.rag.store import ChromaStore
from app.tools.incident_lookup import LocalIncidentLookupTool
from app.tools.service_status import LocalServiceStatusTool


@lru_cache
def get_store() -> ChromaStore:
    """Create one persistent vector-store connection per API process."""

    settings = get_settings()
    return ChromaStore(
        path=settings.vector_db_path,
        collection_name=settings.rag_collection_name,
        min_score=settings.retrieval_min_score,
    )


@lru_cache
def get_ingestor() -> DocumentIngestor:
    """Create the document-ingestion service."""

    settings = get_settings()
    return DocumentIngestor(
        store=get_store(),
        documents_path=settings.documents_path,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


@lru_cache
def get_agent() -> SupportAgent:
    """Create the support agent with its retrieval and LLM capabilities."""

    settings = get_settings()
    return SupportAgent(
        retriever=get_store(),
        generator=OpenAIAnswerGenerator(settings),
        retrieval_count=settings.retrieval_count,
        service_status_tool=LocalServiceStatusTool(
            settings.mock_data_path / "service_status.json"
        ),
        incident_lookup_tool=LocalIncidentLookupTool(
            settings.mock_data_path / "incidents.json"
        ),
    )
