from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from app.db.base import Base

class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, index=True)
    state_id = Column(Integer, ForeignKey("states.id"))

    name = Column(String(100), nullable=False)

    is_active = Column(Boolean, default=True)
    is_base_location = Column(Boolean, default=False)

    created_at = Column(TIMESTAMP, server_default=func.now())