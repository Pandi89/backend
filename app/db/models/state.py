from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base

class State(Base):
    __tablename__ = "states"

    id = Column(Integer, primary_key=True, index=True)
    country_id = Column(Integer, ForeignKey("countries.id"))

    name = Column(String(100), nullable=False)
    code = Column(String(10))

    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())