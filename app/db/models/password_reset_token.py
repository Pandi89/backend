from sqlalchemy import Column, BigInteger, ForeignKey, TIMESTAMP, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(BigInteger, primary_key=True)

    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)

    token = Column(UUID(as_uuid=True), unique=True, nullable=False)

    expires_at = Column(TIMESTAMP(timezone=True), nullable=False)

    used_at = Column(TIMESTAMP(timezone=True))

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())