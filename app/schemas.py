
from pydantic import BaseModel, EmailStr, ConfigDict, Field


# 1. Signup request
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# 2. Login request
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# 3. User response
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# 4. Token response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
