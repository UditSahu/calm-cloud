#!/usr/bin/env python3
"""
CalmCloud Backend Startup Script
"""
import uvicorn
import os
from pathlib import Path

def main():
    """Start the CalmCloud backend server"""
    
    # Set environment variables
    os.environ.setdefault("DATABASE_URL", "sqlite:///./calmcloud.db")
    os.environ.setdefault("SECRET_KEY", "calmcloud-dev-secret-key-change-in-production")
    os.environ.setdefault("ALGORITHM", "HS256")
    os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    
    # AI Service Configuration
    os.environ.setdefault("GEMINI_API_KEY", "AIzaSyAp6Wy3P3375sndCJPCErjZLD37qIsM7z0")
    os.environ.setdefault("GEMINI_MODEL", "gemini-1.5-flash")
    os.environ.setdefault("DEFAULT_AI_PROVIDER", "gemini")
    
    # Ensure we're in the backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    print("🚀 Starting CalmCloud Backend Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔧 Health Check: http://localhost:8000/health")
    print("\n" + "="*50)
    
    # Start the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()
