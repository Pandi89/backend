from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base

class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    iso2 = Column(String(2), unique=True)
    phone_code = Column(String(10))
    currency = Column(String(3))
    region = Column(String(50))

    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())