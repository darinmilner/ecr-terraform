# app/models.py
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId

# ============ Helper for ObjectId serialization ============
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

# ============ Auth Models ============
class TokenData(BaseModel):
    email: str
    user_id: Optional[str] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1, max_length=100)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserInDB(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    email: EmailStr
    hashed_password: str
    full_name: str
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class UserResponse(BaseModel):
    email: EmailStr
    full_name: str
    is_active: bool
    is_admin: bool
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # minutes

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# ============ Resume Matching Models ============
class JobDescription(BaseModel):
    title: str
    description: str
    required_skills: Optional[List[str]] = []
    preferred_skills: Optional[List[str]] = []
    experience_years: Optional[int] = None

class Resume(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    filename: str
    content_text: str
    extracted_skills: Optional[List[str]] = []
    extracted_experience: Optional[int] = None
    uploaded_by: str  # user email
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class MatchResult(BaseModel):
    resume_id: str
    filename: str
    match_score: float  # 0-100
    matched_skills: List[str]
    missing_skills: List[str]
    summary: str

class MatchRequest(BaseModel):
    job_description: str
    resume_ids: Optional[List[str]] = None  # None = all resumes

class MatchResponse(BaseModel):
    job_description_summary: str
    results: List[MatchResult]
    top_candidate: Optional[MatchResult] = None
