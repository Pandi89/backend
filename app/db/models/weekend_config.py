from sqlalchemy import Column, BigInteger, Integer, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base


class WeekendConfig(Base):
    __tablename__ = "weekend_config"

    id = Column(BigInteger, primary_key=True, index=True)

    country_id = Column(BigInteger)
    location_id = Column(BigInteger)

    year = Column(Integer, nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0=Sun

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())