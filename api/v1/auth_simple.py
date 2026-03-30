from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool = True


mock_user = {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "is_active": True
}


@router.post("/register", response_model=dict)
async def register(request: RegisterRequest):
    return {
        "success": True,
        "message": "User registered successfully",
        "user": {
            "username": request.username,
            "email": request.email
        }
    }


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    return TokenResponse(
        access_token="mock_access_token_123456"
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token():
    return TokenResponse(
        access_token="mock_access_token_refreshed_789012"
    )


@router.post("/logout", response_model=dict)
async def logout():
    return {
        "success": True,
        "message": "Logged out successfully"
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user():
    return UserResponse(**mock_user)
