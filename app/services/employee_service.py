from sqlalchemy.orm import Session, aliased
from sqlalchemy import or_
from app.db.models.employee import Employee
from app.db.models.department import Department
from app.db.models.designation import Designation
from app.db.models.business_unit import BusinessUnit
from app.db.models.city import City
from app.core.exceptions import AppException
from app.utils.email import send_email
from app.db.models.user import User
from app.db.models.onboarding_request import OnboardingRequest


def create_employee(db: Session, payload):
    # Mandatory validation
    if not payload.employee_code or not payload.email or not payload.phone_number or not payload.aadhar_number:
        raise AppException("Mandatory fields missing")

    # Duplicate check
    existing = db.query(Employee).filter(
        (Employee.employee_code == payload.employee_code) |
        (Employee.email == payload.email)
    ).first()

    if existing:
        raise AppException("Employee already exists")

    emp = Employee(**payload.dict())

    if emp.is_active is None:
        emp.is_active = True

    db.add(emp)
    db.commit()
    db.refresh(emp)

    user = User(
        employee_id=emp.id,
        email=None,            # IT will update later
        is_active=False
    )

    db.add(user)
    db.commit()

    request = OnboardingRequest(
        employee_id=emp.id,
        user_id=user.id,
        status="PENDING"
    )

    db.add(request)
    db.commit()

    approval_link = f"http://localhost:8000/onboarding/approve-page/{request.id}"
    reject_link = f"http://localhost:8000/onboarding/reject-page/{request.id}"

    send_email(
        to_email="tpandi@apeironengg.com",
        subject="New Employee - Create Official Email",
        body=f"""
        New employee created:

        Name: {emp.first_name}
        Employee Code: {emp.employee_code}
        Personal Email: {emp.email}

        ---------------------------------------

        Approve & Create Email:
        {approval_link}

        Reject Request:
        {reject_link}
        """
    )

    return emp


def get_all_employees(db: Session):
    return db.query(Employee).filter(
        or_(Employee.is_active == True, Employee.is_active == None)
    ).all()


def get_employee_by_id(db: Session, id: int):

    manager = aliased(Employee)

    record = (
        db.query(
            Employee,
            Department.name,
            Designation.name,
            BusinessUnit.name,
            manager.first_name,
            manager.last_name,
            City.name
        )
        .outerjoin(Department, Department.id == Employee.department_id)
        .outerjoin(Designation, Designation.id == Employee.designation_id)
        .outerjoin(BusinessUnit, BusinessUnit.id == Employee.business_unit_id)
        .outerjoin(manager, manager.id == Employee.manager_id)
        .outerjoin(City, City.id == Employee.base_location_id)
        .filter(Employee.id == id, Employee.is_active == True)
        .first()
    )

    if not record:
        raise AppException("Employee not found")

    return record


def update_employee(db: Session, id: int, payload):
    emp = db.query(Employee).filter(Employee.id == id, Employee.is_active == True).first()

    if not emp:
        raise AppException("Employee not found or inactive")

    update_data = payload.dict(exclude_unset=True)

    if not update_data:
        raise AppException("No fields provided for update")

    for key, value in update_data.items():
        setattr(emp, key, value)

    db.commit()
    db.refresh(emp)

    return emp


def soft_delete_employee(db: Session, id: int):
    emp = db.query(Employee).filter(Employee.id == id, Employee.is_active == True).first()

    if not emp:
        raise AppException("Employee not found or already deleted")

    emp.is_active = False

    db.commit()

    return emp


def get_manager_details_by_employee_code(db: Session, employee_code: str):
    emp = db.query(Employee).filter(
        Employee.employee_code == employee_code
    ).first()

    if not emp:
        raise AppException("Employee not found")

    result = db.query(Employee, User)\
        .outerjoin(User, User.employee_id == Employee.id)\
        .filter(Employee.id == emp.manager_id)\
        .first()

    if not result:
        return {"message": "No manager assigned"}

    manager, user = result

    return {
        "employee_code": emp.employee_code,
        "manager_id": manager.id,
        "manager_employee_code": manager.employee_code,
        "manager_first_name": manager.first_name,
        "manager_last_name": manager.last_name,
        "manager_email": user.email if user else None
    }