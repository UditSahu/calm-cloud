#!/usr/bin/env python3
"""
Reset Database Script for CalmCloud
This script will delete the existing database and create a new one with the correct schema.
"""

import os
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from database import engine, Base
from models import *  # Import all models

def reset_database():
    """Reset the database by dropping all tables and recreating them."""
    
    # Delete the existing database file if it exists
    db_file = backend_dir / "calmcloud.db"
    if db_file.exists():
        print("🗑️  Deleting existing database...")
        db_file.unlink()
    
    print("🔨 Creating new database tables...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database reset complete!")
    print("📍 Database location:", db_file)
    print("🚀 You can now start the server with: python start.py")

if __name__ == "__main__":
    reset_database()
