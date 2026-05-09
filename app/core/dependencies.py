from fastapi import Request
from jose import jwt, JWTError
from app.core.security import SECRET_KEY, ALGORITHM
from app.core.exceptions import AppException


def get_current_user_id(request: Request) -> int:
    auth = request.headers.get("Authorization")

    if not auth:
        raise AppException("Missing Authorization header")

    try:
        scheme, token = auth.split(" ")

        if scheme.lower() != "bearer":
            raise AppException("Invalid auth scheme")

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        user_id = payload.get("user_id")

        if not user_id:
            raise AppException("Invalid token payload")

        return user_id

    except JWTError:
        raise AppException("Invalid or expired token")
    except ValueError:
        raise AppException("Invalid Authorization header format")