import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.db.models.onboarding_request import OnboardingRequest
from app.db.models.user import User
from app.db.models.password_reset_token import PasswordResetToken
from app.core.exceptions import AppException
from app.utils.email import send_email


DEFAULT_EMPLOYEE_ROLE_ID = 3

# =========================
# APPROVE
# =========================
def approve_onboarding(db: Session, request_id: int, official_email: str):
    req = db.query(OnboardingRequest).filter_by(id=request_id).first()

    if not req:
        raise AppException("Request not found")

    if req.status != "PENDING":
        raise AppException("Already processed")

    user = db.query(User).filter_by(id=req.user_id).first()

    if user.email:
        raise AppException("User already has email")

    user.role_id = DEFAULT_EMPLOYEE_ROLE_ID

    # Generate OTP
    token = str(uuid.uuid4())

    reset = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
    )

    db.add(reset)

    # Update user
    user.email = official_email
    user.is_active = False

    # Update request
    req.status = "APPROVED"
    req.official_email = official_email

    db.commit()

    # Send email to user
    send_email(
        to_email=official_email,
        subject="Welcome to ApeironOne",
        body=f"""
        Your account is ready.

        Click below to set password:
        http://localhost:8000/auth/reset-password?token={token}

        This link expires in 15 minutes.
        """
    )

    return {"message": "Approved and OTP sent to user"}


# =========================
# REJECT
# =========================
def reject_onboarding(db: Session, request_id: int, reason: str):
    req = db.query(OnboardingRequest).filter_by(id=request_id).first()

    if not req:
        raise AppException("Request not found")

    if req.status != "PENDING":
        raise AppException("Already processed")

    req.status = "REJECTED"
    req.rejection_reason = reason

    db.commit()

    return {"message": "Request rejected successfully"}