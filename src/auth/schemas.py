from pydantic import BaseModel, field_validator


class RegisterRequest(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError(
                "Username must be at least 3 characters"
            )
        if len(v) > 50:
            raise ValueError(
                "Username must be at most 50 characters"
            )
        if not v.isalnum() and "_" not in v:
            raise ValueError(
                "Username may only contain letters, "
                "numbers, and underscores"
            )
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError(
                "Password must be at least 8 characters"
            )
        if len(v) > 128:
            raise ValueError(
                "Password must be at most 128 characters"
            )
        return v


class RegisterData(BaseModel):
    username: str
    secret_key: str


class RegisterResponse(BaseModel):
    message: str
    data: RegisterData


class LoginRequest(BaseModel):
    username: str
    secret_key: str


class TokenResponse(BaseModel):
    message: str
    access_token: str
    token_type: str