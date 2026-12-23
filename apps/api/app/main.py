from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.ingest import router as ingest_router
from app.api.v1.auth import router as auth_router
from app.api.v1.services import router as services_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.metrics import router as metrics_router
from app.api.v1.models import router as models_router
from app.api.v1.admin import router as admin_router
from app.api.v1.public import router as public_router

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
    app.include_router(services_router, prefix="/api/v1")
    app.include_router(alerts_router, prefix="/api/v1")
    app.include_router(incidents_router, prefix="/api/v1")
    app.include_router(metrics_router, prefix="/api/v1")
    app.include_router(models_router, prefix="/api/v1")
    app.include_router(admin_router, prefix="/api/v1")
    app.include_router(public_router, prefix="/api/v1")

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "env": settings.app_env}

    @app.get("/ready")
    async def ready() -> dict:
        return {"status": "ok"}

    return app

app = create_app()
