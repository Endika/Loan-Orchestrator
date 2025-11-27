from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from app.infrastructure.services.auth_service import AuthService

router = APIRouter()


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserLogin(BaseModel):
    username: str
    password: str


# Simple in-memory user store (in production, use a database)
# For demo purposes, default user: admin / admin
USERS_DB = {
    "admin": {
        "username": "admin",
        "hashed_password": AuthService.get_password_hash("admin"),
    }
}


def authenticate_user(username: str, password: str) -> bool:
    user = USERS_DB.get(username)
    if not user:
        return False
    return AuthService.verify_password(password, user["hashed_password"])


@router.post("/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = AuthService.create_access_token(data={"sub": form_data.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/auth/login-json", response_model=Token)
async def login_json(user_data: UserLogin):
    if not authenticate_user(user_data.username, user_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = AuthService.create_access_token(data={"sub": user_data.username})
    return {"access_token": access_token, "token_type": "bearer"}
