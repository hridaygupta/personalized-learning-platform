from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


# Many-to-many relationship table for project skills
project_skills = Table(
    'project_skills',
    Base.metadata,
    Column('project_id', UUID(as_uuid=True), ForeignKey('projects.id'), primary_key=True),
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True),
    Column('relevance_score', Float, default=0.0)
)


# Many-to-many relationship table for project resources
project_resources = Table(
    'project_resources',
    Base.metadata,
    Column('project_id', UUID(as_uuid=True), ForeignKey('projects.id'), primary_key=True),
    Column('resource_id', UUID(as_uuid=True), ForeignKey('learning_resources.id'), primary_key=True),
    Column('order_index', Integer, default=0)
)


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    long_description = Column(Text, nullable=True)
    
    # Project Classification
    project_type = Column(String(50), nullable=False)  # tutorial, portfolio, real_world, hackathon, research
    difficulty_level = Column(String(20), default="intermediate")
    estimated_hours = Column(Integer, default=0)
    complexity_score = Column(Float, default=0.5)  # 0.0 to 1.0
    
    # Project Details
    project_category = Column(String(100), nullable=True)  # web_development, mobile_app, data_science, etc.
    technology_stack = Column(JSON, nullable=True)  # list of technologies used
    project_url = Column(String(500), nullable=True)
    repository_url = Column(String(500), nullable=True)
    
    # Learning Objectives
    learning_objectives = Column(JSON, nullable=True)  # list of learning objectives
    target_skills = Column(JSON, nullable=True)  # list of target skill IDs
    prerequisites = Column(JSON, nullable=True)  # list of prerequisite skill IDs
    
    # Project Structure
    total_steps = Column(Integer, default=0)
    completed_steps = Column(Integer, default=0)
    milestones = Column(JSON, nullable=True)  # list of project milestones
    deliverables = Column(JSON, nullable=True)  # list of project deliverables
    
    # Progress Tracking
    status = Column(String(20), default="not_started")  # not_started, in_progress, completed, abandoned
    start_date = Column(DateTime, nullable=True)
    completion_date = Column(DateTime, nullable=True)
    time_spent = Column(Integer, default=0)  # minutes
    progress_percentage = Column(Float, default=0.0)  # 0.0 to 1.0
    
    # Assessment and Feedback
    self_assessment_score = Column(Float, nullable=True)  # user's self-assessment
    peer_review_score = Column(Float, nullable=True)  # peer review score
    instructor_score = Column(Float, nullable=True)  # instructor assessment
    final_score = Column(Float, nullable=True)  # final project score
    
    # Collaboration
    is_collaborative = Column(Boolean, default=False)
    team_size = Column(Integer, default=1)
    collaborators = Column(JSON, nullable=True)  # list of collaborator user IDs
    roles = Column(JSON, nullable=True)  # mapping of user IDs to roles
    
    # Portfolio and Showcase
    is_portfolio_worthy = Column(Boolean, default=False)
    showcase_description = Column(Text, nullable=True)
    demo_video_url = Column(String(500), nullable=True)
    screenshots = Column(JSON, nullable=True)  # list of screenshot URLs
    
    # AI Generation
    ai_generated = Column(Boolean, default=False)
    generation_prompt = Column(Text, nullable=True)
    personalization_factors = Column(JSON, nullable=True)
    
    # Metadata
    tags = Column(JSON, nullable=True)  # list of tags
    is_public = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="projects")
    skills = relationship("Skill", secondary=project_skills, back_populates="project_skills")
    resources = relationship("LearningResource", secondary=project_resources, back_populates="projects")
    steps = relationship("ProjectStep", back_populates="project")
    submissions = relationship("ProjectSubmission", back_populates="project")
    reviews = relationship("ProjectReview", back_populates="project")


class ProjectStep(Base):
    __tablename__ = "project_steps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Step Configuration
    step_type = Column(String(50), nullable=False)  # planning, implementation, testing, deployment, documentation
    order_index = Column(Integer, default=0)
    estimated_hours = Column(Integer, default=0)
    is_required = Column(Boolean, default=True)
    
    # Step Content
    instructions = Column(Text, nullable=True)
    resources = Column(JSON, nullable=True)  # list of resource IDs
    code_snippets = Column(JSON, nullable=True)  # list of code snippets
    checkpoints = Column(JSON, nullable=True)  # list of checkpoints
    
    # Progress Tracking
    is_completed = Column(Boolean, default=False)
    completion_date = Column(DateTime, nullable=True)
    time_spent = Column(Integer, default=0)  # minutes
    notes = Column(Text, nullable=True)  # user notes for this step
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="steps")


