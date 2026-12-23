from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Alert

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
async def list_alerts(service_id: str = None, severity: str = None, status: str = None,
                      db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    q = select(Alert)
    if service_id:
        q = q.where(Alert.service_id == service_id)
    if severity:
        q = q.where(Alert.severity == severity)
    if status:
        q = q.where(Alert.status == status)
    q = q.order_by(Alert.started_at.desc()).limit(200)
    result = await db.execute(q)
    rows = result.scalars().all()
    return [{"id": str(r.id), "service_id": str(r.service_id), "metric": r.metric, "severity": r.severity,
             "score": r.score, "detector": r.detector, "started_at": r.started_at.isoformat(),
             "status": r.status} for r in rows]


@router.get("/{alert_id}")
async def get_alert(alert_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"id": str(a.id), "service_id": str(a.service_id), "metric": a.metric, "severity": a.severity,
            "score": a.score, "detector": a.detector, "started_at": a.started_at.isoformat(), "status": a.status}


@router.patch("/{alert_id}")
async def update_alert(alert_id: str, payload: dict, db: AsyncSession = Depends(get_db), _=Depends(require_role("engineer", "admin"))):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(status_code=404, detail="Alert not found")
    if "status" in payload:
        a.status = payload["status"]
    if payload.get("status") == "resolved":
        from datetime import datetime, timezone
        a.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    return {"id": str(a.id), "status": a.status}
