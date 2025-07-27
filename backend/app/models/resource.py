from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Integer, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from ..core.database import Base
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


# Many-to-many relationship table for resource skills
resource_skills = Table(
    'resource_skills',
    Base.metadata,
    Column('resource_id', UUID(as_uuid=True), ForeignKey('learning_resources.id'), primary_key=True),
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True),
    Column('relevance_score', Float, default=0.0)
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


class LearningResource(Base):
    __tablename__ = "learning_resources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    
    # Resource Classification
    resource_type = Column(String(50), nullable=False)  # video, article, course, tutorial, documentation, book, podcast, interactive
    content_format = Column(String(50), nullable=False)  # text, video, audio, interactive, mixed
    difficulty_level = Column(String(20), default="intermediate")
    estimated_duration = Column(Integer, default=0)  # minutes
    
    # Source Information
    source_url = Column(String(1000), nullable=True)
    source_type = Column(String(50), nullable=True)  # youtube, coursera, udemy, blog, documentation, github
    source_name = Column(String(200), nullable=True)
    author = Column(String(200), nullable=True)
    publisher = Column(String(200), nullable=True)
    
    # Content Quality
    quality_score = Column(Float, default=0.0)  # 0.0 to 1.0
    accuracy_score = Column(Float, default=0.0)
    relevance_score = Column(Float, default=0.0)
    engagement_score = Column(Float, default=0.0)
    
    # User Engagement
    view_count = Column(Integer, default=0)
    completion_rate = Column(Float, default=0.0)
    average_rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    
    # Learning Effectiveness
    learning_outcomes = Column(JSON, nullable=True)  # list of learning outcomes
    prerequisites = Column(JSON, nullable=True)  # list of prerequisite skill IDs
    target_audience = Column(String(200), nullable=True)
    
    # Content Features
    has_captions = Column(Boolean, default=False)
    has_transcript = Column(Boolean, default=False)
    is_interactive = Column(Boolean, default=False)
    has_exercises = Column(Boolean, default=False)
    has_quizzes = Column(Boolean, default=False)
    
    # Accessibility
    accessibility_features = Column(JSON, nullable=True)  # list of accessibility features
    language = Column(String(10), default="en")
    subtitles_available = Column(JSON, nullable=True)  # list of available subtitle languages
    
    # Cost and Licensing
    is_free = Column(Boolean, default=True)
    cost = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    license_type = Column(String(50), nullable=True)
    
    # Metadata
    tags = Column(JSON, nullable=True)  # list of tags
    categories = Column(JSON, nullable=True)  # list of categories
    keywords = Column(JSON, nullable=True)  # list of keywords for search
    
    # Content Management
    is_verified = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    content_updated_at = Column(DateTime, nullable=True)
    
    # AI Processing
    ai_processed = Column(Boolean, default=False)
    content_summary = Column(Text, nullable=True)
    key_concepts = Column(JSON, nullable=True)  # list of key concepts
    difficulty_analysis = Column(JSON, nullable=True)  # AI analysis of difficulty
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    skills = relationship("Skill", secondary=resource_skills, back_populates="resource_skills")
    learning_paths = relationship("LearningPath", secondary=learning_path_resources, back_populates="resources")
    bookmarks = relationship("Bookmark", back_populates="resource")
    reviews = relationship("ResourceReview", back_populates="resource")
    progress_records = relationship("ProgressRecord", back_populates="resource")


class ResourceReview(Base):
    __tablename__ = "resource_reviews"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Review Content
    rating = Column(Float, nullable=False)  # 1.0 to 5.0
    title = Column(String(200), nullable=True)
    review_text = Column(Text, nullable=True)
    
    # Review Categories
    quality_rating = Column(Float, nullable=True)
    difficulty_rating = Column(Float, nullable=True)
    relevance_rating = Column(Float, nullable=True)
    engagement_rating = Column(Float, nullable=True)
    
    # Helpfulness
    helpful_votes = Column(Integer, default=0)
    total_votes = Column(Integer, default=0)
    
    # Metadata
    is_verified_purchase = Column(Boolean, default=False)
    is_helpful = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    resource = relationship("LearningResource", back_populates="reviews")
    user = relationship("User")


class Bookmark(Base):
    __tablename__ = "bookmarks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=False)
    
    # Bookmark Information
    title = Column(String(200), nullable=True)
    notes = Column(Text, nullable=True)
    tags = Column(JSON, nullable=True)  # list of tags
    
    # Progress
    is_completed = Column(Boolean, default=False)
    completion_date = Column(DateTime, nullable=True)
    progress_percentage = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="bookmarks")
    resource = relationship("LearningResource", back_populates="bookmarks")


class ResourceSkill(Base):
    __tablename__ = "resource_skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=False)
    skill_id = Column(UUID(as_uuid=True), ForeignKey("skills.id"), nullable=False)
    relevance_score = Column(Float, default=0.0)  # 0.0 to 1.0
    coverage_level = Column(Float, default=0.0)  # how much of the skill is covered
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    resource = relationship("LearningResource")
    skill = relationship("Skill", back_populates="resource_skills")


