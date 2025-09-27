from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_, and_
from typing import List, Optional
from datetime import datetime, timedelta
from database import get_db
from models import User, Appointment, Resource, ForumPost, ScreeningResult, Analytics, UserRole, AppointmentStatus, ChatSession, ForumCategory
from schemas import AnalyticsData, DashboardStats
from auth import get_current_active_user, get_password_hash
from pydantic import BaseModel

router = APIRouter()

def check_admin_permission(current_user: User):
    # Allow admin and counselor roles to access admin panel
    if current_user.role not in [UserRole.ADMIN, UserRole.COUNSELOR]:
        raise HTTPException(status_code=403, detail="Admin or counselor access required")

@router.get("/dashboard", response_model=AnalyticsData)
async def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Get current date for filtering
    today = datetime.now().date()
    
    # Total users
    total_users = db.query(User).count()
    
    # Active sessions (users who logged in within last 24 hours)
    yesterday = datetime.now() - timedelta(days=1)
    active_sessions = db.query(User).filter(User.updated_at >= yesterday).count()
    
    # Appointments today
    appointments_today = db.query(Appointment).filter(
        func.date(Appointment.appointment_date) == today
    ).count()
    
    # Forum posts today
    forum_posts_today = db.query(ForumPost).filter(
        func.date(ForumPost.created_at) == today
    ).count()
    
    # Screening completions (last 7 days)
    week_ago = datetime.now() - timedelta(days=7)
    screening_completions = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= week_ago
    ).count()
    
    # High risk users (severe screening results in last 30 days)
    month_ago = datetime.now() - timedelta(days=30)
    high_risk_users = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= month_ago,
        ScreeningResult.severity_level == "severe"
    ).count()
    
    return AnalyticsData(
        total_users=total_users,
        active_sessions=active_sessions,
        appointments_today=appointments_today,
        forum_posts_today=forum_posts_today,
        screening_completions=screening_completions,
        high_risk_users=high_risk_users
    )

@router.get("/detailed-stats", response_model=DashboardStats)
async def get_detailed_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # User registrations over last 30 days
    user_registrations = []
    for i in range(30):
        date = datetime.now().date() - timedelta(days=i)
        count = db.query(User).filter(func.date(User.created_at) == date).count()
        user_registrations.append({
            "date": date.isoformat(),
            "count": count
        })
    
    # Appointment trends over last 7 days
    appointment_trends = []
    for i in range(7):
        date = datetime.now().date() - timedelta(days=i)
        count = db.query(Appointment).filter(func.date(Appointment.appointment_date) == date).count()
        appointment_trends.append({
            "date": date.isoformat(),
            "count": count
        })
    
    # Popular resources (top 10 by view count)
    popular_resources = db.query(Resource).order_by(desc(Resource.view_count)).limit(10).all()
    popular_resources_data = [
        {
            "title": resource.title,
            "view_count": resource.view_count,
            "resource_type": resource.resource_type.value
        }
        for resource in popular_resources
    ]
    
    # Forum activity (posts and replies per category)
    forum_activity = db.query(
        ForumPost.category_id,
        func.count(ForumPost.id).label('post_count')
    ).group_by(ForumPost.category_id).all()
    
    forum_activity_data = [
        {
            "category_id": activity.category_id,
            "post_count": activity.post_count
        }
        for activity in forum_activity
    ]
    
    # Screening results distribution
    screening_results = db.query(
        ScreeningResult.severity_level,
        func.count(ScreeningResult.id).label('count')
    ).group_by(ScreeningResult.severity_level).all()
    
    screening_results_data = [
        {
            "severity": result.severity_level.value,
            "count": result.count
        }
        for result in screening_results
    ]
    
    return DashboardStats(
        user_registrations=user_registrations,
        appointment_trends=appointment_trends,
        popular_resources=popular_resources_data,
        forum_activity=forum_activity_data,
        screening_results=screening_results_data
    )

