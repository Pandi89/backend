from sqlalchemy import Column, BigInteger, String, Boolean, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class ProjectTask(Base):
    __tablename__ = "project_tasks"

    id = Column(BigInteger, primary_key=True, index=True)

    project_id = Column(BigInteger, nullable=False)
    task_name = Column(String(150), nullable=False)
    description = Column(Text)

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())