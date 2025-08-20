"""
Tests for the main FastAPI application
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import json

from app.main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert data["version"] == "1.0.0"
    assert "providers" in data

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert data["version"] == "1.0.0"

@patch('app.services.llm_provider.LLMProvider.generate_response')
async def test_chat_message_mock_provider(mock_generate):
    """Test chat message with mock provider"""
    mock_generate.return_value = {
        "content": "Hello! How can I help you?",
        "model": "mock-model",
        "tokens_used": 10
    }
    
    response = client.post("/api/v1/chat/message", json={
        "message": "Hello",
        "provider": "mock",
        "language": "en"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["content"] == "Hello! How can I help you?"
    assert data["role"] == "assistant"
    assert data["provider"] == "mock"
    assert data["model"] == "mock-model"
    assert data["tokens_used"] == 10
    assert "response_time_ms" in data

@patch('app.services.llm_provider.LLMProvider.generate_response')
async def test_chat_message_khmer(mock_generate):
    """Test chat message in Khmer"""
    mock_generate.return_value = {
        "content": "សួស្តី! ខ្ញុំអាចជួយអ្នកបានយ៉ាងដូចម្តេច?",
        "model": "mock-model",
        "tokens_used": 15
    }
    
    response = client.post("/api/v1/chat/message", json={
        "message": "សួស្តី",
        "provider": "mock",
        "language": "km"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "សួស្តី! ខ្ញុំអាចជួយអ្នកបានយ៉ាងដូចម្តេច?"

def test_chat_message_missing_message():
    """Test chat message with missing message field"""
    response = client.post("/api/v1/chat/message", json={
        "provider": "mock",
        "language": "en"
    })
    
    assert response.status_code == 422  # Validation error

def test_get_sessions():
    """Test get sessions endpoint"""
    response = client.get("/api/v1/chat/sessions")
    assert response.status_code == 200
    assert response.json() == []

def test_get_session_messages():
    """Test get session messages endpoint"""
    response = client.get("/api/v1/chat/sessions/test-session/messages")
    assert response.status_code == 200
    assert response.json() == []

def test_delete_session():
    """Test delete session endpoint"""
    response = client.delete("/api/v1/chat/sessions/test-session")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Session deleted successfully"

@patch('app.services.llm_provider.LLMProvider.generate_response')
async def test_chat_message_error_handling(mock_generate):
    """Test error handling in chat message"""
    mock_generate.side_effect = Exception("API Error")
    
    response = client.post("/api/v1/chat/message", json={
        "message": "Hello",
        "provider": "openai",
        "language": "en"
    })
    
    assert response.status_code == 500
    data = response.json()
    assert "detail" in data
