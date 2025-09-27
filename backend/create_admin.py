#!/usr/bin/env python3
"""
Create Admin User Script for CalmCloud
This script creates an initial admin user for the system.
"""

import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from database import SessionLocal, engine
from models import User, UserRole, Base
from auth import get_password_hash
from datetime import datetime

def create_admin_user():
    """Create an initial admin user"""
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if admin user already exists
        existing_admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
        
        if existing_admin:
            print(f"✅ Admin user already exists: {existing_admin.email}")
            return existing_admin
        
        # Create admin user
        admin_email = "admin@calmcloud.com"
        admin_password = "admin123"
        
        hashed_password = get_password_hash(admin_password)
        
        admin_user = User(
            email=admin_email,
            username="admin",
            hashed_password=hashed_password,
            full_name="System Administrator",
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("🎉 Admin user created successfully!")
        print(f"📧 Email: {admin_email}")
        print(f"🔑 Password: {admin_password}")
        print(f"🆔 User ID: {admin_user.id}")
        print("\n⚠️  Please change the password after first login!")
        
        return admin_user
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
        return None
    finally:
        db.close()

def create_sample_data():
    """Create some sample data for testing"""
    db = SessionLocal()
    
    try:
        # Create sample students
        sample_users = [
            {
                "email": "student1@college.edu",
                "username": "student1",
                "full_name": "John Doe",
                "role": UserRole.STUDENT,
                "college_name": "State University",
                "department": "Computer Science",
                "year_of_study": 3
            },
            {
                "email": "student2@college.edu", 
                "username": "student2",
                "full_name": "Jane Smith",
                "role": UserRole.STUDENT,
                "college_name": "State University",
                "department": "Psychology",
                "year_of_study": 2
            },
            {
                "email": "counselor1@calmcloud.com",
                "username": "counselor1", 
                "full_name": "Dr. Sarah Wilson",
                "role": UserRole.COUNSELOR
            }
        ]
        
        created_users = []
        for user_data in sample_users:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            if existing_user:
                continue
                
            hashed_password = get_password_hash("password123")
            
            user = User(
                email=user_data["email"],
                username=user_data["username"],
                hashed_password=hashed_password,
                full_name=user_data["full_name"],
                role=user_data["role"],
                college_name=user_data.get("college_name"),
                department=user_data.get("department"),
                year_of_study=user_data.get("year_of_study"),
                is_active=True,
                is_verified=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            db.add(user)
            created_users.append(user)
        
        db.commit()
        
        if created_users:
            print(f"\n📊 Created {len(created_users)} sample users:")
            for user in created_users:
                print(f"   • {user.full_name} ({user.email}) - {user.role.value}")
        else:
            print("\n📊 Sample users already exist")
            
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 CalmCloud Admin Setup")
    print("=" * 40)
    
    # Create admin user
    admin_user = create_admin_user()
    
    if admin_user:
        # Create sample data
        create_sample_data()
        
        print("\n✅ Setup completed successfully!")
        print("\n🔗 Access the admin dashboard at:")
        print("   http://localhost:8000/static/admin.html")
        print("\n💡 Login credentials:")
        print("   Email: admin@calmcloud.com")
        print("   Password: admin123")
    else:
        print("\n❌ Setup failed!")
        sys.exit(1)
