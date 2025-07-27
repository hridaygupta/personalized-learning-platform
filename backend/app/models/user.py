from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any


class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    role = Column(String(50), default="student")  # student, instructor, admin
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Profile Information
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(500), nullable=True)
    location = Column(String(200), nullable=True)
    timezone = Column(String(50), nullable=True)
    website = Column(String(500), nullable=True)
    github_username = Column(String(100), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    
    # Learning Preferences
    learning_style = Column(JSON, nullable=True)  # visual, auditory, kinesthetic, reading
    preferred_difficulty = Column(String(20), default="intermediate")  # beginner, intermediate, advanced
    preferred_pace = Column(String(20), default="moderate")  # slow, moderate, fast
    time_availability = Column(Integer, default=10)  # hours per week
    preferred_languages = Column(JSON, nullable=True)  # list of programming languages
    career_goals = Column(JSON, nullable=True)  # list of career objectives
    
    # Experience Level
    years_of_experience = Column(Float, default=0.0)
    current_role = Column(String(100), nullable=True)
    company = Column(String(200), nullable=True)
    
    # Settings
    notification_preferences = Column(JSON, default=dict)
    privacy_settings = Column(JSON, default=dict)
    theme_preference = Column(String(20), default="light")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    # learning_paths = relationship("LearningPath", back_populates="user")
    # assessments = relationship("Assessment", back_populates="user")
    # progress_records = relationship("ProgressRecord", back_populates="user")
    user_skills = relationship("UserSkill", back_populates="user")
    # projects = relationship("Project", back_populates="user")
    # bookmarks = relationship("Bookmark", back_populates="user")
    # notes = relationship("Note", back_populates="user")


class UserSkill(Base):
    __tablename__ = "user_skills"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    skill_name = Column(String(200), nullable=False)  # Store skill name instead of foreign key
    skill_category = Column(String(100), nullable=True)
    proficiency_level = Column(Float, default=0.0)  # 0.0 to 1.0
    confidence_level = Column(Float, default=0.0)  # 0.0 to 1.0
    experience_years = Column(Float, default=0.0)
    last_assessed = Column(DateTime, nullable=True)
    assessment_score = Column(Float, nullable=True)
    
    # Learning Progress
    time_spent_learning = Column(Integer, default=0)  # minutes
    resources_completed = Column(Integer, default=0)
    projects_completed = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="user_skills")
    # skill = relationship("Skill", back_populates="user_skills")  # Commented out for now


# Pydantic Models for API
class UserBase(BaseModel):
    email: EmailStr
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    timezone: Optional[str] = None
    website: Optional[str] = None
    github_username: Optional[str] = None
    linkedin_url: Optional[str] = None


class UserCreate(UserBase):
    password: str
    learning_style: Optional[Dict[str, Any]] = None
    preferred_difficulty: str = "intermediate"
    preferred_pace: str = "moderate"
    time_availability: int = 10
    preferred_languages: Optional[List[str]] = None
    career_goals: Optional[List[str]] = None
    years_of_experience: float = 0.0
    current_role: Optional[str] = None
    company: Optional[str] = None


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    location: Optional[str] = None
    timezone: Optional[str] = None
    website: Optional[str] = None
    github_username: Optional[str] = None
    linkedin_url: Optional[str] = None
    learning_style: Optional[Dict[str, Any]] = None
    preferred_difficulty: Optional[str] = None
    preferred_pace: Optional[str] = None
    time_availability: Optional[int] = None
    preferred_languages: Optional[List[str]] = None
    career_goals: Optional[List[str]] = None
    years_of_experience: Optional[float] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    notification_preferences: Optional[Dict[str, Any]] = None
    privacy_settings: Optional[Dict[str, Any]] = None
    theme_preference: Optional[str] = None


class UserResponse(UserBase):
    id: str
    role: str
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None
    learning_style: Optional[Dict[str, Any]] = None
    preferred_difficulty: str
    preferred_pace: str
    time_availability: int
    preferred_languages: Optional[List[str]] = None
    career_goals: Optional[List[str]] = None
    years_of_experience: float
    current_role: Optional[str] = None
    company: Optional[str] = None
    notification_preferences: Dict[str, Any]
    privacy_settings: Dict[str, Any]
    theme_preference: str
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserSkillBase(BaseModel):
    skill_name: str
    skill_category: Optional[str] = None
    proficiency_level: float = 0.0
    confidence_level: float = 0.0
    experience_years: float = 0.0


class UserSkillCreate(UserSkillBase):
    pass


class UserSkillUpdate(BaseModel):
    proficiency_level: Optional[float] = None
    confidence_level: Optional[float] = None
    experience_years: Optional[float] = None
    assessment_score: Optional[float] = None


class UserSkillResponse(UserSkillBase):
    id: str
    user_id: str
    last_assessed: Optional[datetime] = None
    assessment_score: Optional[float] = None
    time_spent_learning: int
    resources_completed: int
    projects_completed: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Authentication Models
class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None 