from sqlalchemy import Column, String, BigInteger, Boolean, Date, Text, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from app.db.base import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(BigInteger, primary_key=True, index=True)

    employee_code = Column(String(30), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100))
    gender = Column(String(20))
    date_of_birth = Column(Date)
    blood_group = Column(String(10))

    email = Column(String, unique=True, nullable=False)
    phone_number = Column(String(20))
    emergency_contact = Column(String(20))
    emergency_contact_number = Column(String(20))

    department_id = Column(BigInteger)
    designation_id = Column(BigInteger)
    business_unit_id = Column(BigInteger)

    manager_id = Column(BigInteger, ForeignKey("employees.id"))

    employment_type = Column(String(30))
    employment_status = Column(String(30), default="ACTIVE")

    date_of_joining = Column(Date, nullable=False)
    is_timesheet = Column(Boolean, default=False)
    date_of_exit = Column(Date)

    pan_number = Column(String(20))
    aadhar_number = Column(String(20))

    address_line1 = Column(Text)
    address_line2 = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    base_location_id = Column(BigInteger)

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())