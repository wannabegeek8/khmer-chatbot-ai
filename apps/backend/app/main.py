"""
Khmer AI Chatbot - FastAPI Backend with AI Integration
Production-ready API with OpenAI and Gemini support
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import time
import uuid
import os
import asyncio
from dotenv import load_dotenv
import logging

# Get the directory of the current script
script_dir = os.path.dirname(__file__)
# Construct the path to the .env file relative to the script's location
dotenv_path = os.path.abspath(os.path.join(script_dir, "..", ".env"))
print(f"=== ENV LOADING DEBUG ===")
print(f"Script dir: {script_dir}")
print(f"Dotenv path: {dotenv_path}")
print(f".env file exists: {os.path.exists(dotenv_path)}")
# Load environment variables from the specified .env file
load_result = load_dotenv(dotenv_path=dotenv_path)
print(f"Load dotenv result: {load_result}")
print(f"OPENAI_API_KEY loaded: {bool(os.getenv('OPENAI_API_KEY'))}")
print(f"=== END ENV DEBUG ===")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Import our services
from .services.llm_provider import LLMProvider
from .services.speech_service import SpeechService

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

class TranscriptionResponse(BaseModel):
    text: str
    language: str
    confidence: Optional[float] = None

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
        logging.info(f"=== CHAT REQUEST RECEIVED ===")
        logging.info(f"Message: '{request.message}'")
        logging.info(f"Provider: {request.provider}")
        logging.info(f"Language: {request.language}")
        logging.info(f"Model: {request.model}")
        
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
        logging.error(f"/chat/message failed: {e}")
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

@app.post("/api/v1/speech/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    audio: UploadFile = File(...),
    language: str = "km"
):
    """Transcribe audio to text using Google Speech-to-Text"""
    try:
        logging.info(f"=== SPEECH TRANSCRIPTION REQUEST ===")
        logging.info(f"File: {audio.filename}")
        logging.info(f"Content type: {audio.content_type}")
        logging.info(f"Language: {language}")
        
        # Read audio file
        audio_data = await audio.read()
        
        # Map language codes
        language_code_map = {
            "km": "km-KH",  # Khmer (Cambodia)
            "en": "en-US",  # English (US)
        }
        language_code = language_code_map.get(language, "km-KH")
        
        # Initialize speech service
        speech_service = SpeechService()
        
        # Transcribe audio
        transcribed_text = await speech_service.transcribe_audio(
            audio_data, language_code
        )
        
        if not transcribed_text:
            raise HTTPException(
                status_code=422, 
                detail="Could not transcribe audio. Please ensure clear speech."
            )
        
        return TranscriptionResponse(
            text=transcribed_text,
            language=language,
            confidence=0.9  # Google API doesn't return confidence in basic tier
        )
        
    except Exception as e:
        logging.error(f"/speech/transcribe failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(
        "main:app",
        host="localhost",
        port=port,
        reload=True if os.getenv("DEBUG") else False
    )
