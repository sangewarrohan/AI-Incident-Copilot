from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import require_role, get_current_user
from app.models import Service
from app.schemas.common import ServiceOut, ServiceCreate, ServiceUpdate
import uuid

router = APIRouter(prefix="/services", tags=["services"])


@router.get("", response_model=list[ServiceOut])
async def list_services(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Service))
    return result.scalars().all()


@router.post("", response_model=ServiceOut, status_code=201)
async def create_service(req: ServiceCreate, db: AsyncSession = Depends(get_db), _=Depends(require_role("admin"))):
    svc = Service(name=req.name, description=req.description, dependency_of=req.dependency_of or [])
    db.add(svc)
    await db.commit()
    await db.refresh(svc)
    return svc


@router.get("/{service_id}", response_model=ServiceOut)
async def get_service(service_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Service).where(Service.id == service_id))
    svc = result.scalar_one_or_none()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    return svc


@router.patch("/{service_id}", response_model=ServiceOut)
async def update_service(service_id: str, req: ServiceUpdate, db: AsyncSession = Depends(get_db), _=Depends(require_role("admin"))):
    result = await db.execute(select(Service).where(Service.id == service_id))
    svc = result.scalar_one_or_none()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    if req.name is not None:
        svc.name = req.name
    if req.description is not None:
        svc.description = req.description
    if req.dependency_of is not None:
        svc.dependency_of = [uuid.UUID(x) for x in req.dependency_of]
    await db.commit()
    await db.refresh(svc)
    return svc


@router.delete("/{service_id}", status_code=204)
async def delete_service(service_id: str, db: AsyncSession = Depends(get_db), _=Depends(require_role("admin"))):
    result = await db.execute(select(Service).where(Service.id == service_id))
    svc = result.scalar_one_or_none()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    await db.delete(svc)
    await db.commit()
