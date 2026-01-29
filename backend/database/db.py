"""
Database connection and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager
import os
from dotenv import load_dotenv

from backend.database.models import Base

# Load environment variables FIRST
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(PROJECT_ROOT, '.env')
load_dotenv(dotenv_path=env_path)

# Database URL from environment variable
# Format: postgresql://user[:password]@host:5432/dbname
# The project uses PostgreSQL only. If `DATABASE_URL` is not set in the environment,
# default to a sensible local Postgres URI used for development.
DATABASE_URL = os.getenv('DATABASE_URL') or 'postgresql://postgres@localhost:5432/resospine'

print(f"🔧 Database Connection: {'PostgreSQL' if 'postgresql' in DATABASE_URL else DATABASE_URL}")

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL query logging
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,
    max_overflow=20
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Thread-safe session
db_session = scoped_session(SessionLocal)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully")
    # Ensure `is_read` column exists on chat_messages (backfill migration)
    try:
        with engine.connect() as conn:
            exists = conn.execute("SELECT column_name FROM information_schema.columns WHERE table_name='chat_messages' AND column_name='is_read'")
            if exists.fetchone() is None:
                print("→ Migrating database: adding is_read column to chat_messages")
                conn.execute("ALTER TABLE chat_messages ADD COLUMN is_read boolean DEFAULT false")
                print("✓ Migration applied: is_read column added to chat_messages")
    except Exception as e:
        # Log and continue; in production use proper migrations
        print(f"Warning: failed to ensure is_read column exists: {e}")


def drop_db():
    """Drop all database tables (use with caution)"""
    Base.metadata.drop_all(bind=engine)
    print("✓ Database tables dropped")


@contextmanager
def get_db():
    """
    Context manager for database sessions
    Usage:
        with get_db() as db:
            user = db.query(User).filter_by(email=email).first()
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_db_session():
    """
    Dependency for FastAPI/Flask routes
    Usage in Flask:
        db = get_db_session()
        try:
            user = db.query(User).filter_by(email=email).first()
            db.commit()
        finally:
            db.close()
    """
    return SessionLocal()


# Initialize database on import (for development)
if __name__ == "__main__":
    init_db()
