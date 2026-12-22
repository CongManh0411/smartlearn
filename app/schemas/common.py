from typing import Optional

from pydantic import BaseModel, Field


class ErrorField(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    status: int
    fields: list[ErrorField] = Field(default_factory=list)


class ApiErrorResponse(BaseModel):
    detail: str
    error: ErrorBody


class MessageResponse(BaseModel):
    message: str
    redirect_to: Optional[str] = None