# Pydantic Models for API
class LearningResourceBase(BaseModel):
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    resource_type: str
    content_format: str
    difficulty_level: str = "intermediate"
    estimated_duration: int = 0
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    source_name: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    learning_outcomes: Optional[List[str]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    target_audience: Optional[str] = None
    has_captions: bool = False
    has_transcript: bool = False
    is_interactive: bool = False
    has_exercises: bool = False
    has_quizzes: bool = False
    accessibility_features: Optional[List[str]] = None
    language: str = "en"
    subtitles_available: Optional[List[str]] = None
    is_free: bool = True
    cost: float = 0.0
    currency: str = "USD"
    license_type: Optional[str] = None
    tags: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    keywords: Optional[List[str]] = None


class LearningResourceCreate(LearningResourceBase):
    pass


class LearningResourceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    resource_type: Optional[str] = None
    content_format: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_duration: Optional[int] = None
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    source_name: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    learning_outcomes: Optional[List[str]] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    target_audience: Optional[str] = None
    has_captions: Optional[bool] = None
    has_transcript: Optional[bool] = None
    is_interactive: Optional[bool] = None
    has_exercises: Optional[bool] = None
    has_quizzes: Optional[bool] = None
    accessibility_features: Optional[List[str]] = None
    language: Optional[str] = None
    subtitles_available: Optional[List[str]] = None
    is_free: Optional[bool] = None
    cost: Optional[float] = None
    currency: Optional[str] = None
    license_type: Optional[str] = None
    tags: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    is_verified: Optional[bool] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None


class LearningResourceResponse(LearningResourceBase):
    id: uuid.UUID
    quality_score: float
    accuracy_score: float
    relevance_score: float
    engagement_score: float
    view_count: int
    completion_rate: float
    average_rating: float
    review_count: int
    is_verified: bool
    is_featured: bool
    is_active: bool
    content_updated_at: Optional[datetime] = None
    ai_processed: bool
    content_summary: Optional[str] = None
    key_concepts: Optional[List[str]] = None
    difficulty_analysis: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    skills: List['SkillResponse'] = []
    
    class Config:
        from_attributes = True


class ResourceReviewBase(BaseModel):
    rating: float
    title: Optional[str] = None
    review_text: Optional[str] = None
    quality_rating: Optional[float] = None
    difficulty_rating: Optional[float] = None
    relevance_rating: Optional[float] = None
    engagement_rating: Optional[float] = None


class ResourceReviewCreate(ResourceReviewBase):
    resource_id: uuid.UUID


class ResourceReviewUpdate(BaseModel):
    rating: Optional[float] = None
    title: Optional[str] = None
    review_text: Optional[str] = None
    quality_rating: Optional[float] = None
    difficulty_rating: Optional[float] = None
    relevance_rating: Optional[float] = None
    engagement_rating: Optional[float] = None


class ResourceReviewResponse(ResourceReviewBase):
    id: uuid.UUID
    resource_id: uuid.UUID
    user_id: uuid.UUID
    helpful_votes: int
    total_votes: int
    is_verified_purchase: bool
    is_helpful: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class BookmarkBase(BaseModel):
    resource_id: uuid.UUID
    title: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None


class BookmarkCreate(BookmarkBase):
    pass


class BookmarkUpdate(BaseModel):
    title: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    is_completed: Optional[bool] = None
    progress_percentage: Optional[float] = None


class BookmarkResponse(BookmarkBase):
    id: uuid.UUID
    user_id: uuid.UUID
    is_completed: bool
    completion_date: Optional[datetime] = None
    progress_percentage: float
    created_at: datetime
    updated_at: datetime
    resource: LearningResourceResponse
    
    class Config:
        from_attributes = True


class ResourceSkillBase(BaseModel):
    skill_id: uuid.UUID
    relevance_score: float = 0.0
    coverage_level: float = 0.0


class ResourceSkillCreate(ResourceSkillBase):
    resource_id: uuid.UUID


class ResourceSkillUpdate(BaseModel):
    relevance_score: Optional[float] = None
    coverage_level: Optional[float] = None


class ResourceSkillResponse(ResourceSkillBase):
    id: uuid.UUID
    resource_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    skill: 'SkillResponse'
    
    class Config:
        from_attributes = True


# Resource Search and Recommendation Models
class ResourceSearchParams(BaseModel):
    query: Optional[str] = None
    resource_type: Optional[str] = None
    content_format: Optional[str] = None
    difficulty_level: Optional[str] = None
    source_type: Optional[str] = None
    skill_ids: Optional[List[uuid.UUID]] = None
    is_free: Optional[bool] = None
    language: Optional[str] = None
    tags: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    quality_score_min: Optional[float] = None
    average_rating_min: Optional[float] = None
    estimated_duration_min: Optional[int] = None
    estimated_duration_max: Optional[int] = None
    is_verified: Optional[bool] = None
    is_featured: Optional[bool] = None
    limit: int = 50
    offset: int = 0


class ResourceRecommendationParams(BaseModel):
    user_id: uuid.UUID
    skill_ids: Optional[List[uuid.UUID]] = None
    learning_path_id: Optional[uuid.UUID] = None
    preferred_resource_types: Optional[List[str]] = None
    preferred_content_formats: Optional[List[str]] = None
    difficulty_preference: Optional[str] = None
    time_availability: Optional[int] = None
    learning_style: Optional[Dict[str, Any]] = None
    limit: int = 10 