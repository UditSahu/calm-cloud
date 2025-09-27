from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from database import get_db
from models import User, JournalEntry, MoodEntry, GratitudeEntry
from schemas import JournalEntryCreate, JournalEntryResponse, MoodEntryCreate, MoodEntryResponse, GratitudeEntryCreate, GratitudeEntryResponse
from auth import get_current_active_user
from pydantic import BaseModel
import json

router = APIRouter()

class JournalStats(BaseModel):
    total_entries: int
    current_streak: int
    average_mood: Optional[float]
    last_entry_date: Optional[str]

class MoodCheckRequest(BaseModel):
    mood_rating: int
    note: Optional[str] = None

class GratitudeRequest(BaseModel):
    gratitude_items: List[str]

@router.post("/entries", response_model=JournalEntryResponse)
async def create_journal_entry(
    entry: JournalEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new journal entry"""
    db_entry = JournalEntry(
        user_id=current_user.id,
        title=entry.title,
        content=entry.content,
        mood_rating=entry.mood_rating,
        tags=json.dumps(entry.tags) if entry.tags else None,
        is_private=entry.is_private
    )
    
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Parse tags back to list for response
    if db_entry.tags:
        db_entry.tags = json.loads(db_entry.tags)
    else:
        db_entry.tags = []
    
    return db_entry

@router.get("/entries", response_model=List[JournalEntryResponse])
async def get_journal_entries(
    skip: int = 0,
    limit: int = 50,
    mood_filter: Optional[int] = None,
    date_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user's journal entries with optional filters"""
    query = db.query(JournalEntry).filter(JournalEntry.user_id == current_user.id)
    
    # Apply mood filter
    if mood_filter:
        query = query.filter(JournalEntry.mood_rating == mood_filter)
    
    # Apply date filter
    if date_filter:
        today = date.today()
        if date_filter == "week":
            from datetime import timedelta
            week_ago = today - timedelta(days=7)
            query = query.filter(JournalEntry.created_at >= week_ago)
        elif date_filter == "month":
            from datetime import timedelta
            month_ago = today - timedelta(days=30)
            query = query.filter(JournalEntry.created_at >= month_ago)
        elif date_filter == "year":
            from datetime import timedelta
            year_ago = today - timedelta(days=365)
            query = query.filter(JournalEntry.created_at >= year_ago)
    
    entries = query.order_by(JournalEntry.created_at.desc()).offset(skip).limit(limit).all()
    
    # Parse tags for each entry
    for entry in entries:
        if entry.tags:
            entry.tags = json.loads(entry.tags)
        else:
            entry.tags = []
    
    return entries

@router.get("/entries/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific journal entry"""
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Parse tags
    if entry.tags:
        entry.tags = json.loads(entry.tags)
    else:
        entry.tags = []
    
    return entry

@router.put("/entries/{entry_id}", response_model=JournalEntryResponse)
async def update_journal_entry(
    entry_id: int,
    entry_update: JournalEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a journal entry"""
    db_entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not db_entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Update fields
    db_entry.title = entry_update.title
    db_entry.content = entry_update.content
    db_entry.mood_rating = entry_update.mood_rating
    db_entry.tags = json.dumps(entry_update.tags) if entry_update.tags else None
    db_entry.is_private = entry_update.is_private
    db_entry.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_entry)
    
    # Parse tags for response
    if db_entry.tags:
        db_entry.tags = json.loads(db_entry.tags)
    else:
        db_entry.tags = []
    
    return db_entry

@router.delete("/entries/{entry_id}")
async def delete_journal_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a journal entry"""
    db_entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not db_entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    db.delete(db_entry)
    db.commit()
    
    return {"message": "Journal entry deleted successfully"}

@router.post("/mood-check", response_model=MoodEntryResponse)
async def create_mood_check(
    mood_data: MoodCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record a quick mood check"""
    db_mood = MoodEntry(
        user_id=current_user.id,
        mood_rating=mood_data.mood_rating,
        note=mood_data.note
    )
    
    db.add(db_mood)
    db.commit()
    db.refresh(db_mood)
    
    return db_mood

@router.post("/gratitude", response_model=GratitudeEntryResponse)
async def create_gratitude_entry(
    gratitude_data: GratitudeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record gratitude practice"""
    db_gratitude = GratitudeEntry(
        user_id=current_user.id,
        gratitude_items=json.dumps(gratitude_data.gratitude_items)
    )
    
    db.add(db_gratitude)
    db.commit()
    db.refresh(db_gratitude)
    
    # Parse items for response
    db_gratitude.gratitude_items = json.loads(db_gratitude.gratitude_items)
    
    return db_gratitude

@router.get("/stats", response_model=JournalStats)
async def get_journal_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user's journaling statistics"""
    from sqlalchemy import func
    from datetime import timedelta
    
    # Total entries
    total_entries = db.query(JournalEntry).filter(JournalEntry.user_id == current_user.id).count()
    
    # Average mood
    avg_mood_result = db.query(func.avg(JournalEntry.mood_rating)).filter(
        JournalEntry.user_id == current_user.id,
        JournalEntry.mood_rating.isnot(None)
    ).scalar()
    
    average_mood = round(avg_mood_result, 1) if avg_mood_result else None
    
    # Last entry date
    last_entry = db.query(JournalEntry).filter(
        JournalEntry.user_id == current_user.id
    ).order_by(JournalEntry.created_at.desc()).first()
    
    last_entry_date = last_entry.created_at.strftime("%Y-%m-%d") if last_entry else None
    
    # Calculate streak (consecutive days with entries)
    current_streak = 0
    if last_entry:
        current_date = date.today()
        streak_date = current_date
        
        while True:
            # Check if there's an entry for this date
            entry_exists = db.query(JournalEntry).filter(
                JournalEntry.user_id == current_user.id,
                func.date(JournalEntry.created_at) == streak_date
            ).first()
            
            if entry_exists:
                current_streak += 1
                streak_date -= timedelta(days=1)
            else:
                break
            
            # Prevent infinite loop
            if current_streak > 365:
                break
    
    return JournalStats(
        total_entries=total_entries,
        current_streak=current_streak,
        average_mood=average_mood,
        last_entry_date=last_entry_date
    )

@router.get("/mood-history")
async def get_mood_history(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get mood history for insights/charts"""
    from datetime import timedelta
    from sqlalchemy import func
    
    start_date = date.today() - timedelta(days=days)
    
    # Get mood entries from journal entries
    journal_moods = db.query(
        func.date(JournalEntry.created_at).label('date'),
        func.avg(JournalEntry.mood_rating).label('avg_mood')
    ).filter(
        JournalEntry.user_id == current_user.id,
        JournalEntry.mood_rating.isnot(None),
        JournalEntry.created_at >= start_date
    ).group_by(func.date(JournalEntry.created_at)).all()
    
    # Get standalone mood checks
    mood_checks = db.query(
        func.date(MoodEntry.created_at).label('date'),
        func.avg(MoodEntry.mood_rating).label('avg_mood')
    ).filter(
        MoodEntry.user_id == current_user.id,
        MoodEntry.created_at >= start_date
    ).group_by(func.date(MoodEntry.created_at)).all()
    
    # Combine and format data
    mood_data = {}
    
    for entry in journal_moods:
        mood_data[str(entry.date)] = round(entry.avg_mood, 1)
    
    for entry in mood_checks:
        date_str = str(entry.date)
        if date_str in mood_data:
            # Average with existing journal mood
            mood_data[date_str] = round((mood_data[date_str] + entry.avg_mood) / 2, 1)
        else:
            mood_data[date_str] = round(entry.avg_mood, 1)
    
    return {"mood_history": mood_data}

@router.get("/reflection-prompts")
async def get_reflection_prompts():
    """Get random reflection prompts for journaling"""
    prompts = [
        "What are three things that made you smile today?",
        "Describe a challenge you overcame recently and how it made you feel.",
        "What is something you're looking forward to this week?",
        "Write about a person who has positively influenced your life.",
        "What is one thing you learned about yourself today?",
        "Describe your ideal day. What would you do and how would you feel?",
        "What are you most grateful for right now and why?",
        "Write about a goal you're working towards and your progress.",
        "What is something that always makes you feel better when you're down?",
        "Describe a moment when you felt truly proud of yourself.",
        "What advice would you give to your younger self?",
        "Write about something new you'd like to try and why it interests you.",
        "What are three words that describe how you're feeling right now?",
        "Describe a place that makes you feel peaceful and calm.",
        "What is something you've been putting off that you'd like to accomplish?"
    ]
    
    import random
    selected_prompts = random.sample(prompts, min(3, len(prompts)))
    
    return {"prompts": selected_prompts}
