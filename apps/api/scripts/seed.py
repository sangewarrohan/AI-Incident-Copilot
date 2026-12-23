"""Seed database with roles, demo users, services, and runbooks."""
import asyncio
import uuid
from app.core.database import AsyncSessionLocal, engine
from app.models import User, Role, UserRole, Service, Runbook
from passlib.context import CryptContext
from sqlalchemy import select

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

ROLES = ["admin", "engineer", "viewer"]
SERVICES = [
    {"name": "rate-limiter", "description": "Demo rate limiter service"},
    {"name": "task-api", "description": "Demo task API service"},
]
RUNBOOKS = [
    {"title": "High error rate", "body": "# High error rate\nCheck recent deploys, downstream dependencies, and error logs. Roll back if needed."},
    {"title": "Slow database", "body": "# Slow database\nCheck connection pool, slow queries, and DB CPU. Consider killing long-running queries."},
    {"title": "Memory leak", "body": "# Memory leak\nRestart service, capture heap dump, check for unclosed connections or growing caches."},
]


async def seed():
    async with AsyncSessionLocal() as db:
        # roles
        role_map = {}
        for r in ROLES:
            existing = await db.execute(select(Role).where(Role.name == r))
            role = existing.scalar_one_or_none()
            if not role:
                role = Role(name=r)
                db.add(role)
                await db.flush()
            role_map[r] = role

        # admin user (password from env in real usage; default for dev)
        admin_email = "admin@example.com"
        existing = await db.execute(select(User).where(User.email == admin_email))
        if not existing.scalar_one_or_none():
            admin = User(email=admin_email, password_hash=pwd.hash("admin123"), display_name="Admin")
            db.add(admin)
            await db.flush()
            db.add(UserRole(user_id=admin.id, role_id=role_map["admin"].id))

        # services
        for s in SERVICES:
            existing = await db.execute(select(Service).where(Service.name == s["name"]))
            if not existing.scalar_one_or_none():
                db.add(Service(name=s["name"], description=s["description"]))

        # runbooks
        for r in RUNBOOKS:
            existing = await db.execute(select(Runbook).where(Runbook.title == r["title"]))
            if not existing.scalar_one_or_none():
                db.add(Runbook(title=r["title"], body=r["body"]))

        await db.commit()
    print("Seed complete.")


if __name__ == "__main__":
    asyncio.run(seed())
