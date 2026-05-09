from sqlalchemy import Column, BigInteger, String, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class Designation(Base):
    __tablename__ = "designations"

    id = Column(BigInteger, primary_key=True, index=True)

    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)

    department_id = Column(BigInteger)  # no FK (UI handles)

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())