@router.get("/users")
async def get_all_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    total_count = db.query(User).count()
    users = db.query(User).offset(skip).limit(limit).all()
    
    return {
        "users": users,
        "total": total_count,
        "count": len(users)
    }

@router.get("/high-risk-users")
async def get_high_risk_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Get users with severe screening results in last 30 days
    month_ago = datetime.now() - timedelta(days=30)
    high_risk_results = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= month_ago,
        ScreeningResult.severity_level == "severe"
    ).all()
    
    # Get unique users
    user_ids = list(set([result.user_id for result in high_risk_results]))
    users = db.query(User).filter(User.id.in_(user_ids)).all()
    
    return [
        {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "college_name": user.college_name,
            "latest_screening": max([r for r in high_risk_results if r.user_id == user.id], 
                                 key=lambda x: x.created_at)
        }
        for user in users
    ]

@router.post("/send-alert/{user_id}")
async def send_wellness_alert(
    user_id: int,
    message: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # In a real implementation, you would send email/SMS/push notification
    # For now, we'll just log the alert
    return {
        "message": f"Wellness alert sent to {user.full_name}",
        "alert_content": message,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/system-health")
async def get_system_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Basic system health metrics
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_appointments = db.query(Appointment).count()
    total_resources = db.query(Resource).count()
    total_forum_posts = db.query(ForumPost).count()
    
    return {
        "status": "healthy",
        "metrics": {
            "total_users": total_users,
            "active_users": active_users,
            "user_activity_rate": round((active_users / total_users * 100), 2) if total_users > 0 else 0,
            "total_appointments": total_appointments,
            "total_resources": total_resources,
            "total_forum_posts": total_forum_posts
        },
        "timestamp": datetime.now().isoformat()
    }

@router.post("/create-counselor")
async def create_counselor_account(
    email: str,
    username: str,
    full_name: str,
    password: str,
    specialization: str,
    license_number: str,
    experience_years: int,
    bio: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    from auth import get_password_hash
    from models import Counselor
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create counselor user account
    hashed_password = get_password_hash(password)
    counselor_user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
        full_name=full_name,
        role=UserRole.COUNSELOR,
        is_active=True,
        is_verified=True
    )
    
    db.add(counselor_user)
    db.commit()
    db.refresh(counselor_user)
    
    # Create counselor profile
    counselor_profile = Counselor(
        user_id=counselor_user.id,
        specialization=specialization,
        license_number=license_number,
        experience_years=experience_years,
        bio=bio,
        is_available=True
    )
    
    db.add(counselor_profile)
    db.commit()
    
    return {
        "message": "Counselor account created successfully",
        "counselor_id": counselor_user.id,
        "email": email
    }

# New Admin Dashboard Endpoints

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

@router.get("/stats")
async def get_admin_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive admin statistics for dashboard with real-time data"""
    check_admin_permission(current_user)
    
    # Basic counts - Real data from actual usage
    total_users = db.query(User).count()
    total_appointments = db.query(Appointment).count()
    total_forum_posts = db.query(ForumPost).count()
    total_chat_sessions = db.query(ChatSession).count()
    
    # Active users (logged in within last 24 hours)
    yesterday = datetime.now() - timedelta(days=1)
    active_users = db.query(User).filter(User.updated_at >= yesterday).count()
    
    # Today's activity
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    
    new_users_today = db.query(User).filter(User.created_at >= today_start).count()
    appointments_today = db.query(Appointment).filter(Appointment.created_at >= today_start).count()
    forum_posts_today = db.query(ForumPost).filter(ForumPost.created_at >= today_start).count()
    chat_sessions_today = db.query(ChatSession).filter(ChatSession.created_at >= today_start).count()
    
    # System alerts (high-risk users, pending appointments, etc.)
    month_ago = datetime.now() - timedelta(days=30)
    high_risk_count = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= month_ago,
        ScreeningResult.severity_level.in_(["severe", "moderately_severe"])
    ).count()
    
    pending_appointments = db.query(Appointment).filter(
        Appointment.status == AppointmentStatus.PENDING
    ).count()
    
    system_alerts = high_risk_count + pending_appointments
    
    # Real-time metrics
    current_hour = datetime.now().replace(minute=0, second=0, microsecond=0)
    hour_ago = current_hour - timedelta(hours=1)
    
    recent_activity = {
        "last_hour_logins": db.query(User).filter(User.updated_at >= hour_ago).count(),
        "last_hour_posts": db.query(ForumPost).filter(ForumPost.created_at >= hour_ago).count(),
        "last_hour_chats": db.query(ChatSession).filter(ChatSession.created_at >= hour_ago).count(),
    }
    
    return {
        "totalUsers": total_users,
        "totalAppointments": total_appointments,
        "forumPosts": total_forum_posts,
        "chatSessions": total_chat_sessions,
        "activeUsers": active_users,
        "systemAlerts": system_alerts,
        "todayStats": {
            "newUsers": new_users_today,
            "appointments": appointments_today,
            "forumPosts": forum_posts_today,
            "chatSessions": chat_sessions_today
        },
        "realtimeActivity": recent_activity,
        "lastUpdated": datetime.now().isoformat()
    }

@router.get("/activity")
async def get_recent_activity(
    limit: int = Query(10, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get recent system activity"""
    check_admin_permission(current_user)
    
    activities = []
    
    # Recent user registrations
    recent_users = db.query(User).order_by(desc(User.created_at)).limit(5).all()
    for user in recent_users:
        activities.append({
            "id": f"user_{user.id}",
            "type": "user_registration",
            "title": "New User Registration",
            "description": f"{user.full_name} registered as a {user.role.value}",
            "time": get_time_ago(user.created_at),
            "icon": "user-plus",
            "color": "success"
        })
    
    # Recent appointments
    recent_appointments = db.query(Appointment).order_by(desc(Appointment.created_at)).limit(5).all()
    for apt in recent_appointments:
        student = db.query(User).filter(User.id == apt.student_id).first()
        activities.append({
            "id": f"apt_{apt.id}",
            "type": "appointment_scheduled",
            "title": "Appointment Scheduled",
            "description": f"{'Emergency ' if apt.is_emergency else ''}session scheduled for {student.full_name if student else 'Unknown'}",
            "time": get_time_ago(apt.created_at),
            "icon": "calendar-plus",
            "color": "warning" if apt.is_emergency else "info"
        })
    
    # Recent forum posts
    recent_posts = db.query(ForumPost).order_by(desc(ForumPost.created_at)).limit(5).all()
    for post in recent_posts:
        category = db.query(ForumCategory).filter(ForumCategory.id == post.category_id).first()
        activities.append({
            "id": f"post_{post.id}",
            "type": "forum_post",
            "title": "New Forum Post",
            "description": f"Post created in {category.name if category else 'Unknown'} category",
            "time": get_time_ago(post.created_at),
            "icon": "comment",
            "color": "info"
        })
    
    # Sort by time and limit
    activities.sort(key=lambda x: x["time"], reverse=True)
    return activities[:limit]

def get_time_ago(timestamp):
    """Convert timestamp to human-readable time ago"""
    now = datetime.now()
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=now.tzinfo)
    
    diff = now - timestamp
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"

@router.get("/users")
async def get_users_paginated(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    role: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get paginated users with filters"""
    check_admin_permission(current_user)
    
    query = db.query(User)
    
    # Apply filters
    if role:
        query = query.filter(User.role == UserRole(role))
    
    if status == "active":
        query = query.filter(User.is_active == True)
    elif status == "inactive":
        query = query.filter(User.is_active == False)
    
    if search:
        query = query.filter(
            or_(
                User.full_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%")
            )
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    users = query.offset(offset).limit(limit).all()
    
    return {
        "users": users,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }

@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update user information"""
    check_admin_permission(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update fields
    if user_update.full_name is not None:
        user.full_name = user_update.full_name
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.role is not None:
        user.role = UserRole(user_update.role)
    if user_update.is_active is not None:
        user.is_active = user_update.is_active
    
    user.updated_at = datetime.now()
    db.commit()
    
    return {"message": "User updated successfully", "user": user}

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a user"""
    check_admin_permission(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Don't allow deleting other admins
    if user.role == UserRole.ADMIN and user.id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot delete other admin users")
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully"}

@router.get("/appointments")
async def get_appointments_admin(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get appointments for admin dashboard"""
    check_admin_permission(current_user)
    
    query = db.query(Appointment)
    
    if status:
        query = query.filter(Appointment.status == AppointmentStatus(status))
    
    total = query.count()
    offset = (page - 1) * limit
    appointments = query.offset(offset).limit(limit).all()
    
    # Get appointment details with user info
    appointment_details = []
    for apt in appointments:
        student = db.query(User).filter(User.id == apt.student_id).first()
        counselor = db.query(User).filter(User.id == apt.counselor_id).first()
        
        appointment_details.append({
            "id": apt.id,
            "student_name": student.full_name if student else "Unknown",
            "student_email": student.email if student else "Unknown",
            "counselor_name": counselor.full_name if counselor else "Unassigned",
            "appointment_date": apt.appointment_date,
            "status": apt.status.value,
            "is_emergency": apt.is_emergency,
            "notes": apt.notes,
            "created_at": apt.created_at
        })
    
    return {
        "appointments": appointment_details,
        "total": total,
        "page": page,
        "limit": limit
    }

@router.get("/appointments/stats")
async def get_appointment_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get appointment statistics"""
    check_admin_permission(current_user)
    
    today = datetime.now().date()
    week_ago = datetime.now() - timedelta(days=7)
    
    # Today's appointments
    today_appointments = db.query(Appointment).filter(
        func.date(Appointment.appointment_date) == today
    ).count()
    
    # Pending appointments
    pending_appointments = db.query(Appointment).filter(
        Appointment.status == AppointmentStatus.PENDING
    ).count()
    
    # Completed this week
    completed_this_week = db.query(Appointment).filter(
        Appointment.status == AppointmentStatus.COMPLETED,
        Appointment.appointment_date >= week_ago
    ).count()
    
    # Emergency appointments
    emergency_appointments = db.query(Appointment).filter(
        Appointment.is_emergency == True,
        Appointment.appointment_date >= week_ago
    ).count()
    
    return {
        "todayAppointments": today_appointments,
        "pendingAppointments": pending_appointments,
        "completedAppointments": completed_this_week,
        "emergencyAppointments": emergency_appointments
    }

@router.get("/forum/stats")
async def get_forum_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get forum statistics"""
    check_admin_permission(current_user)
    
    total_posts = db.query(ForumPost).count()
    total_categories = db.query(ForumCategory).count()
    
    # Active members (users who posted in last 30 days)
    month_ago = datetime.now() - timedelta(days=30)
    active_members = db.query(ForumPost.author_id).filter(
        ForumPost.created_at >= month_ago
    ).distinct().count()
    
    # Reported posts (placeholder - would need a reports table)
    reported_posts = 0
    
    return {
        "totalPosts": total_posts,
        "totalReplies": 0,  # Would need to implement replies count
        "reportedPosts": reported_posts,
        "activeMembers": active_members
    }

@router.post("/create-admin")
async def create_admin_user(
    email: str,
    username: str,
    full_name: str,
    password: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new admin user"""
    check_admin_permission(current_user)
    
    # Check if user already exists
    existing_user = db.query(User).filter(
        or_(User.email == email, User.username == username)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email or username already exists")
    
    # Create admin user
    hashed_password = get_password_hash(password)
    admin_user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
        full_name=full_name,
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True
    )
    
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    return {
        "message": "Admin user created successfully",
        "user_id": admin_user.id,
        "email": email
    }
