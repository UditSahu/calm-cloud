#!/usr/bin/env python3
"""
CalmCloud Database Population Script
Adds sample data to the database for testing and demonstration
"""

import sys
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from faker import Faker
import random

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine
from models import (
    User, UserRole, Appointment, AppointmentStatus, ForumPost, ForumCategory,
    ChatSession, ScreeningResult, Resource, Analytics, Base
)
from auth import get_password_hash

# Initialize Faker for generating realistic data
fake = Faker()

def create_sample_users(db: Session, count: int = 25):
    """Create sample users with different roles"""
    print(f"📝 Creating {count} sample users...")
    
    users = []
    roles = [UserRole.STUDENT, UserRole.COUNSELOR, UserRole.ADMIN]
    role_weights = [0.8, 0.15, 0.05]  # 80% students, 15% counselors, 5% admins
    
    for i in range(count):
        role = random.choices(roles, weights=role_weights)[0]
        
        user = User(
            email=fake.email(),
            username=fake.username(),
            hashed_password=get_password_hash("password123"),
            full_name=fake.name(),
            role=role,
            is_active=True,
            is_verified=random.choice([True, False]),
            created_at=fake.date_time_between(start_date='-6M', end_date='now'),
            updated_at=fake.date_time_between(start_date='-1d', end_date='now')
        )
        
        db.add(user)
        users.append(user)
    
    db.commit()
    print(f"✅ Created {len(users)} users")
    return users

def create_sample_appointments(db: Session, users: list, count: int = 35):
    """Create sample appointments"""
    print(f"📅 Creating {count} sample appointments...")
    
    counselors = [u for u in users if u.role == UserRole.COUNSELOR]
    students = [u for u in users if u.role == UserRole.STUDENT]
    
    if not counselors or not students:
        print("⚠️ Need counselors and students to create appointments")
        return []
    
    appointments = []
    statuses = list(AppointmentStatus)
    
    for i in range(count):
        appointment = Appointment(
            student_id=random.choice(students).id,
            counselor_id=random.choice(counselors).id,
            appointment_date=fake.date_time_between(start_date='-2M', end_date='+1M'),
            duration=random.choice([30, 45, 60]),
            appointment_type=random.choice(['individual', 'group', 'emergency']),
            status=random.choice(statuses),
            notes=fake.text(max_nb_chars=200),
            created_at=fake.date_time_between(start_date='-2M', end_date='now')
        )
        
        db.add(appointment)
        appointments.append(appointment)
    
    db.commit()
    print(f"✅ Created {len(appointments)} appointments")
    return appointments

def create_sample_forum_posts(db: Session, users: list, count: int = 45):
    """Create sample forum posts"""
    print(f"💬 Creating {count} sample forum posts...")
    
    # Create categories first
    categories = [
        ForumCategory(name="General Discussion", description="General mental health discussions"),
        ForumCategory(name="Anxiety Support", description="Support for anxiety-related issues"),
        ForumCategory(name="Depression Support", description="Support for depression-related issues"),
        ForumCategory(name="Academic Stress", description="Dealing with academic pressure"),
        ForumCategory(name="Relationship Issues", description="Relationship and social support"),
        ForumCategory(name="Self Care", description="Self-care tips and strategies"),
    ]
    
    for category in categories:
        db.add(category)
    
    db.commit()
    
    posts = []
    students = [u for u in users if u.role == UserRole.STUDENT]
    
    if not students:
        print("⚠️ Need students to create forum posts")
        return []
    
    for i in range(count):
        post = ForumPost(
            title=fake.sentence(nb_words=6),
            content=fake.text(max_nb_chars=500),
            author_id=random.choice(students).id,
            category_id=random.choice(categories).id,
            is_anonymous=random.choice([True, False]),
            created_at=fake.date_time_between(start_date='-3M', end_date='now'),
            updated_at=fake.date_time_between(start_date='-1d', end_date='now')
        )
        
        db.add(post)
        posts.append(post)
    
    db.commit()
    print(f"✅ Created {len(posts)} forum posts")
    return posts

def create_sample_chat_sessions(db: Session, users: list, count: int = 60):
    """Create sample chat sessions"""
    print(f"💭 Creating {count} sample chat sessions...")
    
    students = [u for u in users if u.role == UserRole.STUDENT]
    
    if not students:
        print("⚠️ Need students to create chat sessions")
        return []
    
    sessions = []
    
    for i in range(count):
        session = ChatSession(
            user_id=random.choice(students).id,
            session_id=f"chat_{fake.uuid4()}",
            started_at=fake.date_time_between(start_date='-2M', end_date='now'),
            ended_at=fake.date_time_between(start_date='-2M', end_date='now') if random.choice([True, False]) else None,
            message_count=random.randint(5, 50),
            sentiment_score=random.uniform(-1.0, 1.0),
            topics=random.sample(['anxiety', 'depression', 'stress', 'relationships', 'academic', 'sleep'], k=random.randint(1, 3))
        )
        
        db.add(session)
        sessions.append(session)
    
    db.commit()
    print(f"✅ Created {len(sessions)} chat sessions")
    return sessions

