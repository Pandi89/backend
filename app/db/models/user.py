from sqlalchemy import Column, BigInteger, Boolean, Text, Integer, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_id = Column(BigInteger, ForeignKey("employees.id"), nullable=True)

    email = Column(Text, unique=True, nullable=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)

    is_active = Column(Boolean, default=False, nullable=False)
    is_project_manager = Column(Boolean, default=False, nullable=False)
    is_reporting_manager = Column(Boolean, default=False, nullable=False)

    password_hash = Column(Text, nullable=True)
    password_set_at = Column(TIMESTAMP(timezone=True))

    last_login_at = Column(TIMESTAMP(timezone=True))

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())

    employee = relationship("Employee", backref="user")
    role = relationship("Role", backref="users")