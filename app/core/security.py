import bcrypt
import hashlib
from datetime import datetime, timedelta, timezone
from jose import jwt
import uuid


SECRET_KEY = "apeironone-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 7


# 🔐 PASSWORD HASH
def hash_password(password: str) -> str:
    sha_password = hashlib.sha256(password.encode()).hexdigest()
    return bcrypt.hashpw(sha_password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed_password: str) -> bool:
    sha_password = hashlib.sha256(password.encode()).hexdigest()
    return bcrypt.checkpw(sha_password.encode(), hashed_password.encode())


# 🔐 JWT TOKEN
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token():
    return str(uuid.uuid4())