from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class ProgressRecord(Base):
    __tablename__ = "progress_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Progress Context
    entity_type = Column(String(50), nullable=False)  # learning_path, module, resource, project, skill, assessment
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=True)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True)
    
    # Progress Metrics
    progress_percentage = Column(Float, default=0.0)  # 0.0 to 1.0
    time_spent = Column(Integer, default=0)  # minutes
    completion_status = Column(String(20), default="not_started")  # not_started, in_progress, completed, abandoned
    
    # Performance Metrics
    score = Column(Float, nullable=True)  # performance score if applicable
    accuracy = Column(Float, nullable=True)  # accuracy percentage
    speed = Column(Float, nullable=True)  # completion speed
    efficiency = Column(Float, nullable=True)  # learning efficiency
    
    # Learning Analytics
    engagement_level = Column(Float, default=0.0)  # 0.0 to 1.0
    retention_rate = Column(Float, nullable=True)  # knowledge retention
    difficulty_perception = Column(Float, nullable=True)  # user's perception of difficulty
    satisfaction_rating = Column(Float, nullable=True)  # user satisfaction
    
    # Session Information
    session_start = Column(DateTime, nullable=True)
    session_end = Column(DateTime, nullable=True)
    session_duration = Column(Integer, default=0)  # minutes
    
    # User Behavior
    interaction_count = Column(Integer, default=0)  # number of interactions
    pause_count = Column(Integer, default=0)  # number of pauses
    rewind_count = Column(Integer, default=0)  # number of rewinds/reviews
    skip_count = Column(Integer, default=0)  # number of skips
    
    # Metadata
    notes = Column(Text, nullable=True)  # user notes
    feedback = Column(Text, nullable=True)  # user feedback
    tags = Column(JSON, nullable=True)  # list of tags
    
    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="progress_records")
    learning_path = relationship("LearningPath", back_populates="progress_records")
    resource = relationship("LearningResource", back_populates="progress_records")


class Assessment(Base):
    __tablename__ = "assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Assessment Configuration
    assessment_type = Column(String(50), nullable=False)  # skill_assessment, module_quiz, project_review, peer_review
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Assessment Content
    questions = Column(JSON, nullable=True)  # assessment questions
    answers = Column(JSON, nullable=True)  # user answers
    correct_answers = Column(JSON, nullable=True)  # correct answers
    scoring_rubric = Column(JSON, nullable=True)  # scoring criteria
    
    # Performance Metrics
    total_questions = Column(Integer, default=0)
    correct_answers_count = Column(Integer, default=0)
    score = Column(Float, default=0.0)  # 0.0 to 1.0
    accuracy = Column(Float, default=0.0)  # percentage of correct answers
    
    # Time Tracking
    time_limit = Column(Integer, nullable=True)  # minutes
    time_taken = Column(Integer, default=0)  # minutes
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Assessment Status
    status = Column(String(20), default="not_started")  # not_started, in_progress, completed, abandoned
    attempt_number = Column(Integer, default=1)
    max_attempts = Column(Integer, default=3)
    
    # Related Entities
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=True)
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=True)
    module_id = Column(UUID(as_uuid=True), ForeignKey("learning_modules.id"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True)
    
    # Feedback and Analysis
    feedback = Column(Text, nullable=True)  # automated or manual feedback
    strengths = Column(JSON, nullable=True)  # list of strengths
    areas_for_improvement = Column(JSON, nullable=True)  # list of improvement areas
    recommendations = Column(JSON, nullable=True)  # list of recommendations
    
    # Metadata
    is_adaptive = Column(Boolean, default=False)  # adaptive assessment
    difficulty_level = Column(String(20), default="intermediate")
    tags = Column(JSON, nullable=True)  # list of tags
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="assessments")


