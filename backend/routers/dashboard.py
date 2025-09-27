from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import Dict, List
from database import get_db
from models import User, Appointment, ScreeningResult, ForumPost, Resource, ChatSession
from auth import get_current_active_user
import json

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get dashboard statistics for the current user"""
    
    # Get user's appointment count
    appointment_count = db.query(Appointment).filter(
        Appointment.student_id == current_user.id
    ).count()
    
    # Get user's screening count
    screening_count = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).count()
    
    # Get user's chat session count
    chat_count = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).count()
    
    # Calculate wellness score from recent screenings
    recent_wellness = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id,
        ScreeningResult.screening_type == "wellness",
        ScreeningResult.created_at >= datetime.now() - timedelta(days=7)
    ).order_by(desc(ScreeningResult.created_at)).first()
    
    wellness_score = "--"
    if recent_wellness:
        # Convert wellness score to a 0-100 scale
        wellness_score = max(0, 100 - (recent_wellness.total_score * 10))
    
    return {
        "appointmentCount": appointment_count,
        "screeningCount": screening_count,
        "chatCount": chat_count,
        "wellnessScore": wellness_score
    }

@router.get("/analytics")
async def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive dashboard analytics for the current user"""
    
    # Get user's statistics
    total_screenings = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).count()
    
    total_appointments = db.query(Appointment).filter(
        Appointment.student_id == current_user.id
    ).count()
    
    forum_posts = db.query(ForumPost).filter(
        ForumPost.author_id == current_user.id
    ).count()
    
    chat_sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).count()
    
    # Get mood data for the last 7 days
    week_ago = datetime.now() - timedelta(days=7)
    mood_data = []
    
    recent_screenings = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id,
        ScreeningResult.created_at >= week_ago
    ).order_by(ScreeningResult.created_at).all()
    
    for screening in recent_screenings:
        mood_score = 10 - min(screening.score, 10)  # Convert to 0-10 scale, higher is better
        mood_data.append({
            "date": screening.created_at.strftime("%Y-%m-%d"),
            "mood": mood_score,
            "type": screening.screening_type
        })
    
    # If no mood data, provide sample data
    if not mood_data:
        for i in range(7):
            date = (datetime.now() - timedelta(days=6-i)).strftime("%Y-%m-%d")
            mood_data.append({
                "date": date,
                "mood": 7,  # Neutral mood
                "type": "estimated"
            })
    
    return {
        "total_screenings": total_screenings,
        "total_appointments": total_appointments,
        "forum_posts": forum_posts,
        "chat_sessions": chat_sessions,
        "mood_data": mood_data
    }

