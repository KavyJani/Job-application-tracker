from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ApplicationStatus(str, Enum):
    APPLIED = "Applied"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    REJECTED = "Rejected"


# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Minimum 6 characters")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str


# --- Job Application Schemas ---
class JobBase(BaseModel):
    company: str = Field(..., min_length=1, max_length=120, examples=["Acme Corp"])
    role: str = Field(..., min_length=1, max_length=120, examples=["Backend Developer"])
    status: ApplicationStatus = ApplicationStatus.APPLIED
    job_url: Optional[str] = Field(None, examples=["https://acme.com/careers/123"])
    applied_date: date
    follow_up_date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=2000)


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    company: Optional[str] = Field(None, min_length=1, max_length=120)
    role: Optional[str] = Field(None, min_length=1, max_length=120)
    status: Optional[ApplicationStatus] = None
    job_url: Optional[str] = None
    applied_date: Optional[date] = None
    follow_up_date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=2000)


class JobResponse(JobBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
