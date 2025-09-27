from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.base import Base
import os

# Use SQLite database
DATABASE_URL = "sqlite:///./smartbudget.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize the database and create tables"""
    # Import models to register them
    from models import expense, budget, user
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency to get DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()