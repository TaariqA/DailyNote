'''password hashing (CHECK)
password verification (CHECK)
token creation (CHECK)
token validation (CHECK)
extracting the current user from a request (CHECK)
checking if the user is authenticated (CHECK)
optional role/permission checks'''

from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from backend.app.core.config import settings
from backend.app.services.user_logic import get_user_by_email,get_user_by_id
from backend.app.schemas.user import UserOut
from backend.app.db.session import get_db
from backend.app.core.password import password_authenticate
from sqlalchemy.orm import Session

from typing import Optional

from fastapi import Depends, HTTPException, status


def create_access_token(data: dict, expires_minutes: int = settings.access_token_expire_minutes) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes = expires_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm= settings.jwt_algorithm)

def authenticate_user(email: str, password: str, db: Session):
    user = get_user_by_email(email, db)

    if user is None:
        return None

    if not password_authenticate(password, user.password_hash):
        return None
    return user

async def get_current_user(token: str = Depends(settings.oauth2_scheme), db = Depends(get_db)) -> UserOut:
    cred_exec = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=settings.jwt_algorithm)
        id: Optional[str] = payload.get("sub")
        if id is None:
            raise cred_exec
    except JWTError:
        raise cred_exec

    try:
        user_id = int(id)
    except (TypeError, ValueError):
        raise cred_exec

    try:
        user = get_user_by_id(user_id, db)
    except HTTPException:
        raise cred_exec
    return UserOut(email=user.email,name=user.name,user_id=user.id)