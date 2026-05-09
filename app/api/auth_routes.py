from fastapi import APIRouter, Depends, Form, Query
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse
from fastapi import Depends
from app.core.dependencies import get_current_user_id

from app.db.session import SessionLocal
from app.services.auth_service import set_password, login_user, change_password, forgot_password, reset_password, refresh_access_token, keep_alive, logout, logout_all_devices
from app.core.response import success_response
from app.schemas.auth import ChangePasswordRequest, ForgotPasswordRequest, ResetPasswordRequest, RefreshTokenRequest, LogoutRequest


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# RESET PASSWORD PAGE
# =========================
@router.get("/reset-password", response_class=HTMLResponse)
def reset_password_page(token: str = Query(...)):
    return f"""
    <html>
        <body style="font-family:Arial;">
            <h2>Set Your Password</h2>

            <form action="/auth/reset-password" method="post">
                <input type="hidden" name="token" value="{token}" />

                <label>New Password:</label><br><br>
                <input type="password" name="password" required /><br><br>

                <label>Confirm Password:</label><br><br>
                <input type="password" name="confirm_password" required /><br><br>

                <button type="submit" style="padding:10px;">
                    Set Password
                </button>
            </form>
        </body>
    </html>
    """


# =========================
# RESET PASSWORD API
# =========================
@router.post("/reset-password", response_class=HTMLResponse)
def reset_password(
    token: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Password match validation
    if password != confirm_password:
        return """
        <html>
            <body>
                <h3 style="color:red;"> Passwords do not match</h3>
            </body>
        </html>
        """

    #  Optional: password strength
    if len(password) < 6:
        return """
        <html>
            <body>
                <h3 style="color:red;"> Password must be at least 6 characters</h3>
            </body>
        </html>
        """

    if len(password) > 128:
        return "<h3>Password too long (max 128 chars)</h3>"

    result = set_password(db, token, password)

    return f"""
    <html>
        <body>
            <h2 style="color:green;"> Password Set Successfully</h2>
            <p>{result['message']}</p>
        </body>
    </html>
    """


@router.post("/login")
def login(payload: dict, db: Session = Depends(get_db)):
    result = login_user(db, payload["email"], payload["password"])
    return success_response(result)


@router.post("/change-password")
def change_password_api(payload: ChangePasswordRequest, db: Session = Depends(get_db)):
    result = change_password(db, payload)
    return success_response(result, "Password updated")


@router.post("/forgot-password")
def forgot_password_api(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    result = forgot_password(db, payload)
    return success_response(result, "Email sent")


@router.post("/reset-password-api")
def reset_password_api(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    result = reset_password(db, payload)
    return success_response(result, "Password reset successful")


@router.post("/refresh-token")
def refresh_token_api(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    result = refresh_access_token(db, payload.refresh_token)
    return success_response(result, "Token refreshed")


@router.post("/keep-alive")
def keep_alive_api(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    result = keep_alive(db, payload.refresh_token)
    return success_response(result, "Session extended")


@router.post("/logout")
def logout_api(payload: LogoutRequest, db: Session = Depends(get_db)):
    result = logout(db, payload.refresh_token)
    return success_response(result, "Logout successful")


@router.post("/logout-all")
def logout_all_api(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    result = logout_all_devices(db, user_id)
    return success_response(result, "Logged out from all devices")