from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import uvicorn

from database import engine, get_db
from models import Base
from routers import auth, users, appointments, resources, forum, admin, screening, chat, dashboard, assessment, journal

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

# Mount static files
app.mount("/static", StaticFiles(directory="../"), name="static")

# Mount CSS and JS files directly for better path resolution
app.mount("/css", StaticFiles(directory="../css"), name="css")
app.mount("/js", StaticFiles(directory="../js"), name="js")
app.mount("/img", StaticFiles(directory="../img"), name="img")

# Include routers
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
app.include_router(journal.router, prefix="/api/journal", tags=["Journal"])

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("../index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/chat", response_class=HTMLResponse)
async def read_chat():
    with open("../chat.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/chat.html", response_class=HTMLResponse)
async def read_chat_html():
    with open("../chat.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Add routes for other main pages
@app.get("/test_failed_endpoints.html", response_class=HTMLResponse)
async def read_test_endpoints():
    with open("../test_failed_endpoints.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/dashboard.html", response_class=HTMLResponse)
async def read_dashboard():
    with open("../dashboard.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/login.html", response_class=HTMLResponse)
async def read_login():
    with open("../login.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/register.html", response_class=HTMLResponse)
async def read_register():
    with open("../register.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/assessment.html", response_class=HTMLResponse)
async def read_assessment():
    with open("../assessment.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/forum.html", response_class=HTMLResponse)
async def read_forum():
    with open("../forum.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/resources.html", response_class=HTMLResponse)
async def read_resources():
    with open("../resources.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/emergency.html", response_class=HTMLResponse)
async def read_emergency():
    with open("../emergency.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/discussions.html", response_class=HTMLResponse)
async def read_discussions():
    with open("../discussions.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/journal.html", response_class=HTMLResponse)
async def read_journal():
    with open("../journal.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "CalmCloud API is running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