class LearningSession(Base):
    __tablename__ = "learning_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Session Information
    session_type = Column(String(50), nullable=False)  # study, practice, assessment, project_work
    title = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    
    # Session Timing
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    duration = Column(Integer, default=0)  # minutes
    is_active = Column(Boolean, default=True)
    
    # Session Content
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=True)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True)
    skill_ids = Column(JSON, nullable=True)  # list of skill IDs worked on
    
    # Session Metrics
    progress_made = Column(Float, default=0.0)  # 0.0 to 1.0
    items_completed = Column(Integer, default=0)
    items_started = Column(Integer, default=0)
    
    # Engagement Metrics
    engagement_score = Column(Float, default=0.0)  # 0.0 to 1.0
    focus_time = Column(Integer, default=0)  # minutes of focused work
    break_time = Column(Integer, default=0)  # minutes of breaks
    distraction_count = Column(Integer, default=0)  # number of distractions
    
    # Learning Analytics
    learning_velocity = Column(Float, nullable=True)  # learning speed
    retention_score = Column(Float, nullable=True)  # knowledge retention
    difficulty_perception = Column(Float, nullable=True)  # perceived difficulty
    satisfaction_rating = Column(Float, nullable=True)  # session satisfaction
    
    # User Behavior
    interaction_log = Column(JSON, nullable=True)  # detailed interaction log
    pause_log = Column(JSON, nullable=True)  # pause/break log
    navigation_log = Column(JSON, nullable=True)  # navigation patterns
    
    # Environment
    device_type = Column(String(50), nullable=True)  # desktop, mobile, tablet
    browser = Column(String(100), nullable=True)
    location = Column(String(200), nullable=True)
    
    # Metadata
    notes = Column(Text, nullable=True)  # user notes
    tags = Column(JSON, nullable=True)  # list of tags
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User")


class Note(Base):
    __tablename__ = "notes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Note Content
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    note_type = Column(String(50), default="general")  # general, concept, question, insight, todo
    
    # Note Context
    learning_path_id = Column(UUID(as_uuid=True), ForeignKey("learning_paths.id"), nullable=True)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True)
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=True)
    
    # Note Organization
    tags = Column(JSON, nullable=True)  # list of tags
    category = Column(String(100), nullable=True)
    priority = Column(String(20), default="medium")  # low, medium, high
    
    # Note Features
    is_public = Column(Boolean, default=False)
    is_favorite = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    
    # Rich Content
    attachments = Column(JSON, nullable=True)  # list of attachment URLs
    code_snippets = Column(JSON, nullable=True)  # list of code snippets
    links = Column(JSON, nullable=True)  # list of related links
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="notes")