def create_sample_screening_results(db: Session, users: list, count: int = 40):
    """Create sample screening results"""
    print(f"📊 Creating {count} sample screening results...")
    
    students = [u for u in users if u.role == UserRole.STUDENT]
    
    if not students:
        print("⚠️ Need students to create screening results")
        return []
    
    results = []
    screening_types = ['PHQ-9', 'GAD-7', 'Wellness Check']
    severity_levels = ['minimal', 'mild', 'moderate', 'moderately_severe', 'severe']
    
    for i in range(count):
        screening_type = random.choice(screening_types)
        
        # Generate realistic scores based on screening type
        if screening_type == 'PHQ-9':
            score = random.randint(0, 27)
            if score <= 4:
                severity = 'minimal'
            elif score <= 9:
                severity = 'mild'
            elif score <= 14:
                severity = 'moderate'
            elif score <= 19:
                severity = 'moderately_severe'
            else:
                severity = 'severe'
        elif screening_type == 'GAD-7':
            score = random.randint(0, 21)
            if score <= 4:
                severity = 'minimal'
            elif score <= 9:
                severity = 'mild'
            elif score <= 14:
                severity = 'moderate'
            else:
                severity = 'severe'
        else:  # Wellness Check
            score = random.randint(1, 10)
            severity = 'mild' if score >= 7 else 'moderate'
        
        result = ScreeningResult(
            user_id=random.choice(students).id,
            screening_type=screening_type,
            score=score,
            severity_level=severity,
            responses={'q1': random.randint(0, 3), 'q2': random.randint(0, 3)},  # Simplified
            created_at=fake.date_time_between(start_date='-3M', end_date='now')
        )
        
        db.add(result)
        results.append(result)
    
    db.commit()
    print(f"✅ Created {len(results)} screening results")
    return results

def create_sample_resources(db: Session, count: int = 20):
    """Create sample resources"""
    print(f"📚 Creating {count} sample resources...")
    
    resources = []
    categories = ['Mental Health', 'Academic Support', 'Crisis Resources', 'Self Care', 'Relationships']
    resource_types = ['article', 'video', 'podcast', 'tool', 'guide']
    
    for i in range(count):
        resource = Resource(
            title=fake.sentence(nb_words=4),
            description=fake.text(max_nb_chars=300),
            content=fake.text(max_nb_chars=1000),
            category=random.choice(categories),
            resource_type=random.choice(resource_types),
            url=fake.url(),
            is_featured=random.choice([True, False]),
            view_count=random.randint(0, 1000),
            created_at=fake.date_time_between(start_date='-6M', end_date='now'),
            updated_at=fake.date_time_between(start_date='-1M', end_date='now')
        )
        
        db.add(resource)
        resources.append(resource)
    
    db.commit()
    print(f"✅ Created {len(resources)} resources")
    return resources

def main():
    """Main function to populate the database"""
    print("🚀 CalmCloud Database Population Starting...")
    print("=" * 50)
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 5:  # More than just admin user
            response = input(f"Database already has {existing_users} users. Continue? (y/N): ")
            if response.lower() != 'y':
                print("❌ Operation cancelled")
                return
        
        # Create sample data
        users = create_sample_users(db, 25)
        appointments = create_sample_appointments(db, users, 35)
        posts = create_sample_forum_posts(db, users, 45)
        sessions = create_sample_chat_sessions(db, users, 60)
        results = create_sample_screening_results(db, users, 40)
        resources = create_sample_resources(db, 20)
        
        print("\n" + "=" * 50)
        print("✅ Database population completed successfully!")
        print(f"📊 Summary:")
        print(f"   - Users: {len(users)}")
        print(f"   - Appointments: {len(appointments)}")
        print(f"   - Forum Posts: {len(posts)}")
        print(f"   - Chat Sessions: {len(sessions)}")
        print(f"   - Screening Results: {len(results)}")
        print(f"   - Resources: {len(resources)}")
        print("\n🎉 Your admin dashboard should now show real data!")
        print("🔗 Access: http://localhost:8000/static/admin.html")
        
    except Exception as e:
        print(f"❌ Error populating database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
