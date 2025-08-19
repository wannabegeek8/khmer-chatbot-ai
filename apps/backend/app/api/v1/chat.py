"""
Chat API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid
import time
from pydantic import BaseModel

from app.core.database import get_db
from app.core.database import Message, ChatSession, User
from app.middleware.auth import get_current_user
from app.services.llm_provider import LLMProvider
from app.services.cost_calculator import CostCalculator
from app.observability.metrics import chat_requests_total, chat_response_time

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[int] = None
    language: str = "km"
    provider: str = "openai"
    model: Optional[str] = None

class ChatResponse(BaseModel):
    id: int
    content: str
    role: str
    provider: str
    model: str
    tokens_used: int
    cost_usd: float
    response_time_ms: int
    created_at: str

class ChatSessionResponse(BaseModel):
    id: int
    session_name: str
    language: str
    created_at: str
    message_count: int

@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a message and get AI response"""
    start_time = time.time()
    
    try:
        # Create or get chat session
        if not request.session_id:
            session = ChatSession(
                user_id=current_user.id,
                session_name=f"Chat {uuid.uuid4().hex[:8]}",
                language=request.language
            )
            db.add(session)
            await db.commit()
            await db.refresh(session)
            session_id = session.id
        else:
            session_id = request.session_id
        
        # Initialize LLM provider
        llm = LLMProvider(provider=request.provider)
        
        # Get AI response
        response = await llm.generate_response(
            message=request.message,
            language=request.language,
            model=request.model
        )
        
        # Calculate cost
        cost_calculator = CostCalculator()
        cost_usd = cost_calculator.calculate_cost(
            provider=request.provider,
            model=response["model"],
            tokens=response["tokens_used"]
        )
        
        # Save message to database
        message = Message(
            session_id=session_id,
            user_id=current_user.id,
            content=response["content"],
            role="assistant",
            provider=request.provider,
            model=response["model"],
            tokens_used=response["tokens_used"],
            cost_usd=cost_usd,
            response_time_ms=int((time.time() - start_time) * 1000)
        )
        
        user_message = Message(
            session_id=session_id,
            user_id=current_user.id,
            content=request.message,
            role="user",
            provider=request.provider,
            model=response["model"],
            tokens_used=0,
            cost_usd=0.0,
            response_time_ms=0
        )
        
        db.add(user_message)
        db.add(message)
        await db.commit()
        await db.refresh(message)
        
        # Update metrics
        chat_requests_total.labels(
            provider=request.provider,
            model=response["model"],
            status="success"
        ).inc()
        
        chat_response_time.labels(
            provider=request.provider,
            model=response["model"]
        ).observe(time.time() - start_time)
        
        return ChatResponse(
            id=message.id,
            content=message.content,
            role=message.role,
            provider=message.provider,
            model=message.model,
            tokens_used=message.tokens_used,
            cost_usd=message.cost_usd,
            response_time_ms=message.response_time_ms,
            created_at=message.created_at.isoformat()
        )
        
    except Exception as e:
        chat_requests_total.labels(
            provider=request.provider,
            model=request.model or "unknown",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's chat sessions"""
    result = await db.execute(
        """
        SELECT cs.id, cs.session_name, cs.language, cs.created_at,
               COUNT(m.id) as message_count
        FROM chat_sessions cs
        LEFT JOIN messages m ON cs.id = m.session_id
        WHERE cs.user_id = :user_id AND cs.is_active = true
        GROUP BY cs.id, cs.session_name, cs.language, cs.created_at
        ORDER BY cs.created_at DESC
        """,
        {"user_id": current_user.id}
    )
    
    sessions = result.fetchall()
    return [
        ChatSessionResponse(
            id=session.id,
            session_name=session.session_name,
            language=session.language,
            created_at=session.created_at.isoformat(),
            message_count=session.message_count
        )
        for session in sessions
    ]

@router.get("/sessions/{session_id}/messages", response_model=List[ChatResponse])
async def get_session_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get messages for a specific session"""
    result = await db.execute(
        """
        SELECT * FROM messages 
        WHERE session_id = :session_id AND user_id = :user_id
        ORDER BY created_at ASC
        """,
        {"session_id": session_id, "user_id": current_user.id}
    )
    
    messages = result.fetchall()
    return [
        ChatResponse(
            id=message.id,
            content=message.content,
            role=message.role,
            provider=message.provider,
            model=message.model,
            tokens_used=message.tokens_used,
            cost_usd=message.cost_usd,
            response_time_ms=message.response_time_ms,
            created_at=message.created_at.isoformat()
        )
        for message in messages
    ]

@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a chat session"""
    result = await db.execute(
        """
        UPDATE chat_sessions 
        SET is_active = false 
        WHERE id = :session_id AND user_id = :user_id
        """,
        {"session_id": session_id, "user_id": current_user.id}
    )
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"message": "Session deleted successfully"}
