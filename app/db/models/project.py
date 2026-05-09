from sqlalchemy import Column, BigInteger, String, Text, Boolean, TIMESTAMP, Date, Numeric
from sqlalchemy.sql import func
from app.db.base import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(BigInteger, primary_key=True, index=True)

    project_code = Column(String(50), unique=True, nullable=False)
    project_name = Column(String(150), nullable=False)

    description = Column(Text)

    client_id = Column(BigInteger)
    project_manager = Column(BigInteger)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date)

    status = Column(String(20), default="PLANNED")

    budget_amount = Column(Numeric(15, 2))
    currency = Column(String(10), default="INR")

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())