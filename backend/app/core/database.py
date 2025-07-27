from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from .config import get_database_url, settings
import logging

# Optional imports for Redis and Neo4j
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    GraphDatabase = None

logger = logging.getLogger(__name__)

# SQLAlchemy setup
SQLALCHEMY_DATABASE_URL = get_database_url()

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    poolclass=StaticPool,
    pool_pre_ping=True,
    echo=False,
    connect_args={"check_same_thread": False}  # Allow SQLite to work across threads
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Redis setup
def get_redis_client():
    from .config import settings
    if not settings.use_redis or not REDIS_AVAILABLE:
        return None
    redis_url = get_database_url().replace("postgresql://", "redis://")
    return redis.from_url(redis_url, decode_responses=True)


# Neo4j setup
def get_neo4j_driver():
    from .config import settings
    if not settings.use_neo4j or not NEO4J_AVAILABLE:
        return None
    return GraphDatabase.driver(
        settings.neo4j_url,
        auth=(settings.neo4j_user, settings.neo4j_password)
    )


# Database initialization
def init_db():
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Initialize Redis (if enabled)
        if settings.use_redis:
            redis_client = get_redis_client()
            if redis_client:
                redis_client.ping()
                logger.info("Redis connection established")
        
        # Initialize Neo4j (if enabled)
        if settings.use_neo4j:
            neo4j_driver = get_neo4j_driver()
            if neo4j_driver:
                with neo4j_driver.session() as session:
                    session.run("RETURN 1")
                neo4j_driver.close()
                logger.info("Neo4j connection established")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


# Health check
def check_db_health():
    try:
        # Check SQLite
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        
        # Check Redis (if enabled)
        if settings.use_redis:
            redis_client = get_redis_client()
            if redis_client:
                redis_client.ping()
        
        # Check Neo4j (if enabled)
        if settings.use_neo4j:
            neo4j_driver = get_neo4j_driver()
            if neo4j_driver:
                with neo4j_driver.session() as session:
                    session.run("RETURN 1")
                neo4j_driver.close()
        
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False 