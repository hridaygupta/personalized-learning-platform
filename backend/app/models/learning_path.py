from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


# Many-to-many relationship table for learning path skills
learning_path_skills = Table(
    'learning_path_skills',
    Base.metadata,
    Column('learning_path_id', UUID(as_uuid=True), ForeignKey('learning_paths.id'), primary_key=True),
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True),
    Column('order_index', Integer, default=0),
    Column('is_required', Boolean, default=True),
    Column('estimated_hours', Integer, default=0)
)


# Many-to-many relationship table for learning path resources
learning_path_resources = Table(
    'learning_path_resources',
    Base.metadata,
    Column('learning_path_id', UUID(as_uuid=True), ForeignKey('learning_paths.id'), primary_key=True),
    Column('resource_id', UUID(as_uuid=True), ForeignKey('learning_resources.id'), primary_key=True),
    Column('order_index', Integer, default=0),
    Column('is_required', Boolean, default=True),
    Column('estimated_hours', Integer, default=0)
)


class LearningPath(Base):
    __tablename__ = "learning_paths"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    long_description = Column(Text, nullable=True)
    
    # Path Configuration
    path_type = Column(String(50), nullable=False)  # personalized, template, career_track
    difficulty_level = Column(String(20), default="intermediate")
    estimated_duration = Column(Integer, default=0)  # total hours
    target_audience = Column(String(100), nullable=True)
    
    # Learning Objectives
    learning_objectives = Column(JSON, nullable=True)  # list of objectives
    target_skills = Column(JSON, nullable=True)  # list of target skill IDs
    career_outcomes = Column(JSON, nullable=True)  # list of career outcomes
    
    # Path Structure
    total_modules = Column(Integer, default=0)
    total_resources = Column(Integer, default=0)
    total_projects = Column(Integer, default=0)
    total_assessments = Column(Integer, default=0)
    
    # Progress Tracking
    current_module = Column(Integer, default=0)
    completed_modules = Column(Integer, default=0)
    completed_resources = Column(Integer, default=0)
    completed_projects = Column(Integer, default=0)
    completed_assessments = Column(Integer, default=0)
    overall_progress = Column(Float, default=0.0)  # 0.0 to 1.0
    
    # AI Optimization
    ai_generated = Column(Boolean, default=False)
    optimization_score = Column(Float, default=0.0)  # AI optimization quality score
    personalization_factors = Column(JSON, nullable=True)  # factors used for personalization
    adaptation_history = Column(JSON, nullable=True)  # history of path adaptations
    
    # Scheduling
    start_date = Column(DateTime, nullable=True)
    target_completion_date = Column(DateTime, nullable=True)
    actual_completion_date = Column(DateTime, nullable=True)
    study_schedule = Column(JSON, nullable=True)  # weekly study schedule
    
    # Performance Metrics
    average_score = Column(Float, default=0.0)
    time_spent = Column(Integer, default=0)  # total minutes spent
    efficiency_score = Column(Float, default=0.0)  # learning efficiency
    retention_rate = Column(Float, default=0.0)  # knowledge retention
    
    # Status and Settings
    status = Column(String(20), default="active")  # active, paused, completed, abandoned
    is_public = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    tags = Column(JSON, nullable=True)  # list of tags
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="learning_paths")
    skills = relationship("Skill", secondary=learning_path_skills, back_populates="learning_path_skills")
    resources = relationship("LearningResource", secondary=learning_path_resources, back_populates="learning_paths")
    modules = relationship("LearningModule", back_populates="learning_path")
    progress_records = relationship("ProgressRecord", back_populates="learning_path")


class LearningModule(Base):
    __tablename__ = "learning_modules"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Module Configuration
    module_type = Column(String(50), nullable=False)  # theory, practice, project, assessment
    difficulty_level = Column(String(20), default="intermediate")
    estimated_hours = Column(Integer, default=0)
    order_index = Column(Integer, default=0)
    
    # Content
    learning_objectives = Column(JSON, nullable=True)
    prerequisites = Column(JSON, nullable=True)  # list of prerequisite module IDs
    resources = Column(JSON, nullable=True)  # list of resource IDs
    projects = Column(JSON, nullable=True)  # list of project IDs
    assessments = Column(JSON, nullable=True)  # list of assessment IDs
    
    # Progress Tracking
    is_completed = Column(Boolean, default=False)
    completion_date = Column(DateTime, nullable=True)
    score = Column(Float, nullable=True)
    time_spent = Column(Integer, default=0)  # minutes
    
    # AI Optimization
    ai_generated = Column(Boolean, default=False)
    personalization_factors = Column(JSON, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    learning_path = relationship("LearningPath", back_populates="modules")


class LearningPathSkill(Base):
    __tablename__ = "learning_path_skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=False)
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=False)
    order_index = Column(Integer, default=0)
    is_required = Column(Boolean, default=True)
    estimated_hours = Column(Integer, default=0)
    target_proficiency = Column(Float, default=0.8)  # target proficiency level
    
    # Progress Tracking
    current_proficiency = Column(Float, default=0.0)
    is_achieved = Column(Boolean, default=False)
    achievement_date = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    learning_path = relationship("LearningPath")
    skill = relationship("Skill", back_populates="learning_path_skills")