# Pydantic Models for API
class ProgressRecordBase(BaseModel):
    entity_type: str
    entity_id: uuid.UUID
    learning_path_id: Optional[uuid.UUID] = None
    resource_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    progress_percentage: float = 0.0
    time_spent: int = 0
    completion_status: str = "not_started"
    score: Optional[float] = None
    accuracy: Optional[float] = None
    speed: Optional[float] = None
    efficiency: Optional[float] = None
    engagement_level: float = 0.0
    retention_rate: Optional[float] = None
    difficulty_perception: Optional[float] = None
    satisfaction_rating: Optional[float] = None
    session_start: Optional[datetime] = None
    session_end: Optional[datetime] = None
    session_duration: int = 0
    interaction_count: int = 0
    pause_count: int = 0
    rewind_count: int = 0
    skip_count: int = 0
    notes: Optional[str] = None
    feedback: Optional[str] = None
    tags: Optional[List[str]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class ProgressRecordCreate(ProgressRecordBase):
    pass


class ProgressRecordUpdate(BaseModel):
    progress_percentage: Optional[float] = None
    time_spent: Optional[int] = None
    completion_status: Optional[str] = None
    score: Optional[float] = None
    accuracy: Optional[float] = None
    speed: Optional[float] = None
    efficiency: Optional[float] = None
    engagement_level: Optional[float] = None
    retention_rate: Optional[float] = None
    difficulty_perception: Optional[float] = None
    satisfaction_rating: Optional[float] = None
    session_end: Optional[datetime] = None
    session_duration: Optional[int] = None
    interaction_count: Optional[int] = None
    pause_count: Optional[int] = None
    rewind_count: Optional[int] = None
    skip_count: Optional[int] = None
    notes: Optional[str] = None
    feedback: Optional[str] = None
    tags: Optional[List[str]] = None
    completed_at: Optional[datetime] = None


class ProgressRecordResponse(ProgressRecordBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AssessmentBase(BaseModel):
    assessment_type: str
    title: str
    description: Optional[str] = None
    questions: Optional[Dict[str, Any]] = None
    answers: Optional[Dict[str, Any]] = None
    correct_answers: Optional[Dict[str, Any]] = None
    scoring_rubric: Optional[Dict[str, Any]] = None
    total_questions: int = 0
    correct_answers_count: int = 0
    score: float = 0.0
    accuracy: float = 0.0
    time_limit: Optional[int] = None
    time_taken: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str = "not_started"
    attempt_number: int = 1
    max_attempts: int = 3
    skill_id: Optional[uuid.UUID] = None
    learning_path_id: Optional[uuid.UUID] = None
    module_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    feedback: Optional[str] = None
    strengths: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    is_adaptive: bool = False
    difficulty_level: str = "intermediate"
    tags: Optional[List[str]] = None


class AssessmentCreate(AssessmentBase):
    pass


class AssessmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    questions: Optional[Dict[str, Any]] = None
    answers: Optional[Dict[str, Any]] = None
    correct_answers: Optional[Dict[str, Any]] = None
    scoring_rubric: Optional[Dict[str, Any]] = None
    total_questions: Optional[int] = None
    correct_answers_count: Optional[int] = None
    score: Optional[float] = None
    accuracy: Optional[float] = None
    time_taken: Optional[int] = None
    completed_at: Optional[datetime] = None
    status: Optional[str] = None
    feedback: Optional[str] = None
    strengths: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class AssessmentResponse(AssessmentBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LearningSessionBase(BaseModel):
    session_type: str
    title: Optional[str] = None
    description: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: int = 0
    is_active: bool = True
    learning_path_id: Optional[uuid.UUID] = None
    resource_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    skill_ids: Optional[List[uuid.UUID]] = None
    progress_made: float = 0.0
    items_completed: int = 0
    items_started: int = 0
    engagement_score: float = 0.0
    focus_time: int = 0
    break_time: int = 0
    distraction_count: int = 0
    learning_velocity: Optional[float] = None
    retention_score: Optional[float] = None
    difficulty_perception: Optional[float] = None
    satisfaction_rating: Optional[float] = None
    interaction_log: Optional[Dict[str, Any]] = None
    pause_log: Optional[Dict[str, Any]] = None
    navigation_log: Optional[Dict[str, Any]] = None
    device_type: Optional[str] = None
    browser: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None


class LearningSessionCreate(LearningSessionBase):
    pass


class LearningSessionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    end_time: Optional[datetime] = None
    duration: Optional[int] = None
    is_active: Optional[bool] = None
    progress_made: Optional[float] = None
    items_completed: Optional[int] = None
    items_started: Optional[int] = None
    engagement_score: Optional[float] = None
    focus_time: Optional[int] = None
    break_time: Optional[int] = None
    distraction_count: Optional[int] = None
    learning_velocity: Optional[float] = None
    retention_score: Optional[float] = None
    difficulty_perception: Optional[float] = None
    satisfaction_rating: Optional[float] = None
    interaction_log: Optional[Dict[str, Any]] = None
    pause_log: Optional[Dict[str, Any]] = None
    navigation_log: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None


class LearningSessionResponse(LearningSessionBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class NoteBase(BaseModel):
    title: str
    content: str
    note_type: str = "general"
    learning_path_id: Optional[uuid.UUID] = None
    resource_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    skill_id: Optional[uuid.UUID] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    priority: str = "medium"
    is_public: bool = False
    is_favorite: bool = False
    is_archived: bool = False
    attachments: Optional[List[str]] = None
    code_snippets: Optional[List[Dict[str, Any]]] = None
    links: Optional[List[str]] = None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    note_type: Optional[str] = None
    learning_path_id: Optional[uuid.UUID] = None
    resource_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    skill_id: Optional[uuid.UUID] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    is_public: Optional[bool] = None
    is_favorite: Optional[bool] = None
    is_archived: Optional[bool] = None
    attachments: Optional[List[str]] = None
    code_snippets: Optional[List[Dict[str, Any]]] = None
    links: Optional[List[str]] = None


class NoteResponse(NoteBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Analytics and Reporting Models
class ProgressAnalyticsRequest(BaseModel):
    user_id: uuid.UUID
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    entity_type: Optional[str] = None
    learning_path_id: Optional[uuid.UUID] = None
    skill_id: Optional[uuid.UUID] = None
    group_by: Optional[str] = None  # day, week, month, skill, path


class LearningAnalyticsResponse(BaseModel):
    total_time_spent: int  # minutes
    total_sessions: int
    average_session_duration: float
    completion_rate: float
    average_score: float
    engagement_trend: List[Dict[str, Any]]
    skill_progress: List[Dict[str, Any]]
    learning_velocity: float
    retention_rate: float
    difficulty_distribution: Dict[str, int]
    time_distribution: Dict[str, int]
    recommendations: List[str] 