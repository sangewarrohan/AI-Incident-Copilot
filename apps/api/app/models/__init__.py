from sqlalchemy import Column, String, Text, Boolean, Integer, BigInteger, Double, DateTime, ForeignKey, JSON, ARRAY, CheckConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


def uuid_pk():
    return Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class User(Base):
    __tablename__ = "users"
    id = uuid_pk()
    email = Column(Text, unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    display_name = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    roles = relationship("UserRole", back_populates="user", cascade="all, delete-orphan")


class Role(Base):
    __tablename__ = "roles"
    id = uuid_pk()
    name = Column(Text, unique=True, nullable=False)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    user = relationship("User", back_populates="roles")
    role = relationship("Role")


class Service(Base):
    __tablename__ = "services"
    id = uuid_pk()
    name = Column(Text, unique=True, nullable=False)
    description = Column(Text)
    dependency_of = Column(ARRAY(UUID(as_uuid=True)), default=list)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class Metric(Base):
    __tablename__ = "metrics"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    name = Column(Text, nullable=False)
    value = Column(Double, nullable=False)
    labels = Column(JSONB, default=dict)
    ts = Column(TIMESTAMP(timezone=True), nullable=False)
    ingested_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    __table_args__ = (UniqueConstraint("service_id", "name", "ts", name="uq_metric"),)


class Log(Base):
    __tablename__ = "logs"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    level = Column(Text, nullable=False)
    message = Column(Text, nullable=False)
    template = Column(Text)
    cluster_id = Column(Integer)
    extra = Column(JSONB, default=dict)
    ts = Column(TIMESTAMP(timezone=True), nullable=False)
    ingested_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    embedding = Column(JSONB)  # placeholder; use pgvector vector in migration
    __table_args__ = (UniqueConstraint("service_id", "ts", "message", name="uq_log"),)


class Alert(Base):
    __tablename__ = "alerts"
    id = uuid_pk()
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    metric = Column(Text, nullable=False)
    severity = Column(Text, nullable=False)
    score = Column(Double)
    detector = Column(Text)
    started_at = Column(TIMESTAMP(timezone=True), nullable=False)
    resolved_at = Column(TIMESTAMP(timezone=True))
    status = Column(Text, default="open")
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class Incident(Base):
    __tablename__ = "incidents"
    id = uuid_pk()
    title = Column(Text, nullable=False)
    severity = Column(Text)
    status = Column(Text, default="open")
    started_at = Column(TIMESTAMP(timezone=True), nullable=False)
    resolved_at = Column(TIMESTAMP(timezone=True))
    summary = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())


class IncidentAlert(Base):
    __tablename__ = "incident_alerts"
    incident_id = Column(UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="CASCADE"), primary_key=True)
    alert_id = Column(UUID(as_uuid=True), ForeignKey("alerts.id", ondelete="CASCADE"), primary_key=True)


class RootCauseCandidate(Base):
    __tablename__ = "root_cause_candidates"
    id = uuid_pk()
    incident_id = Column(UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id"))
    rank = Column(Integer, nullable=False)
    score = Column(Double)
    reason = Column(Text)
    evidence_ids = Column(ARRAY(UUID(as_uuid=True)), default=list)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = uuid_pk()
    incident_id = Column(UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    citations = Column(JSONB, default=list)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class Runbook(Base):
    __tablename__ = "runbooks"
    id = uuid_pk()
    title = Column(Text, nullable=False)
    body = Column(Text, nullable=False)
    embedding = Column(JSONB)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())


class ModelRun(Base):
    __tablename__ = "model_runs"
    id = uuid_pk()
    detector = Column(Text, nullable=False)
    version = Column(Text, nullable=False)
    params = Column(JSONB, default=dict)
    metrics = Column(JSONB, default=dict)
    trained_on_start = Column(TIMESTAMP(timezone=True))
    trained_on_end = Column(TIMESTAMP(timezone=True))
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(Text, nullable=False)
    target_type = Column(Text)
    target_id = Column(Text)
    details = Column(JSONB, default=dict)
    ip = Column(INET)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class InjectorGroundTruth(Base):
    __tablename__ = "injector_ground_truth"
    id = uuid_pk()
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id"))
    fault_type = Column(Text, nullable=False)
    started_at = Column(TIMESTAMP(timezone=True), nullable=False)
    ended_at = Column(TIMESTAMP(timezone=True))
    details = Column(JSONB, default=dict)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())


class DemoRequest(Base):
    __tablename__ = "demo_requests"
    id = uuid_pk()
    name = Column(Text, nullable=False)
    email = Column(Text, nullable=False)
    company = Column(Text)
    role = Column(Text)
    message = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
