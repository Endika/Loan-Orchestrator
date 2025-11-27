from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import applications, auth, pipelines, runs
from app.core.config import settings
from app.core.container import Container
from app.core.logging import setup_logging
from app.core.middleware import ErrorHandlingMiddleware, LoggingMiddleware


def create_app() -> FastAPI:
    setup_logging()

    container = Container()
    container.config.database_url.from_value(settings.database_url)
    container.config.openai_api_key.from_value(settings.openai_api_key)

    app = FastAPI(
        title="Loan Orchestrator API",
        description="A loan application orchestrator with configurable pipelines",
        version="1.0.0",
    )

    app.add_middleware(ErrorHandlingMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api", tags=["authentication"])
    app.include_router(applications.router, prefix="/api", tags=["applications"])
    app.include_router(pipelines.router, prefix="/api", tags=["pipelines"])
    app.include_router(runs.router, prefix="/api", tags=["runs"])

    @app.get("/")
    async def root():
        return {"message": "Loan Orchestrator API"}

    @app.get("/health")
    async def health():
        return {"status": "healthy"}

    return app


app = create_app()
