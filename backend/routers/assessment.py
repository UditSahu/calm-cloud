from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from database import get_db
from models import User, Resource, ResourceType
from auth import get_current_active_user

router = APIRouter()

@router.get("/tools")
async def get_assessment_tools():
    """Get available assessment tools"""
    return {
        "tools": [
            {
                "id": "phq9",
                "title": "PHQ-9 Depression Assessment",
                "description": "A 9-question screening tool to assess depression symptoms over the past two weeks.",
                "duration": "5-10 minutes",
                "questions": 9,
                "type": "depression",
                "color": "blue",
                "icon": "fas fa-brain",
                "url": "/screening.html?type=phq9"
            },
            {
                "id": "gad7",
                "title": "GAD-7 Anxiety Assessment",
                "description": "A 7-question screening tool to measure anxiety symptoms and their severity.",
                "duration": "3-5 minutes",
                "questions": 7,
                "type": "anxiety",
                "color": "purple",
                "icon": "fas fa-heart-pulse",
                "url": "/screening.html?type=gad7"
            },
            {
                "id": "wellness",
                "title": "Daily Wellness Check",
                "description": "A quick daily assessment to track your mood, stress levels, and overall well-being.",
                "duration": "2-3 minutes",
                "questions": 4,
                "type": "wellness",
                "color": "green",
                "icon": "fas fa-leaf",
                "url": "/screening.html?type=wellness"
            },
            {
                "id": "stress",
                "title": "Stress Level Assessment",
                "description": "Evaluate your current stress levels and identify potential stressors in your life.",
                "duration": "5-7 minutes",
                "questions": 8,
                "type": "stress",
                "color": "orange",
                "icon": "fas fa-chart-line",
                "url": "/screening.html?type=stress",
                "coming_soon": True
            },
            {
                "id": "sleep",
                "title": "Sleep Quality Assessment",
                "description": "Assess your sleep patterns and identify factors affecting your sleep quality.",
                "duration": "4-6 minutes",
                "questions": 6,
                "type": "sleep",
                "color": "indigo",
                "icon": "fas fa-moon",
                "url": "/screening.html?type=sleep",
                "coming_soon": True
            },
            {
                "id": "social",
                "title": "Social Connection Assessment",
                "description": "Evaluate your social relationships and sense of belonging in your community.",
                "duration": "6-8 minutes",
                "questions": 10,
                "type": "social",
                "color": "pink",
                "icon": "fas fa-users",
                "url": "/screening.html?type=social",
                "coming_soon": True
            }
        ]
    }

@router.get("/process")
async def get_assessment_process():
    """Get information about the assessment process"""
    return {
        "steps": [
            {
                "step": 1,
                "title": "Choose Assessment",
                "description": "Select the assessment tool that best matches your current needs and concerns.",
                "icon": "fas fa-clipboard-list"
            },
            {
                "step": 2,
                "title": "Answer Questions",
                "description": "Respond honestly to each question based on your recent experiences and feelings.",
                "icon": "fas fa-edit"
            },
            {
                "step": 3,
                "title": "Get Results",
                "description": "Receive your personalized results with severity level and tailored recommendations.",
                "icon": "fas fa-chart-bar"
            },
            {
                "step": 4,
                "title": "Take Action",
                "description": "Follow the recommended next steps, which may include professional support or self-care strategies.",
                "icon": "fas fa-arrow-right"
            }
        ]
    }

@router.get("/privacy-features")
async def get_privacy_features():
    """Get privacy and security features information"""
    return {
        "features": [
            {
                "title": "End-to-End Encryption",
                "description": "All your assessment data is encrypted and secure",
                "icon": "fas fa-lock"
            },
            {
                "title": "Anonymous Options",
                "description": "Choose to take assessments anonymously when needed",
                "icon": "fas fa-user-secret"
            },
            {
                "title": "Data Control",
                "description": "You control who can access your assessment results",
                "icon": "fas fa-shield-alt"
            },
            {
                "title": "HIPAA Compliant",
                "description": "We follow strict healthcare privacy regulations",
                "icon": "fas fa-certificate"
            }
        ]
    }

@router.get("/statistics")
async def get_assessment_statistics(
    db: Session = Depends(get_db)
):
    """Get general assessment statistics (anonymized)"""
    
    # In a real implementation, these would be calculated from the database
    # For now, returning mock data that matches the frontend
    return {
        "stats": [
            {
                "number": "10,000+",
                "label": "Assessments Completed",
                "description": "Students have completed mental health screenings"
            },
            {
                "number": "95%",
                "label": "User Satisfaction",
                "description": "Of users find our assessments helpful"
            },
            {
                "number": "24/7",
                "label": "Available Support",
                "description": "Round-the-clock access to resources"
            },
            {
                "number": "100%",
                "label": "Confidential",
                "description": "Your privacy is completely protected"
            }
        ]
    }

@router.get("/emergency-resources")
async def get_emergency_resources():
    """Get emergency support resources"""
    return {
        "resources": [
            {
                "title": "Crisis Hotline",
                "description": "24/7 crisis support and intervention",
                "contact": "988",
                "type": "phone",
                "urgent": True
            },
            {
                "title": "Campus Counseling",
                "description": "Immediate support from campus mental health services",
                "contact": "Contact your campus counseling center",
                "type": "in-person",
                "urgent": True
            },
            {
                "title": "Emergency Services",
                "description": "For immediate medical or psychiatric emergencies",
                "contact": "911",
                "type": "emergency",
                "urgent": True
            },
            {
                "title": "Text Crisis Line",
                "description": "Text-based crisis support when you can't talk",
                "contact": "Text HOME to 741741",
                "type": "text",
                "urgent": False
            }
        ]
    }
