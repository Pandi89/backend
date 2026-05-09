import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from app.db.models.password_reset_token import PasswordResetToken
from app.db.models.user import User
from app.core.exceptions import AppException
from app.core.security import hash_password, verify_password, create_access_token
from app.utils.email import send_email
from app.core.security import create_refresh_token
from app.db.models.refresh_token import RefreshToken



def set_password(db: Session, token: str, new_password: str):
    record = db.query(PasswordResetToken).filter_by(token=token).first()

    if not record:
        raise AppException("Invalid token")

    if record.used_at:
        raise AppException("Token already used")

    # FIXED: timezone-aware comparison
    if record.expires_at < datetime.now(timezone.utc):
        raise AppException("Token expired")

    user = db.query(User).filter_by(id=record.user_id).first()

    if not user:
        raise AppException("User not found")

    # Set password
    user.password_hash = hash_password(new_password)
    user.is_active = True
    user.password_set_at = datetime.now(timezone.utc)

    # Mark token used
    record.used_at = datetime.now(timezone.utc)

    db.commit()

    return {"message": "Password set successfully. You can now login."}


def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise AppException("Invalid credentials")

    if not user.password_hash:
        raise AppException("Password not set")

    if not verify_password(password, user.password_hash):
        raise AppException("Invalid credentials")

    if not user.is_active:
        raise AppException("User not active")

    # Access Token
    access_token = create_access_token({
        "user_id": user.id,
        "role_id": user.role_id
    })

    # Refresh Token
    refresh_token = create_refresh_token()

    db_token = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)
    )

    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def change_password(db: Session, payload):
    user = db.query(User).filter(User.id == payload.user_id).first()

    if not user:
        raise AppException("User not found")

    # Verify old password
    if not verify_password(payload.old_password, user.password_hash):
        raise AppException("Old password is incorrect")

    # New password match
    if payload.new_password != payload.confirm_password:
        raise AppException("Passwords do not match")

    # Prevent same password reuse
    if verify_password(payload.new_password, user.password_hash):
        raise AppException("New password cannot be same as old password")

    # Hash new password
    user.password_hash = hash_password(payload.new_password)
    user.password_set_at = datetime.now(timezone.utc)

    db.commit()

    return {"message": "Password changed successfully"}


def forgot_password(db, payload):
    user = db.query(User).filter(User.email == payload.email).first()

    if not user:
        raise AppException("User not found")

    if not user.is_active:
        raise AppException("User is inactive")

    # Generate token
    token = str(uuid.uuid4())

    reset = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
    )

    db.add(reset)
    db.commit()

    # Send email
    send_email(
        to_email=user.email,
        subject="Reset Your Password",
        body=f"""
        Click below to reset your password:

        http://localhost:8000/auth/reset-password?token={token}

        This link expires in 15 minutes.
        """
    )

    return {"message": "Reset link sent to your email"}


def reset_password(db, payload):
    record = db.query(PasswordResetToken).filter_by(token=payload.token).first()

    if not record:
        raise AppException("Invalid token")

    if record.used_at:
        raise AppException("Token already used")

    if record.expires_at < datetime.now(timezone.utc):
        raise AppException("Token expired")

    if payload.new_password != payload.confirm_password:
        raise AppException("Passwords do not match")

    user = db.query(User).filter_by(id=record.user_id).first()

    if not user:
        raise AppException("User not found")

    # Update password
    user.password_hash = hash_password(payload.new_password)
    user.password_set_at = datetime.now(timezone.utc)
    user.is_active = True

    # Mark token used
    record.used_at = datetime.now(timezone.utc)

    db.commit()

    return {"message": "Password reset successful"}


def refresh_access_token(db: Session, refresh_token: str):
    record = db.query(RefreshToken).filter_by(token=refresh_token).first()

    if not record:
        raise AppException("Invalid refresh token")

    if record.revoked:
        raise AppException("Token revoked")

    if record.expires_at < datetime.now(timezone.utc):
        raise AppException("Refresh token expired")

    user = db.query(User).filter(User.id == record.user_id).first()

    if not user:
        raise AppException("User not found")

    # Generate new access token
    access_token = create_access_token({
        "user_id": user.id,
        "role_id": user.role_id
    })

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }




def keep_alive(db: Session, refresh_token: str):
    record = db.query(RefreshToken).filter_by(token=refresh_token).first()

    if not record:
        raise AppException("Invalid refresh token")

    if record.revoked:
        raise AppException("Token revoked")

    if record.expires_at < datetime.now(timezone.utc):
        raise AppException("Session expired")

    user = db.query(User).filter(User.id == record.user_id).first()

    if not user:
        raise AppException("User not found")

    # Extend expiry (sliding window)
    record.expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    access_token = create_access_token({
        "user_id": user.id,
        "role_id": user.role_id
    })

    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": record.token,
        "message": "Session extended"
    }


def logout(db: Session, refresh_token: str):
    record = db.query(RefreshToken).filter_by(token=refresh_token).first()

    if not record:
        # Don't expose info → security
        return {"message": "Logged out"}

    record.revoked = True
    record.last_used_at = datetime.now(timezone.utc)

    db.commit()

    return {"message": "Logged out successfully"}


def logout_all_devices(db: Session, user_id: int):
    db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.revoked == False
    ).update({
        "revoked": True,
        "last_used_at": datetime.now(timezone.utc)
    })

    db.commit()

    return {"message": "Logged out from all devices"}