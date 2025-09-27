from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from sqlalchemy.orm import Session
import uvicorn
import os
from pathlib import Path

from database import engine, get_db
from models import Base
from routers import auth, users, appointments, resources, forum, admin, screening, chat, dashboard, assessment

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CalmCloud - Digital Psychological Intervention System",
    description="A comprehensive mental health platform for college students",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (CSS, JS, images)
app.mount("/css", StaticFiles(directory="../css"), name="css")
app.mount("/js", StaticFiles(directory="../js"), name="js")
app.mount("/img", StaticFiles(directory="../img"), name="img")

# Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(appointments.router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(resources.router, prefix="/api/resources", tags=["Resources"])
app.include_router(forum.router, prefix="/api/forum", tags=["Forum"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(screening.router, prefix="/api/screening", tags=["Screening"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(assessment.router, prefix="/api/assessment", tags=["Assessment"])

# Serve HTML pages
@app.get("/", response_class=HTMLResponse)
async def read_root():
    return FileResponse("../index.html")

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    return FileResponse("../dashboard.html")

@app.get("/screening", response_class=HTMLResponse)
async def screening():
    return FileResponse("../screening.html")

@app.get("/appointments", response_class=HTMLResponse)
async def appointments():
    return FileResponse("../appointments.html")

@app.get("/chat", response_class=HTMLResponse)
async def chat():
    return FileResponse("../chat.html")

@app.get("/forum", response_class=HTMLResponse)
async def forum():
    return FileResponse("../forum.html")

@app.get("/resources", response_class=HTMLResponse)
async def resources():
    return FileResponse("../resources.html")

@app.get("/admin", response_class=HTMLResponse)
async def admin():
    return FileResponse("../admin.html")

@app.get("/login", response_class=HTMLResponse)
async def login():
    return FileResponse("../login.html")

@app.get("/register", response_class=HTMLResponse)
async def register():
    return FileResponse("../register.html")

@app.get("/emergency", response_class=HTMLResponse)
async def emergency():
    return FileResponse("../emergency.html")

@app.get("/assessment", response_class=HTMLResponse)
async def assessment():
    return FileResponse("../assessment.html")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "CalmCloud Full-Stack API is running"}

# Catch-all route for SPA routing
@app.get("/{full_path:path}", response_class=HTMLResponse)
async def catch_all(full_path: str):
    # Check if it's a file request
    file_path = Path(f"../{full_path}")
    if file_path.exists() and file_path.is_file():
        return FileResponse(f"../{full_path}")
    
    # Otherwise serve index.html for SPA routing
    return FileResponse("../index.html")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("full_stack_main:app", host="0.0.0.0", port=port, reload=False)
