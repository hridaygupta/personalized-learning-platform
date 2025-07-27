from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


# Many-to-many relationship table for skill prerequisites
skill_prerequisites = Table(
    'skill_prerequisites',
    Base.metadata,
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True),
    Column('prerequisite_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True)
)


# Many-to-many relationship table for skill categories
skill_categories = Table(
    'skill_categories',
    Base.metadata,
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True),
    Column('category_id', UUID(as_uuid=True), ForeignKey('skill_categories.id'), primary_key=True)
)


class SkillCategory(Base):
    __tablename__ = "skill_categories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    parent_category_id = Column(UUID(as_uuid=True), ForeignKey("skill_categories.id"), nullable=True)
    level = Column(Integer, default=0)  # Hierarchy level
    order_index = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    parent_category = relationship("SkillCategory", remote_side=[id])
    sub_categories = relationship("SkillCategory")
    skills = relationship("Skill", secondary=skill_categories, back_populates="categories")


class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, unique=True)
    display_name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    long_description = Column(Text, nullable=True)
    
    # Skill Classification
    skill_type = Column(String(50), nullable=False)  # technical, soft, domain, tool
    difficulty_level = Column(String(20), default="intermediate")  # beginner, intermediate, advanced, expert
    estimated_hours = Column(Integer, default=20)  # estimated time to learn
    complexity_score = Column(Float, default=0.5)  # 0.0 to 1.0
    
    # Market Information
    demand_level = Column(String(20), default="medium")  # low, medium, high, very_high
    salary_impact = Column(Float, default=0.0)  # salary increase potential
    job_market_trend = Column(String(20), default="stable")  # growing, stable, declining
    
    # Learning Information
    learning_resources_count = Column(Integer, default=0)
    average_rating = Column(Float, default=0.0)
    completion_rate = Column(Float, default=0.0)
    
    # Skill Relationships
    related_skills = Column(JSON, nullable=True)  # list of related skill IDs
    alternative_names = Column(JSON, nullable=True)  # list of alternative skill names
    synonyms = Column(JSON, nullable=True)  # list of synonyms
    
    # Industry Information
    industries = Column(JSON, nullable=True)  # list of relevant industries
    job_roles = Column(JSON, nullable=True)  # list of job roles that use this skill
    certifications = Column(JSON, nullable=True)  # list of relevant certifications
    
    # Metadata
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    prerequisites = relationship(
        "Skill",
        secondary=skill_prerequisites,
        primaryjoin=id == skill_prerequisites.c.skill_id,
        secondaryjoin=id == skill_prerequisites.c.prerequisite_id,
        backref="dependent_skills"
    )
    categories = relationship("SkillCategory", secondary=skill_categories, back_populates="skills")
    user_skills = relationship("UserSkill", back_populates="skill")
    learning_path_skills = relationship("LearningPathSkill", back_populates="skill")
    assessment_skills = relationship("AssessmentSkill", back_populates="skill")
    resource_skills = relationship("ResourceSkill", back_populates="skill")
    project_skills = relationship("ProjectSkill", back_populates="skill")


class SkillAssessment(Base):
    __tablename__ = "skill_assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=False)
    assessment_type = Column(String(50), nullable=False)  # quiz, coding_challenge, project, peer_review
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Assessment Configuration
    difficulty_level = Column(String(20), default="intermediate")
    time_limit = Column(Integer, nullable=True)  # minutes
    passing_score = Column(Float, default=0.7)  # 0.0 to 1.0
    max_attempts = Column(Integer, default=3)
    
    # Content
    questions = Column(JSON, nullable=True)  # assessment questions
    criteria = Column(JSON, nullable=True)  # evaluation criteria
    
    # Statistics
    total_attempts = Column(Integer, default=0)
    average_score = Column(Float, default=0.0)
    completion_rate = Column(Float, default=0.0)
    
    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    skill = relationship("Skill")


# Pydantic Models for API
class SkillCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_category_id: Optional[uuid.UUID] = None
    level: int = 0
    order_index: int = 0


class SkillCategoryCreate(SkillCategoryBase):
    pass


class SkillCategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_category_id: Optional[uuid.UUID] = None
    level: Optional[int] = None
    order_index: Optional[int] = None
    is_active: Optional[bool] = None


class SkillCategoryResponse(SkillCategoryBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    parent_category: Optional['SkillCategoryResponse'] = None
    sub_categories: List['SkillCategoryResponse'] = []
    
    class Config:
        from_attributes = True


class SkillBase(BaseModel):
    name: str
    display_name: str
    description: Optional[str] = None
    long_description: Optional[str] = None
    skill_type: str
    difficulty_level: str = "intermediate"
    estimated_hours: int = 20
    complexity_score: float = 0.5
    demand_level: str = "medium"
    salary_impact: float = 0.0
    job_market_trend: str = "stable"
    related_skills: Optional[List[uuid.UUID]] = None
    alternative_names: Optional[List[str]] = None
    synonyms: Optional[List[str]] = None
    industries: Optional[List[str]] = None
    job_roles: Optional[List[str]] = None
    certifications: Optional[List[str]] = None


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    long_description: Optional[str] = None
    skill_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours: Optional[int] = None
    complexity_score: Optional[float] = None
    demand_level: Optional[str] = None
    salary_impact: Optional[float] = None
    job_market_trend: Optional[str] = None
    related_skills: Optional[List[uuid.UUID]] = None
    alternative_names: Optional[List[str]] = None
    synonyms: Optional[List[str]] = None
    industries: Optional[List[str]] = None
    job_roles: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None


class SkillResponse(SkillBase):
    id: uuid.UUID
    learning_resources_count: int
    average_rating: float
    completion_rate: float
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    prerequisites: List['SkillResponse'] = []
    categories: List[SkillCategoryResponse] = []
    
    class Config:
        from_attributes = True


class SkillAssessmentBase(BaseModel):
    skill_id: uuid.UUID
    assessment_type: str
    title: str
    description: Optional[str] = None
    difficulty_level: str = "intermediate"
    time_limit: Optional[int] = None
    passing_score: float = 0.7
    max_attempts: int = 3
    questions: Optional[Dict[str, Any]] = None
    criteria: Optional[Dict[str, Any]] = None


class SkillAssessmentCreate(SkillAssessmentBase):
    pass


class SkillAssessmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty_level: Optional[str] = None
    time_limit: Optional[int] = None
    passing_score: Optional[float] = None
    max_attempts: Optional[int] = None
    questions: Optional[Dict[str, Any]] = None
    criteria: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class SkillAssessmentResponse(SkillAssessmentBase):
    id: uuid.UUID
    total_attempts: int
    average_score: float
    completion_rate: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
    skill: SkillResponse
    
    class Config:
        from_attributes = True


# Skill Search and Filter Models
class SkillSearchParams(BaseModel):
    query: Optional[str] = None
    skill_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    demand_level: Optional[str] = None
    category_id: Optional[uuid.UUID] = None
    estimated_hours_min: Optional[int] = None
    estimated_hours_max: Optional[int] = None
    complexity_score_min: Optional[float] = None
    complexity_score_max: Optional[float] = None
    is_active: Optional[bool] = None
    limit: int = 50
    offset: int = 0


class SkillRecommendationParams(BaseModel):
    user_id: uuid.UUID
    current_skills: Optional[List[uuid.UUID]] = None
    target_role: Optional[str] = None
    target_industry: Optional[str] = None
    time_availability: Optional[int] = None
    difficulty_preference: Optional[str] = None
    limit: int = 10 