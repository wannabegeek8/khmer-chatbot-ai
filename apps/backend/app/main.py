"""
Khmer AI Chatbot - FastAPI Backend with AI Integration
Production-ready API with OpenAI and Gemini support
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
import uuid
import os
import asyncio

# Import our AI provider
from app.services.llm_provider import LLMProvider

# Initialize FastAPI app
app = FastAPI(
    title="Khmer AI Chatbot API",
    description="Production-ready Khmer-first AI chatbot platform with OpenAI & Gemini",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    language: str = "km"
    provider: str = "openai"  # openai, gemini, or mock
    model: Optional[str] = None

class ChatResponse(BaseModel):
    id: str
    content: str
    role: str
    provider: str
    model: str
    tokens_used: int
    response_time_ms: int
    created_at: str

class ChatSessionResponse(BaseModel):
    id: str
    session_name: str
    language: str
    created_at: str
    message_count: int

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "សួស្តី! Welcome to Khmer AI Chatbot API",
        "version": "1.0.0",
        "docs": "/docs",
        "providers": ["openai", "gemini", "mock"]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0"
    }

@app.post("/api/v1/chat/message", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """Send a message and get AI response"""
    start_time = time.time()
    
    try:
        # Initialize AI provider
        llm = LLMProvider(provider=request.provider)
        
        # Generate AI response
        response = await llm.generate_response(
            message=request.message,
            language=request.language,
            model=request.model
        )
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return ChatResponse(
            id=str(uuid.uuid4()),
            content=response["content"],
            role="assistant",
            provider=request.provider,
            model=response["model"],
            tokens_used=response["tokens_used"],
            response_time_ms=response_time_ms,
            created_at=str(time.time())
        )
        
    except Exception as e:
        # Return error response
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/chat/sessions")
async def get_sessions():
    """Get chat sessions"""
    return []

@app.get("/api/v1/chat/sessions/{session_id}/messages")
async def get_session_messages(session_id: str):
    """Get messages for a specific session"""
    return []

@app.delete("/api/v1/chat/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session"""
    return {"message": "Session deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True if os.getenv("DEBUG") else False
    )
