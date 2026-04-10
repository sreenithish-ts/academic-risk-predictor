from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class RoleEnum(str, Enum):
    admin   = "admin"
    mentor  = "mentor"
    student = "student"

class RiskLevelEnum(str, Enum):
    low    = "low"
    medium = "medium"
    high   = "high"

# ── Auth ──
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    name: str
    user_id: int

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: RoleEnum
    department: Optional[str] = None

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: RoleEnum
    department: Optional[str]
    is_active: bool
    class Config: from_attributes = True

# ── Risk ──
class ShapFactor(BaseModel):
    factor: str
    value: float
    direction: str  # "positive" (increases risk) | "negative" (reduces risk)

class RiskScoreOut(BaseModel):
    id: int
    student_id: int
    score: float
    risk_level: RiskLevelEnum
    shap_factors: List[ShapFactor]
    shap_sentence: str
    week: int
    generated_at: datetime
    class Config: from_attributes = True

class PredictRequest(BaseModel):
    student_id: int
    attendance_pct: float
    ia1: float
    ia2: float
    ia3: Optional[float] = None
    assignment_rate: float
    submission_trend: Optional[float] = None

# ── Student ──
class StudentSummary(BaseModel):
    id: int
    name: str
    email: str
    department: Optional[str]
    semester: int
    section: str
    roll_no: str
    latest_risk_score: Optional[float]
    risk_level: Optional[RiskLevelEnum]
    attendance_pct: Optional[float]
    ia_avg: Optional[float]
    class Config: from_attributes = True

# ── Intervention ──
class InterventionCreate(BaseModel):
    student_id: int
    action_type: str
    notes: Optional[str] = ""
    follow_up: Optional[datetime] = None

class InterventionOut(BaseModel):
    id: int
    student_id: int
    mentor_id: int
    action_type: str
    notes: Optional[str]
    follow_up: Optional[datetime]
    status: str
    created_at: datetime
    mentor_name: Optional[str]
    student_name: Optional[str]
    class Config: from_attributes = True

# ── Goal ──
class GoalCreate(BaseModel):
    title: str
    due_date: Optional[datetime] = None

class GoalUpdate(BaseModel):
    progress: Optional[int] = None
    completed: Optional[bool] = None

class GoalOut(BaseModel):
    id: int
    title: str
    due_date: Optional[datetime]
    progress: int
    completed: bool
    created_at: datetime
    class Config: from_attributes = True

# ── Alert ──
class AlertCreate(BaseModel):
    student_id: int
    type: str   # "sms" | "email"
    message: str

class AlertOut(BaseModel):
    id: int
    student_id: int
    type: str
    message: str
    sent_at: datetime
    status: str
    class Config: from_attributes = True

# ── Dashboard ──
class AdminDashboard(BaseModel):
    total_students: int
    high_risk: int
    medium_risk: int
    low_risk: int
    total_interventions: int
    model_accuracy: dict
    risk_by_dept: dict

class MentorDashboard(BaseModel):
    assigned_count: int
    high_risk_count: int
    recent_interventions: List[InterventionOut]
    students: List[StudentSummary]
