from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from app.core.database import get_db
from app.models import DemoRequest

router = APIRouter(prefix="/public", tags=["public"])

class DemoRequestCreate(BaseModel):
    name: str
    email: EmailStr
    company: str | None = None
    role: str | None = None
    message: str | None = None

@router.post("/demo-request", status_code=201)
async def create_demo_request(req: DemoRequestCreate, db: AsyncSession = Depends(get_db)):
    demo = DemoRequest(
        name=req.name,
        email=req.email,
        company=req.company,
        role=req.role,
        message=req.message
    )
    db.add(demo)
    await db.commit()
    await db.refresh(demo)
    return {"id": str(demo.id), "status": "received"}
