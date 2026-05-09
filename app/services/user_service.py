import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import true
from sqlalchemy.orm import Session
from app.db.models.user import User
from app.db.models.password_reset_token import PasswordResetToken
from app.utils.email import send_email
from app.core.exceptions import AppException
from app.core.security import hash_password
from app.db.models.employee import Employee
from app.db.models.role import Role

def process_manual_user_updates(db: Session):
    users = db.query(User).filter(
        User.email != None,
        User.role_id != None,
        User.password_hash == None
    ).all()

    results = []

    for user in users:
        # Check existing token
        existing_token = db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at == None
        ).first()

        if existing_token:
            continue

        # Generate OTP
        token = str(uuid.uuid4())

        reset = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=datetime.utcnow() + timedelta(minutes=15)
        )

        db.add(reset)

        # Send email
        send_email(
            to_email=user.email,
            subject="Welcome to ApeironOne",
            body=f"""
            Your account has been configured.

            Role ID: {user.role_id}

            Set your password:
            http://localhost:8000/reset-password?token={token}

            This link expires in 15 minutes.
            """
        )

        results.append({
            "user_id": user.id,
            "email": user.email,
            "role_id": user.role_id,
            "status": "OTP sent"
        })

    db.commit()

    return results


def update_user_email_role(db: Session, user_id: int, payload):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise AppException("User not found")

    update_data = payload.dict(exclude_unset=True)

    send_reset_email = False

    # =========================
    # EMAIL UPDATE
    # =========================
    if "email" in update_data:
        user.email = update_data["email"]
        send_reset_email = True

        if "is_active" not in update_data:
            user.is_active = False

    # =========================
    # ROLE UPDATE
    # =========================
    if "role_id" in update_data:
        user.role_id = update_data["role_id"]

        # OPTIONAL (recommended)
        send_reset_email = True

    # =========================
    # FLAGS UPDATE
    # =========================
    if "is_project_manager" in update_data:
        user.is_project_manager = update_data["is_project_manager"]

    if "is_reporting_manager" in update_data:
        user.is_reporting_manager = update_data["is_reporting_manager"]

    if "is_active" in update_data:
        user.is_active = update_data["is_active"]

    # =========================
    # PASSWORD UPDATE (DIRECT)
    # =========================
    if "password" in update_data:
        user.password_hash = hash_password(update_data["password"])
        user.password_set_at = datetime.now(timezone.utc)
        user.is_active = True

        send_reset_email = False  # no need email

    # =========================
    # GENERATE RESET TOKEN
    # =========================
    token = None

    if send_reset_email and user.email:
        token = str(uuid.uuid4())

        reset = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
        )

        db.add(reset)

    db.commit()
    db.refresh(user)

    # =========================
    # SEND EMAIL
    # =========================
    if send_reset_email and token:
        send_email(
            to_email=user.email,
            subject="Set Your Password - ApeironOne",
            body=f"""
            Your account has been updated by IT team.

            Please set your password using below link:

            http://localhost:8000/auth/reset-password?token={token}

            This link expires in 15 minutes.
            """
        )

    return user

def get_all_users(db: Session):
    users = db.query(User).all()

    result = []

    for u in users:
        emp = db.query(Employee).filter(Employee.id == u.employee_id).first()
        role = db.query(Role).filter(Role.id == u.role_id).first()

        result.append({
            "id": u.id,
            "employee_id": u.employee_id,
            "role_id": u.role_id,

            # Employee details
            "employee_code": emp.employee_code if emp else None,
            "first_name": emp.first_name if emp else None,
            "last_name": emp.last_name if emp else None,
            "employee_email": emp.email if emp else None,

            # User fields
            "email": u.email,
            "role_name": role.name if role else None,
            "is_active": u.is_active,
            "is_project_manager": u.is_project_manager,
            "is_reporting_manager": u.is_reporting_manager,
            "last_login_at": u.last_login_at,
            "created_at": u.created_at
        })

    return result


def get_user_by_id(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise AppException("User not found")

    emp = db.query(Employee).filter(Employee.id == user.employee_id).first()

    role = db.query(Role).filter(Role.id == user.role_id).first()

    return {
        "id": user.id,
        "employee_id": user.employee_id,
        "role_id": user.role_id,

        "employee_code": emp.employee_code if emp else None,
        "first_name": emp.first_name if emp else None,
        "last_name": emp.last_name if emp else None,
        "employee_email": emp.email if emp else None,

        "email": user.email,

        "role_name": role.name if role else None,

        "is_active": user.is_active,
        "is_project_manager": user.is_project_manager,
        "is_reporting_manager": user.is_reporting_manager,
        "last_login_at": user.last_login_at,
        "created_at": user.created_at
    }


def get_project_managers(db: Session):
    users = db.query(User).filter(
        User.is_project_manager == true(),
        User.is_active == True
    ).all()

    result = []

    for u in users:
        emp = db.query(Employee).filter(Employee.id == u.employee_id).first()

        result.append({
            "id": u.id,
            "employee_id": u.employee_id,
            "email": u.email,

            "employee_code": emp.employee_code if emp else None,
            "first_name": emp.first_name if emp else None,
            "last_name": emp.last_name if emp else None
        })

    return result


def get_reporting_managers(db: Session):
    users = db.query(User).filter(
        User.is_reporting_manager == True,
        User.is_active == True
    ).all()

    result = []

    for u in users:
        emp = db.query(Employee).filter(Employee.id == u.employee_id).first()

        result.append({
            "id": u.id,
            "employee_id": u.employee_id,
            "email": u.email,

            "employee_code": emp.employee_code if emp else None,
            "first_name": emp.first_name if emp else None,
            "last_name": emp.last_name if emp else None
        })

    return result