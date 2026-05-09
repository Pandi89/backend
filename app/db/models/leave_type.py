from sqlalchemy import Column, BigInteger, String, Boolean, Text, Numeric, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class LeaveType(Base):
    __tablename__ = "leave_types"

    id = Column(BigInteger, primary_key=True, index=True)

    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)

    max_per_year = Column(Numeric(5,2))
    carry_forward = Column(Boolean, default=False)
    encashable = Column(Boolean, default=False)

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())