from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.ingest import router as ingest_router
from app.api.v1.auth import router as auth_router


def create_app() -> FastAPI:
    app = FastAPI(title="AI Incident Copilot API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(ingest_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "env": settings.app_env}

    @app.get("/ready")
    async def ready() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
