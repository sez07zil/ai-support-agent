"""API contracts shared by the backend and user interface."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """A support question submitted to the agent."""

    question: str = Field(min_length=3, max_length=2_000, examples=["How do I reset a VPN connection?"])


class Citation(BaseModel):
    """A knowledge-base excerpt used to ground an answer."""

    source: str
    chunk_index: int = Field(ge=0)
    score: float = Field(ge=0, le=1)


class AskResponse(BaseModel):
    """A grounded answer plus transparent retrieval metadata."""

    answer: str
    citations: list[Citation] = []
    used_llm: bool
    tools_used: list[str] = []
    warning: str | None = None


class DocumentIngestResponse(BaseModel):
    """Result of adding a document to the knowledge base."""

    filename: str
    chunks_indexed: int = Field(ge=0)
    message: str


class DocumentSummary(BaseModel):
    """A document currently present in the vector database."""

    source: str
    chunks: int = Field(ge=0)


class HealthResponse(BaseModel):
    """Minimal service health information."""

    status: str
    environment: str
