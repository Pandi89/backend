from sqlalchemy import Column, BigInteger, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base

class OnboardingRequest(Base):
    __tablename__ = "onboarding_requests"

    id = Column(BigInteger, primary_key=True)
    employee_id = Column(BigInteger, ForeignKey("employees.id"))
    user_id = Column(BigInteger, ForeignKey("users.id"))

    status = Column(String(20), default="PENDING")

    official_email = Column(String)
    rejection_reason = Column(Text)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())