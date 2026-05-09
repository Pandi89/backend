from sqlalchemy.orm import Session
from app.db.models.employee_document import EmployeeDocument
from app.db.models.employee import Employee
from app.core.exceptions import AppException


# =========================
# CREATE
# =========================
def create_document(db: Session, payload):
    obj = EmployeeDocument(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# =========================
# GET ALL (WITH EMPLOYEE)
# =========================
def get_all_documents(db: Session):
    results = db.query(EmployeeDocument, Employee)\
        .outerjoin(Employee, EmployeeDocument.employee_id == Employee.id)\
        .filter(EmployeeDocument.is_active == True)\
        .all()

    data = []

    for doc, emp in results:
        data.append({
            "id": doc.id,
            "employee_id": doc.employee_id,

            "employee_code": emp.employee_code if emp else None,
            "first_name": emp.first_name if emp else None,
            "last_name": emp.last_name if emp else None,

            "document_type": doc.document_type,
            "document_number": doc.document_number,
            "file_path": doc.file_path,

            "is_active": doc.is_active,
            "uploaded_at": doc.uploaded_at
        })

    return data


# =========================
# GET BY ID (WITH EMPLOYEE)
# =========================
def get_document_by_id(db: Session, id: int):
    result = db.query(EmployeeDocument, Employee)\
        .outerjoin(Employee, EmployeeDocument.employee_id == Employee.id)\
        .filter(EmployeeDocument.id == id)\
        .first()

    if not result:
        raise AppException("Document not found")

    doc, emp = result

    return {
        "id": doc.id,
        "employee_id": doc.employee_id,

        "employee_code": emp.employee_code if emp else None,
        "first_name": emp.first_name if emp else None,
        "last_name": emp.last_name if emp else None,

        "document_type": doc.document_type,
        "document_number": doc.document_number,
        "file_path": doc.file_path,

        "is_active": doc.is_active,
        "uploaded_at": doc.uploaded_at
    }


# =========================
# UPDATE
# =========================
def update_document(db: Session, id: int, payload):
    obj = db.query(EmployeeDocument).filter(EmployeeDocument.id == id).first()

    if not obj:
        raise AppException("Document not found")

    if not obj.is_active:
        raise AppException("Cannot update inactive document")

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)

    return obj


# =========================
# SOFT DELETE
# =========================
def soft_delete_document(db: Session, id: int):
    obj = db.query(EmployeeDocument).filter(EmployeeDocument.id == id).first()

    if not obj:
        raise AppException("Document not found")

    if not obj.is_active:
        raise AppException("Already deleted")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj