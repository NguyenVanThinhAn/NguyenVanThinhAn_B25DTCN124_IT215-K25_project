from pydantic import BaseModel,EmailStr
from datetime import datetime
from enum import Enum
from typing import Optional

class UserRoles(str, Enum):
    USER="USER"
    ADMIN="ADMIN"

class CreateUser(BaseModel):
    email: EmailStr
    password_hash: str
    full_name: str
    role: UserRoles
    is_active: bool
    created_at: Optional[datetime]

class UpdateUser(BaseModel):
    email: str
    password_hash: str
    full_name: str
    role: UserRoles
    is_active: bool
    updated_at: Optional[datetime]

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: UserRoles
    is_active: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True