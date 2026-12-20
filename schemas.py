from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class JobBase(BaseModel):
    original_filename: str


class JobCreate(JobBase):
    pass


class JobRead(JobBase):
    id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    apk_path: Optional[str] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class JobUpdate(BaseModel):
    status: Optional[str] = None
    apk_path: Optional[str] = None
    error_message: Optional[str] = None


class UploadResponse(BaseModel):
    job_id: int
    message: str


class ErrorResponse(BaseModel):
    detail: str