from fastapi import APIRouter, Depends, Form, Query
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse

from app.db.session import SessionLocal
from app.services.onboarding_service import approve_onboarding, reject_onboarding

router = APIRouter(tags=["Onboarding"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# APPROVE (FIXED)
# =========================
@router.post("/approve/{request_id}", response_class=HTMLResponse)
def approve(
    request_id: int,
    official_email: str = Form(None),
    email_q: str = Query(None),
    db: Session = Depends(get_db)
):
    final_email = official_email or email_q

    if not final_email:
        return "<h3>Official email is required</h3>"

    result = approve_onboarding(db, request_id, final_email)

    return f"""
    <html>
        <body>
            <h2 style='color:green;'>✅ Approved</h2>
            <p>{result['message']}</p>
        </body>
    </html>
    """


# =========================
# REJECT (ALREADY WORKING)
# =========================
@router.post("/reject/{request_id}", response_class=HTMLResponse)
def reject(
    request_id: int,
    reason: str = Form(None),
    reason_q: str = Query(None),
    db: Session = Depends(get_db)
):
    final_reason = reason or reason_q

    if not final_reason:
        return "<h3>Reason is required</h3>"

    result = reject_onboarding(db, request_id, final_reason)

    return f"""
    <html>
        <body>
            <h2 style='color:red;'>Rejected</h2>
            <p>{result['message']}</p>
        </body>
    </html>
    """


# =========================
# APPROVE PAGE
# =========================
@router.get("/approve-page/{request_id}", response_class=HTMLResponse)
def approve_page(request_id: int):
    return f"""
    <html>
        <body style="font-family:Arial;">
            <h2>Approve Employee</h2>

            <form action="/onboarding/approve/{request_id}" method="post">
                <label>Official Email:</label><br><br>

                <input type="email" name="official_email" required 
                       style="padding:8px; width:250px;" /><br><br>

                <button type="submit" 
                        style="background:green; color:white; padding:10px;">
                    Approve
                </button>
            </form>
        </body>
    </html>
    """


# =========================
# REJECT PAGE
# =========================
@router.get("/reject-page/{request_id}", response_class=HTMLResponse)
def reject_page(request_id: int):
    return f"""
    <html>
        <body style="font-family:Arial;">
            <h2>Reject Employee</h2>

            <form action="/onboarding/reject/{request_id}" method="post">
                <label>Reason:</label><br><br>

                <input type="text" name="reason" required 
                       style="padding:8px; width:250px;" /><br><br>

                <button type="submit" 
                        style="background:red; color:white; padding:10px;">
                    Reject
                </button>
            </form>
        </body>
    </html>
    """