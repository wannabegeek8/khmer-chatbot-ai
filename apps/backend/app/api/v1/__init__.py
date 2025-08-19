"""
API v1 routes
"""

from fastapi import APIRouter
from app.api.v1 import chat, health, auth, voice, image, metrics

api_router = APIRouter()

# Include all route modules
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(voice.router, prefix="/voice", tags=["voice"])
api_router.include_router(image.router, prefix="/image", tags=["image"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