@router.get("/recent-activity")
async def get_recent_activity(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get recent activity for the current user"""
    
    activities = []
    
    # Recent screenings
    recent_screenings = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).order_by(desc(ScreeningResult.created_at)).limit(5).all()
    
    for screening in recent_screenings:
        activities.append({
            "type": "screening",
            "title": f"Completed {screening.screening_type.upper()} Assessment",
            "description": f"Score: {screening.total_score}, Level: {screening.severity_level.value}",
            "timestamp": screening.created_at.isoformat(),
            "icon": "fas fa-clipboard-check"
        })
    
    # Recent appointments
    recent_appointments = db.query(Appointment).filter(
        Appointment.student_id == current_user.id
    ).order_by(desc(Appointment.created_at)).limit(3).all()
    
    for appointment in recent_appointments:
        activities.append({
            "type": "appointment",
            "title": f"Appointment {appointment.status.value.title()}",
            "description": f"Scheduled for {appointment.appointment_date.strftime('%B %d, %Y at %I:%M %p')}",
            "timestamp": appointment.created_at.isoformat(),
            "icon": "fas fa-calendar-alt"
        })
    
    # Recent chat sessions
    recent_chats = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(desc(ChatSession.updated_at)).limit(3).all()
    
    for chat in recent_chats:
        activities.append({
            "type": "chat",
            "title": "AI Support Session",
            "description": "Chatted with AI support assistant",
            "timestamp": chat.updated_at.isoformat(),
            "icon": "fas fa-comments"
        })
    
    # Sort activities by timestamp
    activities.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return activities[:10]  # Return top 10 most recent

@router.get("/mood-tracking")
async def get_mood_tracking_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get mood tracking data for charts"""
    
    # Get wellness check results from the last 30 days
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    wellness_results = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id,
        ScreeningResult.screening_type == "wellness",
        ScreeningResult.created_at >= thirty_days_ago
    ).order_by(ScreeningResult.created_at).all()
    
    mood_data = []
    for result in wellness_results:
        # Convert score to mood rating (inverse relationship)
        mood_rating = max(1, 6 - (result.total_score // 2))
        mood_data.append({
            "date": result.created_at.strftime("%Y-%m-%d"),
            "mood": mood_rating,
            "score": result.total_score
        })
    
    return mood_data

@router.get("/progress-overview")
async def get_progress_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get progress overview data"""
    
    # Get screening trends
    phq9_results = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id,
        ScreeningResult.screening_type == "phq9"
    ).order_by(ScreeningResult.created_at).all()
    
    gad7_results = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id,
        ScreeningResult.screening_type == "gad7"
    ).order_by(ScreeningResult.created_at).all()
    
    progress_data = {
        "depression_trend": [
            {
                "date": result.created_at.strftime("%Y-%m-%d"),
                "score": result.total_score,
                "severity": result.severity_level.value
            } for result in phq9_results
        ],
        "anxiety_trend": [
            {
                "date": result.created_at.strftime("%Y-%m-%d"),
                "score": result.total_score,
                "severity": result.severity_level.value
            } for result in gad7_results
        ]
    }
    
    return progress_data

@router.get("/recommendations")
async def get_personalized_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get personalized recommendations based on user's recent assessments"""
    
    # Get most recent screening results
    recent_screening = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).order_by(desc(ScreeningResult.created_at)).first()
    
    recommendations = []
    
    if recent_screening:
        if recent_screening.screening_type == "phq9":
            if recent_screening.severity_level.value in ["moderate", "severe"]:
                recommendations.extend([
                    {
                        "title": "Schedule Professional Support",
                        "description": "Based on your recent assessment, consider booking an appointment with a counselor.",
                        "action": "Book Appointment",
                        "priority": "high",
                        "icon": "fas fa-calendar-plus"
                    },
                    {
                        "title": "Crisis Support Available",
                        "description": "If you're having thoughts of self-harm, emergency support is available 24/7.",
                        "action": "Get Help Now",
                        "priority": "urgent",
                        "icon": "fas fa-phone"
                    }
                ])
            else:
                recommendations.append({
                    "title": "Continue Self-Care",
                    "description": "Your recent assessment shows good progress. Keep up your wellness routine.",
                    "action": "View Resources",
                    "priority": "normal",
                    "icon": "fas fa-heart"
                })
        
        elif recent_screening.screening_type == "gad7":
            if recent_screening.severity_level.value in ["moderate", "severe"]:
                recommendations.append({
                    "title": "Anxiety Management Resources",
                    "description": "Explore breathing exercises and mindfulness techniques to help manage anxiety.",
                    "action": "View Techniques",
                    "priority": "high",
                    "icon": "fas fa-leaf"
                })
    
    # Add general recommendations
    recommendations.extend([
        {
            "title": "Daily Wellness Check",
            "description": "Track your mood and well-being with a quick daily assessment.",
            "action": "Take Assessment",
            "priority": "normal",
            "icon": "fas fa-clipboard-check"
        },
        {
            "title": "Join Community Discussions",
            "description": "Connect with others in our supportive community forum.",
            "action": "Visit Forum",
            "priority": "normal",
            "icon": "fas fa-users"
        }
    ])
    
    return recommendations[:5]  # Return top 5 recommendations
