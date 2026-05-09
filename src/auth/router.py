from fastapi import APIRouter, Depends, HTTPException, Request, status

from sqlalchemy.orm import Session

from src.database.session import get_db

from src.auth.schemas import (
    RegisterRequest,
    RegisterResponse,
    LoginRequest,
    TokenResponse
)

from src.auth.service import (
    create_user,
    authenticate_user
)

from src.core.limiter import limiter


router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterResponse,
    summary="Register a new user",
    description=(
        "Register a new account. "
        "Returns a secret_key that must be used for login. "
        "Store this key securely — it will not be shown again."
    )
)
@limiter.limit("10/10seconds")
def register(
    request: Request,
    payload: RegisterRequest,
    db: Session = Depends(get_db)
):
    result = create_user(
        db,
        payload.username,
        payload.password
    )

    return {
        "message": "User registered successfully",
        "data": result
    }


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=TokenResponse,
    summary="Login and obtain a Bearer token",
    description=(
        "Authenticate with username and secret_key. "
        "Returns a JWT Bearer token valid for 10 minutes."
    )
)
@limiter.limit("10/10seconds")
def login(
    request: Request,
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    token = authenticate_user(
        db,
        payload.username,
        payload.secret_key
    )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "message": "Login successful",
        "token_type": "bearer",
        "access_token": token
    }