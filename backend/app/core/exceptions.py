from fastapi import HTTPException, status
from typing import Optional, Dict, Any


class LearningPlatformException(Exception):
    """Base exception for the learning platform."""
    
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class UserNotFoundException(LearningPlatformException):
    """Raised when a user is not found."""
    
    def __init__(self, user_id: str = None, email: str = None):
        message = "User not found"
        if user_id:
            message += f" with ID: {user_id}"
        elif email:
            message += f" with email: {email}"
        
        super().__init__(message, "USER_NOT_FOUND")


class AuthenticationException(LearningPlatformException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTHENTICATION_FAILED")


class AuthorizationException(LearningPlatformException):
    """Raised when user lacks required permissions."""
    
    def __init__(self, required_permissions: list = None):
        message = "Insufficient permissions"
        if required_permissions:
            message += f" - Required: {', '.join(required_permissions)}"
        
        super().__init__(message, "INSUFFICIENT_PERMISSIONS")


class SkillNotFoundException(LearningPlatformException):
    """Raised when a skill is not found."""
    
    def __init__(self, skill_id: str = None, skill_name: str = None):
        message = "Skill not found"
        if skill_id:
            message += f" with ID: {skill_id}"
        elif skill_name:
            message += f" with name: {skill_name}"
        
        super().__init__(message, "SKILL_NOT_FOUND")


class LearningPathNotFoundException(LearningPlatformException):
    """Raised when a learning path is not found."""
    
    def __init__(self, path_id: str = None):
        message = "Learning path not found"
        if path_id:
            message += f" with ID: {path_id}"
        
        super().__init__(message, "LEARNING_PATH_NOT_FOUND")


class ResourceNotFoundException(LearningPlatformException):
    """Raised when a learning resource is not found."""
    
    def __init__(self, resource_id: str = None, resource_type: str = None):
        message = "Learning resource not found"
        if resource_id:
            message += f" with ID: {resource_id}"
        if resource_type:
            message += f" of type: {resource_type}"
        
        super().__init__(message, "RESOURCE_NOT_FOUND")


class AssessmentNotFoundException(LearningPlatformException):
    """Raised when an assessment is not found."""
    
    def __init__(self, assessment_id: str = None):
        message = "Assessment not found"
        if assessment_id:
            message += f" with ID: {assessment_id}"
        
        super().__init__(message, "ASSESSMENT_NOT_FOUND")


class ProjectNotFoundException(LearningPlatformException):
    """Raised when a project is not found."""
    
    def __init__(self, project_id: str = None):
        message = "Project not found"
        if project_id:
            message += f" with ID: {project_id}"
        
        super().__init__(message, "PROJECT_NOT_FOUND")


class ValidationException(LearningPlatformException):
    """Raised when data validation fails."""
    
    def __init__(self, field: str = None, value: Any = None, constraint: str = None):
        message = "Validation failed"
        if field:
            message += f" for field: {field}"
        if value:
            message += f" with value: {value}"
        if constraint:
            message += f" - Constraint: {constraint}"
        
        super().__init__(message, "VALIDATION_FAILED")


class ContentProcessingException(LearningPlatformException):
    """Raised when content processing fails."""
    
    def __init__(self, content_type: str = None, error: str = None):
        message = "Content processing failed"
        if content_type:
            message += f" for type: {content_type}"
        if error:
            message += f" - Error: {error}"
        
        super().__init__(message, "CONTENT_PROCESSING_FAILED")


class AIProcessingException(LearningPlatformException):
    """Raised when AI processing fails."""
    
    def __init__(self, model: str = None, operation: str = None, error: str = None):
        message = "AI processing failed"
        if model:
            message += f" for model: {model}"
        if operation:
            message += f" during operation: {operation}"
        if error:
            message += f" - Error: {error}"
        
        super().__init__(message, "AI_PROCESSING_FAILED")


class DatabaseException(LearningPlatformException):
    """Raised when database operations fail."""
    
    def __init__(self, operation: str = None, table: str = None, error: str = None):
        message = "Database operation failed"
        if operation:
            message += f" during: {operation}"
        if table:
            message += f" on table: {table}"
        if error:
            message += f" - Error: {error}"
        
        super().__init__(message, "DATABASE_ERROR")


class ExternalAPIException(LearningPlatformException):
    """Raised when external API calls fail."""
    
    def __init__(self, api_name: str = None, endpoint: str = None, status_code: int = None):
        message = "External API call failed"
        if api_name:
            message += f" for API: {api_name}"
        if endpoint:
            message += f" at endpoint: {endpoint}"
        if status_code:
            message += f" with status: {status_code}"
        
        super().__init__(message, "EXTERNAL_API_ERROR")


class RateLimitException(LearningPlatformException):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, limit: int = None, window: str = None):
        message = "Rate limit exceeded"
        if limit:
            message += f" - Limit: {limit}"
        if window:
            message += f" per {window}"
        
        super().__init__(message, "RATE_LIMIT_EXCEEDED")


class FileUploadException(LearningPlatformException):
    """Raised when file upload fails."""
    
    def __init__(self, file_name: str = None, file_size: int = None, max_size: int = None):
        message = "File upload failed"
        if file_name:
            message += f" for file: {file_name}"
        if file_size and max_size:
            message += f" - Size: {file_size} exceeds limit: {max_size}"
        
        super().__init__(message, "FILE_UPLOAD_FAILED")


# Exception handlers
def handle_learning_platform_exception(exc: LearningPlatformException) -> HTTPException:
    """Convert LearningPlatformException to HTTPException."""
    status_code = status.HTTP_400_BAD_REQUEST
    
    # Map error codes to appropriate HTTP status codes
    error_code_mapping = {
        "USER_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "AUTHENTICATION_FAILED": status.HTTP_401_UNAUTHORIZED,
        "INSUFFICIENT_PERMISSIONS": status.HTTP_403_FORBIDDEN,
        "SKILL_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "LEARNING_PATH_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "RESOURCE_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "ASSESSMENT_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "PROJECT_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "VALIDATION_FAILED": status.HTTP_422_UNPROCESSABLE_ENTITY,
        "CONTENT_PROCESSING_FAILED": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "AI_PROCESSING_FAILED": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "DATABASE_ERROR": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "EXTERNAL_API_ERROR": status.HTTP_502_BAD_GATEWAY,
        "RATE_LIMIT_EXCEEDED": status.HTTP_429_TOO_MANY_REQUESTS,
        "FILE_UPLOAD_FAILED": status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
    }
    
    if exc.error_code in error_code_mapping:
        status_code = error_code_mapping[exc.error_code]
    
    return HTTPException(
        status_code=status_code,
        detail={
            "message": exc.message,
            "error_code": exc.error_code,
            "details": exc.details
        }
    )


# Utility functions for common error scenarios
def raise_user_not_found(user_id: str = None, email: str = None):
    """Raise UserNotFoundException."""
    raise UserNotFoundException(user_id=user_id, email=email)


def raise_skill_not_found(skill_id: str = None, skill_name: str = None):
    """Raise SkillNotFoundException."""
    raise SkillNotFoundException(skill_id=skill_id, skill_name=skill_name)


def raise_validation_error(field: str, value: Any = None, constraint: str = None):
    """Raise ValidationException."""
    raise ValidationException(field=field, value=value, constraint=constraint)


def raise_ai_processing_error(model: str = None, operation: str = None, error: str = None):
    """Raise AIProcessingException."""
    raise AIProcessingException(model=model, operation=operation, error=error) 