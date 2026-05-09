from sqlalchemy import Column, BigInteger, Date, String, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class EmployeeProject(Base):
    __tablename__ = "employee_projects"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_id = Column(BigInteger, nullable=False)
    project_id = Column(BigInteger, nullable=False)

    assigned_date = Column(Date, nullable=False)
    allocation_start_date = Column(Date, nullable=False)
    allocation_end_date = Column(Date)

    expected_release_date = Column(Date)
    actual_release_date = Column(Date)

    status = Column(String(20), default="ALLOCATED")

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    assigned_by = Column(BigInteger)
    deassigned_by = Column(BigInteger)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())