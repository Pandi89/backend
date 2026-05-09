from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.user_service import ( process_manual_user_updates, update_user_email_role, get_all_users,
    get_user_by_id, get_project_managers, get_reporting_managers )
from app.core.response import success_response
from app.core.rbac import require_roles
from app.utils.serializer import serialize_user
from app.schemas.user import UserUpdate

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/sync-it-updates")
def sync_it_updates(db: Session = Depends(get_db)):
    result = process_manual_user_updates(db)
    return success_response(result, "Manual updates processed")

@router.get("/project-managers")
def project_managers(db: Session = Depends(get_db)):
    data = get_project_managers(db)
    return success_response(data)


@router.get("/reporting-managers")
def reporting_managers(db: Session = Depends(get_db)):
    data = get_reporting_managers(db)
    return success_response(data)


@router.put("/{user_id}")
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db)
):
    updated = update_user_email_role(db, user_id, payload)

    return success_response(
        {
            column.name: getattr(updated, column.name)
            for column in updated.__table__.columns
        },
        "User updated"
    )


@router.get("/")
def get_users(
    db: Session = Depends(get_db),
    #user=Depends(require_roles(2, 4))  # IT, ADMIN
):
    users = get_all_users(db)

    return success_response(
        [serialize_user(u) for u in users],
        "Users fetched successfully"
    )

@router.get("/{user_id}")
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    #user=Depends(require_roles(2, 4))
):
    u = get_user_by_id(db, user_id)

    return success_response(
        serialize_user(u),
        "User fetched successfully"
    )
