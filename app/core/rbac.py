from fastapi import Depends
from app.core.deps import get_current_user
from app.core.exceptions import AppException


def require_roles(*roles):
    def role_checker(user=Depends(get_current_user)):
        if user["role_id"] not in roles:
            raise AppException("Access denied")
        return user
    return role_checker