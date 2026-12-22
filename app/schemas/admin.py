from typing import Literal

from pydantic import BaseModel, Field

UserRole = Literal["admin", "instructor", "student"]


class AdminCreateUserRequest(BaseModel):
    username: str
    email: str
    full_name: str
    password: str
    role: UserRole = "student"


class AdminChangeRoleRequest(BaseModel):
    role: UserRole


class AdminUpdateSettingsRequest(BaseModel):
    settings: dict[str, str] = Field(default_factory=dict)
