from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import User, ChatSession
from schemas import ChatSessionResponse
from auth import get_current_active_user
from ai_service import ai_service
from pydantic import BaseModel
import json
import uuid
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.post("/start-session")
async def start_chat_session(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Create new chat session
    session_id = str(uuid.uuid4())
    
    db_session = ChatSession(
        user_id=current_user.id,
        session_id=session_id,
        messages=json.dumps([{
            "message": "Hello! I'm here to provide mental health support and guidance. How are you feeling today?",
            "is_user": False,
            "timestamp": datetime.now().isoformat()
        }]),
        is_active=True
    )
    
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    
    return {"session_id": session_id, "message": "Chat session started successfully"}

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(ChatSession.created_at.desc()).all()
    
    # Parse messages from JSON
    for session in sessions:
        if session.messages:
            session.messages = json.loads(session.messages)
        else:
            session.messages = []
    
    return sessions

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Parse messages from JSON
    if session.messages:
        session.messages = json.loads(session.messages)
    else:
        session.messages = []
    
    return session

class MessageRequest(BaseModel):
    message: str
    provider: Optional[str] = None  # Allow specifying AI provider

class AIStatusResponse(BaseModel):
    available_providers: List[str]
    default_provider: Optional[str]
    total_providers: int

@router.post("/sessions/{session_id}/message")
async def send_message(
    session_id: str,
    request: MessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Parse existing messages
    messages = json.loads(session.messages) if session.messages else []
    
    # Add user message
    user_message = {
        "message": request.message,
        "is_user": True,
        "timestamp": datetime.now().isoformat()
    }
    messages.append(user_message)
    
    # Generate AI response using the AI service
    try:
        # Get conversation history for context (last 10 messages)
        conversation_history = messages[-10:] if len(messages) > 10 else messages
        
        # Generate AI response
        ai_response = await ai_service.generate_response(
            message=request.message,
            conversation_history=conversation_history,
            provider_name=request.provider
        )
        
        ai_message = {
            "message": ai_response.content,
            "is_user": False,
            "timestamp": datetime.now().isoformat(),
            "provider": ai_response.provider,
            "model": ai_response.model
        }
        
        # Log AI usage for monitoring
        logger.info(f"AI response generated - Provider: {ai_response.provider}, Model: {ai_response.model}")
        if ai_response.error:
            logger.warning(f"AI response had error: {ai_response.error}")
            
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        # Fallback to simple response
        ai_message = {
            "message": "I'm sorry, I'm experiencing technical difficulties right now. Please try again in a moment, or consider reaching out to one of our counselors if you need immediate support.",
            "is_user": False,
            "timestamp": datetime.now().isoformat(),
            "provider": "fallback",
            "model": "error-fallback"
        }
    
    messages.append(ai_message)
    
    # Update session
    session.messages = json.dumps(messages)
    db.commit()
    
    return {"user_message": user_message, "ai_response": ai_message}

@router.get("/ai-status", response_model=AIStatusResponse)
async def get_ai_status(
    current_user: User = Depends(get_current_active_user)
):
    """Get AI service status and available providers"""
    return AIStatusResponse(
        available_providers=list(ai_service.providers.keys()),
        default_provider=ai_service.default_provider,
        total_providers=len(ai_service.providers)
    )

@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a specific chat session"""
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    db.delete(session)
    db.commit()
    
    return {"message": "Chat session deleted successfully"}

@router.delete("/sessions")
async def delete_all_chat_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete all chat sessions for the current user"""
    deleted_count = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).delete()
    
    db.commit()
    
    return {"message": f"Deleted {deleted_count} chat sessions successfully"}


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Process the message and send response
            # This is where you'd integrate with your AI system
            response = f"AI Response to: {data}"
            await manager.send_personal_message(response, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
