from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime

from ...core.database import get_db
from ...core.security import (
    get_current_user, get_current_active_user, require_admin, require_instructor,
    authenticate_user, create_user_tokens, security_manager
)
from ...models.user import (
    User, UserSkill, UserCreate, UserUpdate, UserResponse, UserSkillCreate,
    UserSkillUpdate, UserSkillResponse, UserLogin, Token
)
from ...core.exceptions import UserNotFoundException, ValidationException
# from ...services.skill_assessment import SkillAssessmentService
# from ...services.path_generator import PathGeneratorService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register a new user."""
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.email == user_data.email) | (User.username == user_data.username)
        ).first()
        
        if existing_user:
            raise ValidationException(
                field="email/username",
                value=user_data.email,
                constraint="User already exists"
            )
        
        # Create new user
        hashed_password = security_manager.get_password_hash(user_data.password)
        
        user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            learning_style=user_data.learning_style,
            preferred_difficulty=user_data.preferred_difficulty,
            preferred_pace=user_data.preferred_pace,
            time_availability=user_data.time_availability,
            preferred_languages=user_data.preferred_languages,
            career_goals=user_data.career_goals,
            years_of_experience=user_data.years_of_experience,
            current_role=user_data.current_role,
            company=user_data.company
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"New user registered: {user.email}")
        
        return user
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error registering user: {e}")
        raise


@router.post("/login", response_model=Token)
async def login_user(
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """Authenticate user and return access token."""
    try:
        user = authenticate_user(db, user_credentials.email, user_credentials.password)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user"
            )
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        # Create tokens
        tokens = create_user_tokens(user)
        
        logger.info(f"User logged in: {user.email}")
        
        return tokens
        
    except Exception as e:
        logger.error(f"Error during login: {e}")
        raise


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user's profile."""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile."""
    try:
        # Update user fields
        for field, value in user_data.dict(exclude_unset=True).items():
            setattr(current_user, field, value)
        
        current_user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(current_user)
        
        logger.info(f"User profile updated: {current_user.email}")
        
        return current_user
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating user profile: {e}")
        raise


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete current user's account."""
    try:
        # Soft delete - mark as inactive
        current_user.is_active = False
        current_user.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"User account deactivated: {current_user.email}")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting user account: {e}")
        raise