# Pydantic Models for API
class LearningPathBase(BaseModel):
    title: str
    description: Optional[str] = None
    long_description: Optional[str] = None
    path_type: str
    difficulty_level: str = "intermediate"
    estimated_duration: int = 0
    target_audience: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    target_skills: Optional[List[uuid.UUID]] = None
    career_outcomes: Optional[List[str]] = None
    study_schedule: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class LearningPathCreate(LearningPathBase):
    user_id: uuid.UUID


class LearningPathUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    long_description: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_duration: Optional[int] = None
    target_audience: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    target_skills: Optional[List[uuid.UUID]] = None
    career_outcomes: Optional[List[str]] = None
    study_schedule: Optional[Dict[str, Any]] = None
    status: Optional[str] = None
    is_public: Optional[bool] = None
    tags: Optional[List[str]] = None


class LearningPathResponse(LearningPathBase):
    id: uuid.UUID
    user_id: uuid.UUID
    total_modules: int
    total_resources: int
    total_projects: int
    total_assessments: int
    current_module: int
    completed_modules: int
    completed_resources: int
    completed_projects: int
    completed_assessments: int
    overall_progress: float
    ai_generated: bool
    optimization_score: float
    personalization_factors: Optional[Dict[str, Any]] = None
    start_date: Optional[datetime] = None
    target_completion_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None
    average_score: float
    time_spent: int
    efficiency_score: float
    retention_rate: float
    status: str
    is_public: bool
    is_featured: bool
    created_at: datetime
    updated_at: datetime
    skills: List['SkillResponse'] = []
    modules: List['LearningModuleResponse'] = []
    
    class Config:
        from_attributes = True


class LearningModuleBase(BaseModel):
    title: str
    description: Optional[str] = None
    module_type: str
    difficulty_level: str = "intermediate"
    estimated_hours: int = 0
    order_index: int = 0
    learning_objectives: Optional[List[str]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    resources: Optional[List[uuid.UUID]] = None
    projects: Optional[List[uuid.UUID]] = None
    assessments: Optional[List[uuid.UUID]] = None


class LearningModuleCreate(LearningModuleBase):
    learning_path_id: uuid.UUID


class LearningModuleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    module_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours: Optional[int] = None
    order_index: Optional[int] = None
    learning_objectives: Optional[List[str]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    resources: Optional[List[uuid.UUID]] = None
    projects: Optional[List[uuid.UUID]] = None
    assessments: Optional[List[uuid.UUID]] = None


class LearningModuleResponse(LearningModuleBase):
    id: uuid.UUID
    learning_path_id: uuid.UUID
    is_completed: bool
    completion_date: Optional[datetime] = None
    score: Optional[float] = None
    time_spent: int
    ai_generated: bool
    personalization_factors: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LearningPathSkillBase(BaseModel):
    skill_id: uuid.UUID
    order_index: int = 0
    is_required: bool = True
    estimated_hours: int = 0
    target_proficiency: float = 0.8


class LearningPathSkillCreate(LearningPathSkillBase):
    learning_path_id: uuid.UUID


class LearningPathSkillUpdate(BaseModel):
    order_index: Optional[int] = None
    is_required: Optional[bool] = None
    estimated_hours: Optional[int] = None
    target_proficiency: Optional[float] = None


class LearningPathSkillResponse(LearningPathSkillBase):
    id: uuid.UUID
    learning_path_id: uuid.UUID
    current_proficiency: float
    is_achieved: bool
    achievement_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    skill: 'SkillResponse'
    
    class Config:
        from_attributes = True


# Path Generation and Optimization Models
class PathGenerationRequest(BaseModel):
    user_id: uuid.UUID
    target_skills: List[uuid.UUID]
    target_role: Optional[str] = None
    target_industry: Optional[str] = None
    time_availability: Optional[int] = None  # hours per week
    preferred_difficulty: Optional[str] = None
    preferred_pace: Optional[str] = None
    learning_style: Optional[Dict[str, Any]] = None
    career_goals: Optional[List[str]] = None
    constraints: Optional[Dict[str, Any]] = None


class PathOptimizationRequest(BaseModel):
    learning_path_id: uuid.UUID
    optimization_type: str  # efficiency, difficulty, time, personalization
    user_feedback: Optional[Dict[str, Any]] = None
    performance_data: Optional[Dict[str, Any]] = None
    new_constraints: Optional[Dict[str, Any]] = None


class PathRecommendationRequest(BaseModel):
    user_id: uuid.UUID
    current_skills: Optional[List[uuid.UUID]] = None
    target_role: Optional[str] = None
    target_industry: Optional[str] = None
    time_availability: Optional[int] = None
    difficulty_preference: Optional[str] = None
    learning_style: Optional[Dict[str, Any]] = None
    limit: int = 5 