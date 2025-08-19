"""
Database configuration and models
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, JSON
from sqlalchemy.sql import func
from app.core.config import settings

# Database engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
)

# Session factory
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Base class for models
Base = declarative_base()

# Dependency to get database session
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Database models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    firebase_uid = Column(String(255), unique=True, index=True)
    email = Column(String(255), unique=True, index=True)
    display_name = Column(String(255))
    photo_url = Column(String(500))
    tier = Column(String(50), default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    session_name = Column(String(255))
    language = Column(String(10), default="km")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, index=True)
    user_id = Column(Integer, index=True)
    content = Column(Text)
    role = Column(String(20))  # user, assistant, system
    provider = Column(String(50))  # openai, gemini, openrouter
    model = Column(String(100))
    tokens_used = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    response_time_ms = Column(Integer)
    metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class VoiceMessage(Base):
    __tablename__ = "voice_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(Integer, index=True)
    audio_url = Column(String(500))
    transcription = Column(Text)
    transcription_confidence = Column(Float)
    duration_seconds = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ImageMessage(Base):
    __tablename__ = "image_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(Integer, index=True)
    image_url = Column(String(500))
    analysis = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class UsageRecord(Base):
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    provider = Column(String(50))
    model = Column(String(100))
    tokens_used = Column(Integer)
    cost_usd = Column(Float)
    request_type = Column(String(50))  # chat, voice, image
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class RateLimit(Base):
    __tablename__ = "rate_limits"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    endpoint = Column(String(255))
    requests_count = Column(Integer, default=0)
    window_start = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