@router.get("/me/skills", response_model=List[UserSkillResponse])
async def get_user_skills(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's skills."""
    user_skills = db.query(UserSkill).filter(UserSkill.user_id == current_user.id).all()
    return user_skills


@router.post("/me/skills", response_model=UserSkillResponse, status_code=status.HTTP_201_CREATED)
async def add_user_skill(
    skill_data: UserSkillCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a skill to current user's profile."""
    try:
        # Check if skill already exists for user
        existing_skill = db.query(UserSkill).filter(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == skill_data.skill_id
        ).first()
        
        if existing_skill:
            raise ValidationException(
                field="skill_id",
                value=str(skill_data.skill_id),
                constraint="Skill already exists for user"
            )
        
        user_skill = UserSkill(
            user_id=current_user.id,
            skill_id=skill_data.skill_id,
            proficiency_level=skill_data.proficiency_level,
            confidence_level=skill_data.confidence_level,
            experience_years=skill_data.experience_years
        )
        
        db.add(user_skill)
        db.commit()
        db.refresh(user_skill)
        
        logger.info(f"Skill added to user {current_user.email}: {skill_data.skill_id}")
        
        return user_skill
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding user skill: {e}")
        raise


@router.put("/me/skills/{skill_id}", response_model=UserSkillResponse)
async def update_user_skill(
    skill_id: str,
    skill_data: UserSkillUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a user's skill."""
    try:
        user_skill = db.query(UserSkill).filter(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == skill_id
        ).first()
        
        if not user_skill:
            raise UserNotFoundException(skill_id=skill_id)
        
        # Update skill fields
        for field, value in skill_data.dict(exclude_unset=True).items():
            setattr(user_skill, field, value)
        
        user_skill.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user_skill)
        
        logger.info(f"User skill updated: {current_user.email} - {skill_id}")
        
        return user_skill
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating user skill: {e}")
        raise


@router.delete("/me/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_user_skill(
    skill_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Remove a skill from user's profile."""
    try:
        user_skill = db.query(UserSkill).filter(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == skill_id
        ).first()
        
        if not user_skill:
            raise UserNotFoundException(skill_id=skill_id)
        
        db.delete(user_skill)
        db.commit()
        
        logger.info(f"User skill removed: {current_user.email} - {skill_id}")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error removing user skill: {e}")
        raise


@router.post("/me/skills/assess", response_model=Dict[str, Any])
async def assess_user_skills(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Start a comprehensive skill assessment for the user."""
    try:
        assessment_service = SkillAssessmentService()
        
        # Generate assessment questions based on user's current skills and goals
        assessment = await assessment_service.generate_skill_assessment(
            user_id=current_user.id,
            db=db
        )
        
        logger.info(f"Skill assessment started for user: {current_user.email}")
        
        return {
            "assessment_id": assessment.id,
            "total_questions": assessment.total_questions,
            "estimated_duration": assessment.estimated_duration,
            "skills_covered": assessment.skills_covered,
            "instructions": assessment.instructions
        }
        
    except Exception as e:
        logger.error(f"Error starting skill assessment: {e}")
        raise


@router.post("/me/skills/assess/{assessment_id}/submit", response_model=Dict[str, Any])
async def submit_skill_assessment(
    assessment_id: str,
    answers: Dict[str, Any],
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Submit answers for a skill assessment."""
    try:
        assessment_service = SkillAssessmentService()
        
        # Process assessment submission
        results = await assessment_service.process_assessment_submission(
            assessment_id=assessment_id,
            user_id=current_user.id,
            answers=answers,
            db=db
        )
        
        logger.info(f"Skill assessment submitted for user: {current_user.email}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error submitting skill assessment: {e}")
        raise


@router.get("/me/recommendations", response_model=Dict[str, Any])
async def get_user_recommendations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get personalized recommendations for the user."""
    try:
        # Get skill recommendations
        skill_recommendations = await get_skill_recommendations(current_user, db)
        
        # Get learning path recommendations
        path_recommendations = await get_path_recommendations(current_user, db)
        
        # Get resource recommendations
        resource_recommendations = await get_resource_recommendations(current_user, db)
        
        # Get project recommendations
        project_recommendations = await get_project_recommendations(current_user, db)
        
        return {
            "skill_recommendations": skill_recommendations,
            "path_recommendations": path_recommendations,
            "resource_recommendations": resource_recommendations,
            "project_recommendations": project_recommendations,
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting user recommendations: {e}")
        raise


@router.post("/me/learning-path/generate", response_model=Dict[str, Any])
async def generate_learning_path(
    target_skills: List[str],
    constraints: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a personalized learning path for the user."""
    try:
        path_generator = PathGeneratorService()
        
        # Generate optimal learning path
        path_data = await path_generator.generate_optimal_path(
            user=current_user,
            target_skills=target_skills,
            constraints=constraints or {},
            db=db
        )
        
        logger.info(f"Learning path generated for user: {current_user.email}")
        
        return path_data
        
    except Exception as e:
        logger.error(f"Error generating learning path: {e}")
        raise


# Admin endpoints
@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)."""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get user by ID (admin only)."""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise UserNotFoundException(user_id=user_id)
    
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update user (admin only)."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise UserNotFoundException(user_id=user_id)
        
        # Update user fields
        for field, value in user_data.dict(exclude_unset=True).items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        
        logger.info(f"User updated by admin: {user.email}")
        
        return user
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating user: {e}")
        raise


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete user (admin only)."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise UserNotFoundException(user_id=user_id)
        
        # Soft delete
        user.is_active = False
        user.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"User deleted by admin: {user.email}")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting user: {e}")
        raise


# Helper functions
async def get_skill_recommendations(user: User, db: Session) -> List[Dict[str, Any]]:
    """Get skill recommendations for user."""
    # This would typically use AI/ML models to generate recommendations
    return [
        {
            "skill_name": "Python Programming",
            "reason": "High demand in your target industry",
            "priority": "high",
            "estimated_time": 40
        },
        {
            "skill_name": "Machine Learning",
            "reason": "Aligns with your career goals",
            "priority": "medium",
            "estimated_time": 60
        }
    ]


async def get_path_recommendations(user: User, db: Session) -> List[Dict[str, Any]]:
    """Get learning path recommendations for user."""
    return [
        {
            "path_name": "Full Stack Web Development",
            "description": "Complete path to become a full stack developer",
            "estimated_duration": 120,
            "difficulty": "intermediate",
            "skills_covered": ["HTML", "CSS", "JavaScript", "React", "Node.js"]
        }
    ]


async def get_resource_recommendations(user: User, db: Session) -> List[Dict[str, Any]]:
    """Get resource recommendations for user."""
    return [
        {
            "title": "Complete Python Bootcamp",
            "type": "course",
            "source": "Udemy",
            "rating": 4.8,
            "duration": "20 hours",
            "difficulty": "beginner"
        }
    ]


async def get_project_recommendations(user: User, db: Session) -> List[Dict[str, Any]]:
    """Get project recommendations for user."""
    return [
        {
            "title": "Build a REST API",
            "description": "Create a RESTful API using Python and Flask",
            "difficulty": "intermediate",
            "estimated_time": 8,
            "skills_developed": ["Python", "Flask", "API Design"]
        }
    ]


# Import datetime at the top
from datetime import datetime 