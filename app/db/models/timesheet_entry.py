from sqlalchemy import Column, BigInteger, Date, Numeric, Boolean, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class TimesheetEntry(Base):
    __tablename__ = "timesheet_entries"

    id = Column(BigInteger, primary_key=True, index=True)

    timesheet_id = Column(BigInteger, nullable=False)

    work_date = Column(Date, nullable=False)

    project_id = Column(BigInteger, nullable=True)  # 🔥 allow null initially
    task_id = Column(BigInteger, nullable=True)

    hours = Column(Numeric(5, 2), default=0)

    is_weekend = Column(Boolean, default=False)
    is_holiday = Column(Boolean, default=False)

    remarks = Column(Text)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())