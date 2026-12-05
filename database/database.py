import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from database.models import Base
from core.config import config
from core.logger import logger

# Get DB Path from configurations
DB_PATH = config.get("db_path")

# Create Database Engine (enforcing SQLITE details)
# check_same_thread=False is needed for multi-threaded GUI apps
engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False}
)

# Enforce foreign key constraints in SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL") # Write-Ahead Logging for better concurrency
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()

# Session Factories
session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
Session = scoped_session(session_factory)

def init_db():
    """Initializes the database, creating all tables if they do not exist."""
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        Base.metadata.create_all(engine)
        logger.info(f"Database initialized successfully at {DB_PATH}.")
        return True
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        return False

def get_db_session():
    """Returns a new database session."""
    return Session()

def close_db_session():
    """Closes the scoped database session."""
    Session.remove()
