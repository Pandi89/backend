from sqlalchemy import Column, BigInteger, String, Boolean, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class EmployeeDocument(Base):
    __tablename__ = "employee_documents"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_id = Column(BigInteger)  # no FK (UI handles)

    document_type = Column(String(50))
    document_number = Column(String(50))
    file_path = Column(Text)

    is_active = Column(Boolean, default=True)

    uploaded_at = Column(TIMESTAMP(timezone=True), server_default=func.now())