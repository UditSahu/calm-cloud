from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserCreate(BaseModel):
    email: str
    username: str
    full_name: str
    password: str
    college_name: str = None
    department: str = None
    year_of_study: int = None
    phone_number: str = None
    emergency_contact: str = None

# In-memory storage for demo
users_db = []

@app.get("/health")
async def health():
    return {"status": "healthy", "message": "Minimal CalmCloud API is running"}

@app.post("/api/auth/register")
async def register(user: UserCreate):
    # Check if user exists
    for existing_user in users_db:
        if existing_user["email"] == user.email or existing_user["username"] == user.username:
            raise HTTPException(status_code=400, detail="User already exists")
    
    # Create user
    new_user = {
        "id": len(users_db) + 1,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "password": user.password,  # In production, hash this
        "college_name": user.college_name,
        "department": user.department,
        "year_of_study": user.year_of_study,
        "phone_number": user.phone_number,
        "emergency_contact": user.emergency_contact
    }
    
    users_db.append(new_user)
    
    return {
        "id": new_user["id"],
        "email": new_user["email"],
        "username": new_user["username"],
        "full_name": new_user["full_name"],
        "message": "Registration successful"
    }

@app.post("/api/auth/login")
async def login(credentials: dict):
    email = credentials.get("email")
    password = credentials.get("password")
    
    for user in users_db:
        if user["email"] == email and user["password"] == password:
            return {
                "access_token": "demo-token-123",
                "token_type": "bearer"
            }
    
    raise HTTPException(status_code=401, detail="Invalid credentials")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
