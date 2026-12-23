from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models import Service, Metric, Log
from app.schemas.ingest import IngestMetricsRequest, IngestLogsRequest, IngestResponse
from app.services.redaction import redact, redact_obj
from datetime import datetime, timezone

router = APIRouter(prefix="/ingest", tags=["ingest"])

SERVICE_TOKEN = "dev-token"  # TODO: move to env/config


def verify_service_token(x_service_token: str = Header(...)):
    if x_service_token != SERVICE_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid service token")
    return True


@router.post("/metrics", response_model=IngestResponse)
async def ingest_metrics(req: IngestMetricsRequest, db: AsyncSession = Depends(get_db), _=Depends(verify_service_token)):
    # resolve service
    result = await db.execute(select(Service).where(Service.name == req.service))
    svc = result.scalar_one_or_none()
    if not svc:
        raise HTTPException(status_code=404, detail="Unknown service")

    accepted = 0
    duplicates = 0
    for p in req.points:
        m = Metric(service_id=svc.id, name=p.name, value=p.value, ts=p.ts, labels=p.labels)
        try:
            db.add(m)
            await db.flush()
            accepted += 1
        except Exception:
            await db.rollback()
            duplicates += 1
    await db.commit()
    return IngestResponse(accepted=accepted, duplicates=duplicates)


@router.post("/logs", response_model=IngestResponse)
async def ingest_logs(req: IngestLogsRequest, db: AsyncSession = Depends(get_db), _=Depends(verify_service_token)):
    result = await db.execute(select(Service).where(Service.name == req.service))
    svc = result.scalar_one_or_none()
    if not svc:
        raise HTTPException(status_code=404, detail="Unknown service")

    accepted = 0
    duplicates = 0
    for e in req.entries:
        log = Log(
            service_id=svc.id,
            level=e.level,
            message=redact(e.message),
            ts=e.ts,
            extra=redact_obj(e.extra),
        )
        try:
            db.add(log)
            await db.flush()
            accepted += 1
        except Exception:
            await db.rollback()
            duplicates += 1
    await db.commit()
    return IngestResponse(accepted=accepted, duplicates=duplicates)
