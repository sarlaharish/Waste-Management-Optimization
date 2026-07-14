from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

# Authentication schemas
class LoginRequest(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    name: str = Field(..., min_length=2)
    role: str = Field(..., pattern=r"^(citizen|driver|admin)$")
    mobile: str = Field(..., min_length=5)
    region: str = Field(..., min_length=2)

class UserResponse(BaseModel):
    id: int
    username: str
    name: str
    role: str
    mobile: str
    region: str
    points: int

    model_config = ConfigDict(from_attributes=True)

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Report schemas
class ReportCreate(BaseModel):
    title: str = Field(..., min_length=3)
    category: str = Field(..., min_length=2)
    quantity: int = Field(..., ge=1, le=1000)
    location: str = Field(..., min_length=3)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    citizen_name: str

class ReportResponse(BaseModel):
    id: int
    title: str
    category: str
    quantity: int
    location: str
    latitude: Optional[float]
    longitude: Optional[float]
    citizen_name: str
    citizen_id: Optional[int]
    driver_id: Optional[int]
    driver_name: Optional[str]
    status: str
    priority_score: int
    ai_window: Optional[str]
    created_at: datetime
    updated_at: datetime
    driver_notes: Optional[str]
    proof_photo_url: Optional[str]

    model_config = ConfigDict(from_attributes=True)

class ReportUpdateStatus(BaseModel):
    status: str = Field(..., pattern=r"^(submitted|assigned|in-transit|collected)$")
    driver_notes: Optional[str] = None
    proof_photo_url: Optional[str] = None

class ReportAssignDriver(BaseModel):
    driver_id: int

# Smart Bin schemas
class SmartBinResponse(BaseModel):
    id: int
    name: str
    location: str
    latitude: float
    longitude: float
    category: str
    fill_level: int
    battery_level: int
    status: str
    last_ping: datetime

    model_config = ConfigDict(from_attributes=True)

class SmartBinReport(BaseModel):
    citizen_name: str

# Analytics schemas
class AnalyticsSummaryResponse(BaseModel):
    reports: int
    collections: int
    carbon_saved: float
    fuel_saved: float
