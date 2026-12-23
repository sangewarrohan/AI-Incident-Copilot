from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Incident, IncidentAlert, Alert
import uuid

router = APIRouter(prefix="/incidents", tags=["incidents"])

@router.get("")
async def list_incidents(status: str = None, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    q = select(Incident)
    if status:
        q = q.where(Incident.status == status)
    q = q.order_by(Incident.started_at.desc()).limit(100)
    result = await db.execute(q)
    return result.scalars().all()

@router.get("/{incident_id}")
async def get_incident(incident_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    inc = result.scalar_one_or_none()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Get associated alerts
    alerts_result = await db.execute(
        select(Alert).join(IncidentAlert).where(IncidentAlert.incident_id == incident_id)
    )
    alerts = alerts_result.scalars().all()

    return {
        "id": str(inc.id),
        "title": inc.title,
        "status": inc.status,
        "severity": inc.severity,
        "summary": inc.summary,
        "started_at": inc.started_at.isoformat(),
        "alerts": [{"id": str(a.id), "metric": a.metric, "severity": a.severity} for a in alerts]
    }

@router.patch("/{incident_id}")
async def update_incident(incident_id: str, payload: dict, db: AsyncSession = Depends(get_db), _=Depends(require_role("engineer", "admin"))):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    inc = result.scalar_one_or_none()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")

    if "status" in payload:
        inc.status = payload["status"]
    if "summary" in payload:
        inc.summary = payload["summary"]

    await db.commit()
    return {"id": str(inc.id), "status": inc.status}
