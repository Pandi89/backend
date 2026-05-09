from sqlalchemy import Column, BigInteger, String, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(BigInteger, primary_key=True, index=True)

    client_code = Column(String(50), unique=True, nullable=False)
    client_name = Column(String(150), nullable=False)

    contact_person = Column(String(150))
    contact_email = Column(String(150))
    contact_phone = Column(String(20))
    address = Column(Text)

    status = Column(String(20), default="ACTIVE")

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())