class ProjectSubmission(Base):
    __tablename__ = "project_submissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Submission Content
    submission_type = Column(String(50), nullable=False)  # initial, milestone, final
    submission_url = Column(String(500), nullable=True)
    files = Column(JSON, nullable=True)  # list of file URLs
    description = Column(Text, nullable=True)
    
    # Assessment
    score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    rubric_scores = Column(JSON, nullable=True)  # scores for different rubric criteria
    
    # Status
    status = Column(String(20), default="submitted")  # submitted, reviewed, approved, needs_revision
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="submissions")
    user = relationship("User")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


class ProjectReview(Base):
    __tablename__ = "project_reviews"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Review Content
    review_type = Column(String(50), nullable=False)  # peer, instructor, expert
    overall_score = Column(Float, nullable=False)  # 1.0 to 5.0
    review_text = Column(Text, nullable=True)
    
    # Detailed Assessment
    technical_score = Column(Float, nullable=True)
    creativity_score = Column(Float, nullable=True)
    documentation_score = Column(Float, nullable=True)
    presentation_score = Column(Float, nullable=True)
    
    # Feedback Categories
    strengths = Column(JSON, nullable=True)  # list of strengths
    areas_for_improvement = Column(JSON, nullable=True)  # list of improvement areas
    suggestions = Column(JSON, nullable=True)  # list of suggestions
    
    # Metadata
    is_anonymous = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="reviews")
    reviewer = relationship("User")


class ProjectSkill(Base):
    __tablename__ = "project_skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=False)
    relevance_score = Column(Float, default=0.0)  # 0.0 to 1.0
    proficiency_level = Column(Float, default=0.0)  # required proficiency level
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project")
    skill = relationship("Skill", back_populates="project_skills")


