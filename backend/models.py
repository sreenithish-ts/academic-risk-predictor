from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
import enum

class RoleEnum(str, enum.Enum):
    admin   = "admin"
    mentor  = "mentor"
    student = "student"

class RiskLevelEnum(str, enum.Enum):
    low    = "low"
    medium = "medium"
    high   = "high"

class User(Base):
    __tablename__ = "users"
    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(120), nullable=False)
    email      = Column(String(120), unique=True, index=True, nullable=False)
    password   = Column(String(255), nullable=False)
    role       = Column(Enum(RoleEnum), nullable=False)
    department = Column(String(60))
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    student_profile = relationship("Student", foreign_keys="[Student.user_id]", back_populates="user", uselist=False)

class Student(Base):
    __tablename__ = "students"
    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), unique=True)
    semester   = Column(Integer)
    section    = Column(String(5))
    roll_no    = Column(String(20))
    mentor_id  = Column(Integer, ForeignKey("users.id"), nullable=True)
    user       = relationship("User", foreign_keys="[Student.user_id]", back_populates="student_profile")
    mentor     = relationship("User", foreign_keys="[Student.mentor_id]")
    attendance_records  = relationship("AttendanceRecord",  back_populates="student")
    assessment_records  = relationship("AssessmentRecord",  back_populates="student")
    risk_scores         = relationship("RiskScore",          back_populates="student")
    interventions       = relationship("Intervention",       back_populates="student", foreign_keys="Intervention.student_id")
    goals               = relationship("Goal",               back_populates="student")

class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    id         = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject    = Column(String(60))
    week       = Column(Integer)
    attended   = Column(Integer)
    total      = Column(Integer)
    student    = relationship("Student", back_populates="attendance_records")

class AssessmentRecord(Base):
    __tablename__ = "assessment_records"
    id          = Column(Integer, primary_key=True, index=True)
    student_id  = Column(Integer, ForeignKey("students.id"))
    subject     = Column(String(60))
    ia1         = Column(Float)
    ia2         = Column(Float)
    ia3         = Column(Float, nullable=True)
    assignment  = Column(Float)
    student     = relationship("Student", back_populates="assessment_records")

class RiskScore(Base):
    __tablename__ = "risk_scores"
    id           = Column(Integer, primary_key=True, index=True)
    student_id   = Column(Integer, ForeignKey("students.id"))
    score        = Column(Float)
    risk_level   = Column(Enum(RiskLevelEnum))
    shap_json    = Column(Text)      # JSON: [{factor, value, direction}]
    shap_sentence= Column(Text)
    week         = Column(Integer)
    generated_at = Column(DateTime, default=datetime.utcnow)
    student      = relationship("Student", back_populates="risk_scores")

class Intervention(Base):
    __tablename__ = "interventions"
    id           = Column(Integer, primary_key=True, index=True)
    mentor_id    = Column(Integer, ForeignKey("users.id"))
    student_id   = Column(Integer, ForeignKey("students.id"))
    action_type  = Column(String(80))
    notes        = Column(Text)
    follow_up    = Column(DateTime, nullable=True)
    status       = Column(String(20), default="open")
    created_at   = Column(DateTime, default=datetime.utcnow)
    mentor       = relationship("User",    foreign_keys=[mentor_id])
    student      = relationship("Student", back_populates="interventions", foreign_keys=[student_id])

class Goal(Base):
    __tablename__ = "goals"
    id          = Column(Integer, primary_key=True, index=True)
    student_id  = Column(Integer, ForeignKey("students.id"))
    title       = Column(String(200))
    due_date    = Column(DateTime, nullable=True)
    progress    = Column(Integer, default=0)
    completed   = Column(Boolean, default=False)
    created_at  = Column(DateTime, default=datetime.utcnow)
    student     = relationship("Student", back_populates="goals")

class Alert(Base):
    __tablename__ = "alerts"
    id          = Column(Integer, primary_key=True, index=True)
    student_id  = Column(Integer, ForeignKey("students.id"))
    mentor_id   = Column(Integer, ForeignKey("users.id"))
    type        = Column(String(20))    # "sms" | "email"
    message     = Column(Text)
    sent_at     = Column(DateTime, default=datetime.utcnow)
    status      = Column(String(20), default="sent")
