"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.models.schemas import HealthResponse


def create_app() -> FastAPI:
    """Build and configure the REST API."""

    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        description="Grounded IT-support answers from a local knowledge base.",
        version="0.1.0",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(router)

    @application.get("/", response_model=HealthResponse, include_in_schema=False)
    def root() -> HealthResponse:
        return HealthResponse(status="ok", environment=settings.environment)

    return application


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run("app.main:app", host=settings.api_host, port=settings.api_port, reload=True)