# Pydantic Models for API
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None
    long_description: Optional[str] = None
    project_type: str
    difficulty_level: str = "intermediate"
    estimated_hours: int = 0
    complexity_score: float = 0.5
    project_category: Optional[str] = None
    technology_stack: Optional[List[str]] = None
    project_url: Optional[str] = None
    repository_url: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    target_skills: Optional[List[uuid.UUID]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    milestones: Optional[List[Dict[str, Any]]] = None
    deliverables: Optional[List[str]] = None
    is_collaborative: bool = False
    team_size: int = 1
    collaborators: Optional[List[uuid.UUID]] = None
    roles: Optional[Dict[str, str]] = None
    is_portfolio_worthy: bool = False
    showcase_description: Optional[str] = None
    demo_video_url: Optional[str] = None
    screenshots: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class ProjectCreate(ProjectBase):
    user_id: uuid.UUID


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    long_description: Optional[str] = None
    project_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours: Optional[int] = None
    complexity_score: Optional[float] = None
    project_category: Optional[str] = None
    technology_stack: Optional[List[str]] = None
    project_url: Optional[str] = None
    repository_url: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    target_skills: Optional[List[uuid.UUID]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    milestones: Optional[List[Dict[str, Any]]] = None
    deliverables: Optional[List[str]] = None
    status: Optional[str] = None
    is_collaborative: Optional[bool] = None
    team_size: Optional[int] = None
    collaborators: Optional[List[uuid.UUID]] = None
    roles: Optional[Dict[str, str]] = None
    is_portfolio_worthy: Optional[bool] = None
    showcase_description: Optional[str] = None
    demo_video_url: Optional[str] = None
    screenshots: Optional[List[str]] = None
    is_public: Optional[bool] = None
    tags: Optional[List[str]] = None


class ProjectResponse(ProjectBase):
    id: uuid.UUID
    user_id: uuid.UUID
    total_steps: int
    completed_steps: int
    status: str
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    time_spent: int
    progress_percentage: float
    self_assessment_score: Optional[float] = None
    peer_review_score: Optional[float] = None
    instructor_score: Optional[float] = None
    final_score: Optional[float] = None
    ai_generated: bool
    generation_prompt: Optional[str] = None
    personalization_factors: Optional[Dict[str, Any]] = None
    is_public: bool
    is_featured: bool
    created_at: datetime
    updated_at: datetime
    skills: List['SkillResponse'] = []
    steps: List['ProjectStepResponse'] = []
    
    class Config:
        from_attributes = True


class ProjectStepBase(BaseModel):
    title: str
    description: Optional[str] = None
    step_type: str
    order_index: int = 0
    estimated_hours: int = 0
    is_required: bool = True
    instructions: Optional[str] = None
    resources: Optional[List[uuid.UUID]] = None
    code_snippets: Optional[List[Dict[str, Any]]] = None
    checkpoints: Optional[List[Dict[str, Any]]] = None


class ProjectStepCreate(ProjectStepBase):
    project_id: uuid.UUID


class ProjectStepUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    step_type: Optional[str] = None
    order_index: Optional[int] = None
    estimated_hours: Optional[int] = None
    is_required: Optional[bool] = None
    instructions: Optional[str] = None
    resources: Optional[List[uuid.UUID]] = None
    code_snippets: Optional[List[Dict[str, Any]]] = None
    checkpoints: Optional[List[Dict[str, Any]]] = None
    is_completed: Optional[bool] = None
    notes: Optional[str] = None


class ProjectStepResponse(ProjectStepBase):
    id: uuid.UUID
    project_id: uuid.UUID
    is_completed: bool
    completion_date: Optional[datetime] = None
    time_spent: int
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectSubmissionBase(BaseModel):
    submission_type: str
    submission_url: Optional[str] = None
    files: Optional[List[str]] = None
    description: Optional[str] = None


class ProjectSubmissionCreate(ProjectSubmissionBase):
    project_id: uuid.UUID


class ProjectSubmissionUpdate(BaseModel):
    submission_url: Optional[str] = None
    files: Optional[List[str]] = None
    description: Optional[str] = None
    score: Optional[float] = None
    feedback: Optional[str] = None
    rubric_scores: Optional[Dict[str, float]] = None
    status: Optional[str] = None


class ProjectSubmissionResponse(ProjectSubmissionBase):
    id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    score: Optional[float] = None
    feedback: Optional[str] = None
    rubric_scores: Optional[Dict[str, float]] = None
    status: str
    reviewed_by: Optional[uuid.UUID] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectReviewBase(BaseModel):
    review_type: str
    overall_score: float
    review_text: Optional[str] = None
    technical_score: Optional[float] = None
    creativity_score: Optional[float] = None
    documentation_score: Optional[float] = None
    presentation_score: Optional[float] = None
    strengths: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None
    is_anonymous: bool = False


class ProjectReviewCreate(ProjectReviewBase):
    project_id: uuid.UUID


class ProjectReviewUpdate(BaseModel):
    overall_score: Optional[float] = None
    review_text: Optional[str] = None
    technical_score: Optional[float] = None
    creativity_score: Optional[float] = None
    documentation_score: Optional[float] = None
    presentation_score: Optional[float] = None
    strengths: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None


class ProjectReviewResponse(ProjectReviewBase):
    id: uuid.UUID
    project_id: uuid.UUID
    reviewer_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectSkillBase(BaseModel):
    skill_id: uuid.UUID
    relevance_score: float = 0.0
    proficiency_level: float = 0.0


class ProjectSkillCreate(ProjectSkillBase):
    project_id: uuid.UUID


class ProjectSkillUpdate(BaseModel):
    relevance_score: Optional[float] = None
    proficiency_level: Optional[float] = None


class ProjectSkillResponse(ProjectSkillBase):
    id: uuid.UUID
    project_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    skill: 'SkillResponse'
    
    class Config:
        from_attributes = True


# Project Generation and Recommendation Models
class ProjectGenerationRequest(BaseModel):
    user_id: uuid.UUID
    target_skills: List[uuid.UUID]
    project_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours_min: Optional[int] = None
    estimated_hours_max: Optional[int] = None
    technology_stack: Optional[List[str]] = None
    project_category: Optional[str] = None
    is_portfolio_worthy: Optional[bool] = None
    learning_objectives: Optional[List[str]] = None
    constraints: Optional[Dict[str, Any]] = None


class ProjectRecommendationRequest(BaseModel):
    user_id: uuid.UUID
    current_skills: Optional[List[uuid.UUID]] = None
    target_skills: Optional[List[uuid.UUID]] = None
    project_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    technology_stack: Optional[List[str]] = None
    project_category: Optional[str] = None
    time_availability: Optional[int] = None
    is_portfolio_worthy: Optional[bool] = None
    limit: int = 10 