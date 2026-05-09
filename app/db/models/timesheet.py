from sqlalchemy import Column, BigInteger, Integer, String, Numeric, TIMESTAMP, Text
from sqlalchemy.sql import func
from app.db.base import Base


class Timesheet(Base):
    __tablename__ = "timesheets"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_id = Column(BigInteger, nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    week = Column(Integer, nullable=False)

    status = Column(String(20), default="DRAFT")

    total_hours = Column(Numeric(6, 2), default=0)

    submitted_at = Column(TIMESTAMP)
    approved_by = Column(BigInteger)
    approved_at = Column(TIMESTAMP)
    rejected_by = Column(BigInteger)
    rejected_at = Column(TIMESTAMP)
    rejection_reason = Column(Text)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())