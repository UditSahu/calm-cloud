#!/usr/bin/env python3
"""
Fix static file serving for CalmCloud
Updates the main.py to properly serve HTML files
"""

import os
from pathlib import Path

def update_main_py():
    """Update main.py to serve HTML files correctly"""
    
    main_py_path = Path("main.py")
    
    if not main_py_path.exists():
        print("❌ main.py not found")
        return
    
    # Read current content
    with open(main_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if chat route already exists
    if '@app.get("/chat"' in content:
        print("✅ Chat route already exists")
        return
    
    # Add additional HTML routes
    additional_routes = '''
@app.get("/chat", response_class=HTMLResponse)
async def read_chat():
    with open("../chat.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/login", response_class=HTMLResponse)
async def read_login():
    with open("../login.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/register", response_class=HTMLResponse)
async def read_register():
    with open("../register.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/privacy", response_class=HTMLResponse)
async def read_privacy():
    with open("../privacy.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/terms", response_class=HTMLResponse)
async def read_terms():
    with open("../terms.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())
'''
    
    # Find the health check route and add before it
    health_route_pos = content.find('@app.get("/health")')
    if health_route_pos == -1:
        print("❌ Could not find health route")
        return
    
    # Insert additional routes
    new_content = content[:health_route_pos] + additional_routes + '\n' + content[health_route_pos:]
    
    # Write back
    with open(main_py_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Updated main.py with additional HTML routes")
    print("📝 Added routes: /chat, /login, /register, /privacy, /terms")

if __name__ == "__main__":
    print("🔧 Fixing static file serving...")
    update_main_py()
    print("🎉 Done! Restart your server to apply changes.")
