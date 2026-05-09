from sqlalchemy import Column, Boolean, BigInteger, Date, Numeric, Text, String, TIMESTAMP, DateTime
from sqlalchemy.sql import func
from app.db.base import Base



class Leave(Base):
    __tablename__ = "leaves"

    id = Column(BigInteger, primary_key=True)

    employee_id = Column(BigInteger)
    reporting_employee_id = Column(BigInteger)

    start_date = Column(Date)
    end_date = Column(Date)

    leave_type_id = Column(BigInteger)
    no_of_days = Column(Numeric(5, 2))

    comments = Column(Text)
    status = Column(String(20), default="PENDING")
    cc_emails = Column(Text)
    is_half_day = Column(Boolean, default=False)
    half_day_type = Column(String(20))  # FIRST_HALF / SECOND_HALF

    created_by = Column(BigInteger)
    approved_by = Column(BigInteger)
    approved_at = Column(DateTime)
    rejected_by = Column(BigInteger)
    rejected_at = Column(DateTime)
    rejection_reason = Column(Text)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())