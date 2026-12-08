"""
Database Engine & Session Management
Supports MySQL via PyMySQL with automatic resilient fallback to SQLite for local development.
"""

import os
import logging
import socket
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

logger = logging.getLogger(__name__)

# Base model for all SQLAlchemy tables
Base = declarative_base()

# Retrieve configured Database URL or fallback
DEFAULT_MYSQL_URL = "mysql+pymysql://stocksense_user:password@localhost:3306/stocksense_db"
DATABASE_URL = os.getenv("DATABASE_URL", "")
if not DATABASE_URL:
    if os.getenv("RENDER", "").lower() == "true" or os.getenv("ENVIRONMENT", "development") == "production":
        db_path = os.path.join(os.path.dirname(__file__), "..", "..", "stocksense.db")
        DATABASE_URL = f"sqlite:///{os.path.abspath(db_path)}"
    else:
        DATABASE_URL = DEFAULT_MYSQL_URL

# Normalize Render postgres:// URLs for SQLAlchemy 2.x
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = None
SessionLocal = None

def _is_mysql_port_reachable(host: str = "127.0.0.1", port: int = 3306, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def init_db_engine():
    global engine, SessionLocal
    # Try configured database first
    if "mysql" in DATABASE_URL:
        # Fast probe port 3306 to avoid long socket timeout on local dev
        mysql_reachable = _is_mysql_port_reachable()
        if mysql_reachable:
            try:
                test_engine = create_engine(
                    DATABASE_URL,
                    pool_pre_ping=True,
                    pool_recycle=3600,
                    connect_args={"connect_timeout": 2}
                )
                # Test connection
                with test_engine.connect() as conn:
                    pass
                engine = test_engine
                logger.info("Successfully connected to MySQL database.")
            except Exception as e:
                logger.warning(
                    f"MySQL server at {DATABASE_URL} is not reachable ({e}). "
                    "Falling back to local SQLite database for development."
                )
                mysql_reachable = False

        if not mysql_reachable:
            logger.info("Local MySQL server not running on port 3306. Using SQLite database for development.")
            db_path = os.path.join(os.path.dirname(__file__), "..", "..", "stocksense.db")
            engine = create_engine(
                f"sqlite:///{os.path.abspath(db_path)}",
                connect_args={"check_same_thread": False}
            )
    else:
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

init_db_engine()

def get_db():
    """
    FastAPI dependency yielding a database session per request.
    """
    if SessionLocal is None:
        init_db_engine()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_all_tables():
    """
    Create all defined model tables in the database.
    """
    if engine is not None:
        Base.metadata.create_all(bind=engine)
