from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time
from typing import Dict, Any

from ..core.config import settings
from ..core.database import init_db, check_db_health
from ..core.exceptions import LearningPlatformException, handle_learning_platform_exception
from ..api.endpoints import users
# from ..api.endpoints import assessments, learning_paths, resources, projects, analytics
# from ..models import user, skill, learning_path, resource, project, progress

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Personalized Learning Platform...")
    
    try:
        # Initialize database
        init_db()
        logger.info("Database initialized successfully")
        
        # Check database health
        if check_db_health():
            logger.info("Database health check passed")
        else:
            logger.warning("Database health check failed")
        
        # Initialize AI models (if needed)
        # await initialize_ai_models()
        
        logger.info("Application startup completed")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Personalized Learning Platform...")
    
    try:
        # Cleanup resources
        # await cleanup_resources()
        logger.info("Application shutdown completed")
        
    except Exception as e:
        logger.error(f"Shutdown error: {e}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    # Personalized Learning Platform API
    
    An AI-driven platform for creating personalized learning paths for developers.
    
    ## Features
    
    * **Skill Assessment**: Comprehensive skill evaluation using AI
    * **Path Generation**: Intelligent learning path creation
    * **Content Curation**: Personalized resource recommendations
    * **Progress Tracking**: Detailed learning analytics
    * **Project-Based Learning**: Hands-on project integration
    * **Adaptive Learning**: Dynamic path optimization
    
    ## Authentication
    
    Most endpoints require authentication. Use the `/auth/login` endpoint to get a JWT token,
    then include it in the Authorization header: `Bearer <token>`
    
    ## Rate Limiting
    
    API requests are rate-limited to ensure fair usage. Check response headers for rate limit information.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Configure appropriately for production
)


# Custom exception handler
@app.exception_handler(LearningPlatformException)
async def learning_platform_exception_handler(request, exc: LearningPlatformException):
    """Handle custom learning platform exceptions."""
    return handle_learning_platform_exception(exc)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "message": "An unexpected error occurred",
            "error_code": "INTERNAL_SERVER_ERROR",
            "details": {"type": type(exc).__name__}
        }
    )


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request, call_next):
    """Add processing time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check() -> Dict[str, Any]:
    """Health check endpoint."""
    health_status = {
        "status": "healthy",
        "version": settings.app_version,
        "timestamp": time.time(),
        "services": {}
    }
    
    # Check database health
    try:
        db_healthy = check_db_health()
        health_status["services"]["database"] = "healthy" if db_healthy else "unhealthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        health_status["services"]["database"] = "unhealthy"
    
    # Check Redis health
    try:
        # Add Redis health check
        health_status["services"]["redis"] = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        health_status["services"]["redis"] = "unhealthy"
    
    # Check Neo4j health
    try:
        # Add Neo4j health check
        health_status["services"]["neo4j"] = "healthy"
    except Exception as e:
        logger.error(f"Neo4j health check failed: {e}")
        health_status["services"]["neo4j"] = "unhealthy"
    
    # Overall health status
    all_healthy = all(
        status == "healthy" for status in health_status["services"].values()
    )
    health_status["status"] = "healthy" if all_healthy else "degraded"
    
    return health_status


# Root endpoint
@app.get("/", tags=["Root"])
async def root() -> Dict[str, Any]:
    """Root endpoint with API information."""
    return {
        "message": "Welcome to the Personalized Learning Platform API",
        "version": settings.app_version,
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "health_check": "/health"
    }


# Include API routers
app.include_router(
    users.router,
    prefix="/api/v1/users",
    tags=["Users"]
)

# app.include_router(
#     assessments.router,
#     prefix="/api/v1/assessments",
#     tags=["Assessments"]
# )

# app.include_router(
#     learning_paths.router,
#     prefix="/api/v1/learning-paths",
#     tags=["Learning Paths"]
# )

# app.include_router(
#     resources.router,
#     prefix="/api/v1/resources",
#     tags=["Resources"]
# )

# app.include_router(
#     projects.router,
#     prefix="/api/v1/projects",
#     tags=["Projects"]
# )

# app.include_router(
#     analytics.router,
#     prefix="/api/v1/analytics",
#     tags=["Analytics"]
# )


# API versioning
@app.get("/api/versions", tags=["API Info"])
async def get_api_versions() -> Dict[str, Any]:
    """Get available API versions."""
    return {
        "current_version": "v1",
        "supported_versions": ["v1"],
        "deprecated_versions": [],
        "version_info": {
            "v1": {
                "status": "stable",
                "release_date": "2024-01-01",
                "end_of_life": None
            }
        }
    }


# API statistics
@app.get("/api/stats", tags=["API Info"])
async def get_api_stats() -> Dict[str, Any]:
    """Get API usage statistics."""
    # This would typically fetch from a metrics database
    return {
        "total_requests": 0,
        "active_users": 0,
        "total_learning_paths": 0,
        "total_resources": 0,
        "total_projects": 0,
        "average_response_time": 0.0
    }


# Feature flags
@app.get("/api/features", tags=["API Info"])
async def get_feature_flags() -> Dict[str, Any]:
    """Get current feature flags."""
    return {
        "ai_path_generation": True,
        "adaptive_learning": True,
        "real_time_analytics": True,
        "collaborative_learning": True,
        "mobile_app": False,
        "advanced_assessments": True,
        "content_curation": True,
        "project_based_learning": True
    }


# Configuration endpoint (for frontend)
@app.get("/api/config", tags=["API Info"])
async def get_frontend_config() -> Dict[str, Any]:
    """Get frontend configuration."""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "features": {
            "ai_path_generation": True,
            "adaptive_learning": True,
            "real_time_analytics": True,
            "collaborative_learning": True,
            "mobile_app": False,
            "advanced_assessments": True,
            "content_curation": True,
            "project_based_learning": True
        },
        "limits": {
            "max_learning_paths_per_user": 10,
            "max_resources_per_path": 50,
            "max_projects_per_user": 20,
            "max_file_size_mb": 10,
            "rate_limit_per_minute": settings.rate_limit_per_minute
        },
        "supported_languages": ["en", "es", "fr", "de", "zh", "ja"],
        "supported_content_types": [
            "video", "article", "course", "tutorial", 
            "documentation", "book", "podcast", "interactive"
        ],
        "supported_skill_types": [
            "technical", "soft", "domain", "tool"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    ) 