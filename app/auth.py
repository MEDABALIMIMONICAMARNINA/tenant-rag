import os
import jwt
from fastapi import Header, HTTPException

SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")


def make_token(user_id: str, tenant_id: str, roles: list[str]) -> str:
    return jwt.encode(
        {"user_id": user_id, "tenant_id": tenant_id, "roles": roles},
        SECRET,
        algorithm="HS256",
    )


def current_user(authorization: str = Header(...)) -> dict:
    try:
        token = authorization.removeprefix("Bearer ").strip()
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
