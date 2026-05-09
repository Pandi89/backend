from sqlalchemy import Column, BigInteger, Integer, Numeric, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class LeaveAllocation(Base):
    __tablename__ = "leave_allocation"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_id = Column(BigInteger, nullable=False)
    leave_type_id = Column(BigInteger, nullable=False)
    year = Column(Integer, nullable=False)

    allocated_leaves = Column(Numeric(5, 2), default=0)
    carry_forward_leaves = Column(Numeric(5, 2), default=0)
    used_leaves = Column(Numeric(5, 2), default=0)
    applied_leaves = Column(Numeric(5, 2), default=0)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())