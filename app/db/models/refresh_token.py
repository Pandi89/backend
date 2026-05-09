from sqlalchemy import Column, BigInteger, String, TIMESTAMP, Boolean
from sqlalchemy.sql import func
from app.db.base import Base


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(BigInteger, primary_key=True, index=True)

    user_id = Column(BigInteger, nullable=False)
    token = Column(String(255), unique=True, nullable=False)

    expires_at = Column(TIMESTAMP(timezone=True), nullable=False)
    revoked = Column(Boolean, default=False)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())