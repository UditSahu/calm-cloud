from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import hashlib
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

def init_db():
    conn = sqlite3.connect('simple_users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            college_name TEXT,
            department TEXT,
            year_of_study INTEGER,
            phone_number TEXT,
            emergency_contact TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/health")
async def health():
    return {"status": "healthy", "message": "Simple CalmCloud API is running"}

@app.post("/api/auth/register")
async def register(user: UserCreate):
    conn = None
    try:
        print(f"Registration attempt for: {user.email}")
        conn = sqlite3.connect('simple_users.db')
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE email = ? OR username = ?", (user.email, user.username))
        existing = cursor.fetchone()
        if existing:
            conn.close()
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Hash password
        password_hash = hashlib.sha256(user.password.encode()).hexdigest()
        print(f"Password hashed for user: {user.email}")
        
        # Insert user
        cursor.execute('''
            INSERT INTO users (email, username, full_name, password_hash, college_name, department, year_of_study, phone_number, emergency_contact)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user.email, user.username, user.full_name, password_hash, user.college_name, user.department, user.year_of_study, user.phone_number, user.emergency_contact))
        
        user_id = cursor.lastrowid
        conn.commit()
        print(f"User created with ID: {user_id}")
        
        result = {
            "id": user_id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "message": "Registration successful"
        }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Registration error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")
    finally:
        if conn:
            conn.close()

@app.post("/api/auth/login")
async def login(credentials: dict):
    try:
        conn = sqlite3.connect('simple_users.db')
        cursor = conn.cursor()
        
        email = credentials.get("email")
        password = credentials.get("password")
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        cursor.execute("SELECT id, email, username, full_name FROM users WHERE email = ? AND password_hash = ?", (email, password_hash))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                "access_token": "fake-jwt-token-for-demo",
                "token_type": "bearer",
                "user": {
                    "id": user[0],
                    "email": user[1], 
                    "username": user[2],
                    "full_name": user[3]
                }
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
