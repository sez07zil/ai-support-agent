"""REST endpoints for support questions and knowledge-base management."""

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.api.dependencies import get_agent, get_ingestor, get_store
from app.core.config import get_settings
from app.models.schemas import (
    AskRequest,
    AskResponse,
    DocumentIngestResponse,
    DocumentSummary,
    HealthResponse,
)


router = APIRouter(prefix="/api/v1", tags=["support"])


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health_check() -> HealthResponse:
    """Return a dependency-free liveness response."""

    settings = get_settings()
    return HealthResponse(status="ok", environment=settings.environment)


@router.post("/ask", response_model=AskResponse)
def ask_support_agent(request: AskRequest) -> AskResponse:
    """Ask a question and receive an answer grounded in local documents."""

    try:
        return get_agent().answer(request.question)
    except Exception as error:
        # Do not return provider implementation details or credentials to clients.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The support agent is temporarily unavailable.",
        ) from error


@router.post(
    "/documents",
    response_model=DocumentIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(file: UploadFile = File(...)) -> DocumentIngestResponse:
    """Upload and index a Markdown, text, or text-based PDF document."""

    filename = file.filename or ""
    # This endpoint is synchronous on purpose. FastAPI runs normal path
    # operations in a worker thread, so a first-time embedding-model download
    # cannot block unrelated requests on the event loop.
    content = file.file.read()
    try:
        chunks_indexed = get_ingestor().ingest_upload(
            filename=filename,
            content=content,
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return DocumentIngestResponse(
        filename=filename,
        chunks_indexed=chunks_indexed,
        message="Document indexed successfully.",
    )


@router.post("/documents/reindex", response_model=list[DocumentIngestResponse])
def reindex_saved_documents() -> list[DocumentIngestResponse]:
    """Index supported files that were placed directly in ``data/documents``."""

    try:
        indexed = get_ingestor().reindex_saved_documents()
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return [
        DocumentIngestResponse(
            filename=filename,
            chunks_indexed=chunks_indexed,
            message="Document indexed successfully.",
        )
        for filename, chunks_indexed in indexed
    ]


@router.get("/documents", response_model=list[DocumentSummary])
def list_documents() -> list[DocumentSummary]:
    """List the source documents available to the retriever."""

    return [
        DocumentSummary(source=source, chunks=chunks)
        for source, chunks in get_store().list_documents()
    ]
