from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from database import get_db
from models import User, ScreeningResult, SeverityLevel
from schemas import ScreeningSubmission, ScreeningResult as ScreeningResultSchema
from auth import get_current_active_user
import json

router = APIRouter()

from pydantic import BaseModel
from typing import Optional, Any

class GenericScreeningSubmission(BaseModel):
    screening_type: str
    score: int
    severity_level: str
    responses: Dict[str, Any] = {}
    recommendations: List[str] = []
    next_steps: str = ""

@router.post("/submit")
async def submit_screening(
    submission: GenericScreeningSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generic screening submission endpoint"""
    
    # Map severity level string to enum
    severity_mapping = {
        "minimal": SeverityLevel.MINIMAL,
        "mild": SeverityLevel.MILD,
        "moderate": SeverityLevel.MODERATE,
        "moderately_severe": SeverityLevel.MODERATELY_SEVERE,
        "severe": SeverityLevel.SEVERE
    }
    
    severity = severity_mapping.get(submission.severity_level.lower(), SeverityLevel.MINIMAL)
    
    # Create screening result
    screening_result = ScreeningResult(
        user_id=current_user.id,
        screening_type=submission.screening_type,
        score=submission.score,
        severity_level=severity,
        responses=submission.responses
    )
    
    db.add(screening_result)
    db.commit()
    db.refresh(screening_result)
    
    return {
        "id": screening_result.id,
        "message": "Screening results saved successfully",
        "screening_type": screening_result.screening_type,
        "score": screening_result.score,
        "severity_level": screening_result.severity_level.value,
        "recommendations": submission.recommendations,
        "next_steps": submission.next_steps,
        "created_at": screening_result.created_at
    }

# PHQ-9 Depression Screening Questions
PHQ9_QUESTIONS = [
    {
        "id": 1,
        "question": "Little interest or pleasure in doing things",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 2,
        "question": "Feeling down, depressed, or hopeless",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 3,
        "question": "Trouble falling or staying asleep, or sleeping too much",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 4,
        "question": "Feeling tired or having little energy",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 5,
        "question": "Poor appetite or overeating",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 6,
        "question": "Feeling bad about yourself or that you are a failure or have let yourself or your family down",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 7,
        "question": "Trouble concentrating on things, such as reading the newspaper or watching television",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 8,
        "question": "Moving or speaking so slowly that other people could have noticed, or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 9,
        "question": "Thoughts that you would be better off dead, or of hurting yourself in some way",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    }
]

# GAD-7 Anxiety Screening Questions
GAD7_QUESTIONS = [
    {
        "id": 1,
        "question": "Feeling nervous, anxious, or on edge",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 2,
        "question": "Not being able to stop or control worrying",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 3,
        "question": "Worrying too much about different things",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 4,
        "question": "Trouble relaxing",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 5,
        "question": "Being so restless that it is hard to sit still",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 6,
        "question": "Becoming easily annoyed or irritable",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 7,
        "question": "Feeling afraid, as if something awful might happen",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    }
]

def calculate_phq9_score(responses: List[Dict]) -> tuple:
    total_score = sum(response["response"] for response in responses)
    
    if total_score <= 4:
        severity = SeverityLevel.MINIMAL
        recommendations = "Your responses suggest minimal depression symptoms. Continue with healthy lifestyle practices and self-care."
    elif total_score <= 9:
        severity = SeverityLevel.MILD
        recommendations = "Your responses suggest mild depression symptoms. Consider speaking with a counselor and practicing stress management techniques."
    elif total_score <= 14:
        severity = SeverityLevel.MODERATE
        recommendations = "Your responses suggest moderate depression symptoms. We recommend scheduling an appointment with a mental health professional."
    elif total_score <= 19:
        severity = SeverityLevel.MODERATELY_SEVERE
        recommendations = "Your responses suggest moderately severe depression symptoms. Please consider seeking professional help soon."
    else:
        severity = SeverityLevel.SEVERE
        recommendations = "Your responses suggest severe depression symptoms. Please seek immediate professional help. Contact our emergency support or visit a mental health professional."
    
    return total_score, severity, recommendations

def calculate_gad7_score(responses: List[Dict]) -> tuple:
    total_score = sum(response["response"] for response in responses)
    
    if total_score <= 4:
        severity = SeverityLevel.MINIMAL
        recommendations = "Your responses suggest minimal anxiety symptoms. Continue with healthy lifestyle practices and relaxation techniques."
    elif total_score <= 9:
        severity = SeverityLevel.MILD
        recommendations = "Your responses suggest mild anxiety symptoms. Consider practicing relaxation techniques and speaking with a counselor if symptoms persist."
    elif total_score <= 14:
        severity = SeverityLevel.MODERATE
        recommendations = "Your responses suggest moderate anxiety symptoms. We recommend scheduling an appointment with a mental health professional and learning anxiety management techniques."
    else:
        severity = SeverityLevel.SEVERE
        recommendations = "Your responses suggest severe anxiety symptoms. Please seek immediate professional help. Contact our emergency support or visit a mental health professional."
    
    return total_score, severity, recommendations

@router.get("/phq9/questions")
async def get_phq9_questions():
    return {
        "title": "PHQ-9 Depression Screening",
        "description": "Over the last 2 weeks, how often have you been bothered by any of the following problems?",
        "questions": PHQ9_QUESTIONS
    }

@router.get("/gad7/questions")
async def get_gad7_questions():
    return {
        "title": "GAD-7 Anxiety Screening",
        "description": "Over the last 2 weeks, how often have you been bothered by any of the following problems?",
        "questions": GAD7_QUESTIONS
    }

@router.post("/phq9/submit", response_model=ScreeningResultSchema)
async def submit_phq9_screening(
    submission: ScreeningSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    total_score, severity, recommendations = calculate_phq9_score(submission.responses)
    
    # Save screening result
    db_result = ScreeningResult(
        user_id=current_user.id,
        screening_type="phq9",
        responses=json.dumps([r.dict() for r in submission.responses]),
        total_score=total_score,
        severity_level=severity,
        recommendations=recommendations
    )
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return {
        "total_score": total_score,
        "severity_level": severity.value,
        "recommendations": recommendations,
        "next_steps": get_next_steps(severity.value, "phq9")
    }

@router.post("/gad7/submit", response_model=ScreeningResultSchema)
async def submit_gad7_screening(
    submission: ScreeningSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    total_score, severity, recommendations = calculate_gad7_score(submission.responses)
    
    # Save screening result
    db_result = ScreeningResult(
        user_id=current_user.id,
        screening_type="gad7",
        responses=json.dumps([r.dict() for r in submission.responses]),
        total_score=total_score,
        severity_level=severity,
        recommendations=recommendations
    )
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return {
        "total_score": total_score,
        "severity_level": severity.value,
        "recommendations": recommendations,
        "next_steps": get_next_steps(severity.value, "gad7")
    }

@router.post("/wellness/submit")
async def submit_wellness_screening(
    submission: ScreeningSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    total_score, severity, recommendations = calculate_wellness_score(submission.responses)
    
    # Save screening result
    db_result = ScreeningResult(
        user_id=current_user.id,
        screening_type="wellness",
        responses=json.dumps([r.dict() for r in submission.responses]),
        total_score=total_score,
        severity_level=SeverityLevel.MINIMAL,  # Wellness doesn't use standard severity levels
        recommendations=recommendations
    )
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return {
        "total_score": total_score,
        "severity_level": severity,
        "recommendations": recommendations,
        "next_steps": get_next_steps(severity, "wellness")
    }

def get_next_steps(severity: str, screening_type: str) -> str:
    if screening_type == "phq9":
        if severity == "minimal":
            return "Maintain your current wellness routine and consider preventive mental health practices."
        elif severity == "mild":
            return "Schedule a consultation with a mental health professional to discuss your symptoms and develop coping strategies."
        elif severity == "moderate":
            return "Book an appointment with a therapist or counselor. Consider therapy, lifestyle changes, and possibly medication evaluation."
        elif severity == "moderately_severe":
            return "Seek immediate professional help. Consider therapy, medication evaluation, and building a strong support network."
        elif severity == "severe":
            return "Contact a mental health professional immediately. If you have thoughts of self-harm, please call emergency services or a crisis hotline."
    elif screening_type == "gad7":
        if severity == "minimal":
            return "Maintain healthy coping strategies and continue regular self-care routines."
        elif severity == "mild":
            return "Practice stress reduction techniques like mindfulness, deep breathing, or regular exercise. Consider counseling if symptoms worsen."
        elif severity == "moderate":
            return "Schedule an appointment with a therapist to learn anxiety management techniques and develop a treatment plan."
        elif severity == "severe":
            return "Seek immediate professional help. Consider therapy, medication evaluation, and crisis support if needed."
    elif screening_type == "wellness":
        if severity == "Excellent":
            return "Continue your current wellness practices and consider sharing your strategies with others."
        elif severity == "Good":
            return "Maintain your current routine and consider adding new wellness activities to further improve your mental health."
        elif severity == "Fair":
            return "Focus on improving sleep, exercise, and stress management. Consider speaking with a counselor for additional support."
        else:
            return "Schedule an appointment with a healthcare provider or mental health professional to discuss your concerns and develop a wellness plan."
    
    return "Consider speaking with a mental health professional for personalized guidance."

@router.get("/my-results", response_model=List[ScreeningResultSchema])
async def get_my_screening_results(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    results = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).order_by(ScreeningResult.created_at.desc()).all()
    
    return results

@router.get("/results/{result_id}", response_model=ScreeningResultSchema)
async def get_screening_result(
    result_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = db.query(ScreeningResult).filter(
        ScreeningResult.id == result_id,
        ScreeningResult.user_id == current_user.id
    ).first()
    
    if not result:
        raise HTTPException(status_code=404, detail="Screening result not found")
    
    return result

@router.get("/wellness/questions")
async def wellness_check_questions():
    return {
        "title": "Daily Wellness Check",
        "description": "A quick check-in to assess your current mood and well-being. This helps track your mental health over time.",
        "questions": [
            {
                "question": "How would you rate your overall mood today?",
                "options": ["Very positive", "Somewhat positive", "Neutral", "Somewhat negative", "Very negative"]
            },
            {
                "question": "How would you rate your stress level today?",
                "options": ["Very low", "Low", "Moderate", "High", "Very high"]
            },
            {
                "question": "How well did you sleep last night?",
                "options": ["Excellent", "Good", "Fair", "Poor", "Very poor"]
            },
            {
                "question": "How confident do you feel about handling today's challenges?",
                "options": ["Very confident", "Confident", "Somewhat confident", "Not very confident", "Not confident at all"]
            }
        ]
    }

def calculate_wellness_score(responses: List[Dict]) -> tuple:
    total_score = sum(response["response"] for response in responses)
    avg_score = total_score / len(responses)
    
    if avg_score <= 1.5:
        severity = "Excellent"
        recommendations = "You're doing great! Keep up the positive habits and continue taking care of your mental health."
    elif avg_score <= 2.5:
        severity = "Good"
        recommendations = "Your wellness is generally good. Consider maintaining your current self-care routine and addressing any specific concerns."
    elif avg_score <= 3.5:
        severity = "Fair"
        recommendations = "Your wellness could use some attention. Consider implementing stress reduction techniques and reaching out for support if needed."
    else:
        severity = "Needs Attention"
        recommendations = "Your wellness indicators suggest you may benefit from additional support. Consider speaking with a healthcare provider or counselor."
    
    return total_score, severity, recommendations
