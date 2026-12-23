from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import require_role
from app.models import ModelRun

router = APIRouter(prefix="/models", tags=["models"])

@router.get("/runs")
async def list_model_runs(detector: str = None, db: AsyncSession = Depends(get_db)):
    q = select(ModelRun)
    if detector:
        q = q.where(ModelRun.detector == detector)
    result = await db.execute(q)
    return result.scalars().all()
