"""
Tests for the LLM Provider service
"""

import pytest
from unittest.mock import patch, AsyncMock
import httpx

from app.services.llm_provider import LLMProvider

@pytest.mark.asyncio
async def test_mock_provider():
    """Test mock provider responses"""
    provider = LLMProvider(provider="mock")
    
    response = await provider.generate_response("Hello", "en")
    
    assert "content" in response
    assert "model" in response
    assert "tokens_used" in response
    assert response["model"] == "mock-model"
    assert isinstance(response["content"], str)
    assert len(response["content"]) > 0

@pytest.mark.asyncio
async def test_mock_provider_khmer():
    """Test mock provider with Khmer language"""
    provider = LLMProvider(provider="mock")
    
    response = await provider.generate_response("សួស្តី", "km")
    
    assert "content" in response
    assert response["model"] == "mock-model"
    # Should return Khmer text
    assert any(ord(char) > 127 for char in response["content"])

@pytest.mark.asyncio
@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('httpx.AsyncClient.post')
async def test_openai_provider_success(mock_post):
    """Test OpenAI provider with successful response"""
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{
            "message": {"content": "Hello! How can I help you?"}
        }],
        "usage": {"total_tokens": 25}
    }
    mock_post.return_value = mock_response
    
    provider = LLMProvider(provider="openai")
    response = await provider.generate_response("Hello", "en")
    
    assert response["content"] == "Hello! How can I help you?"
    assert response["model"] == "gpt-3.5-turbo"
    assert response["tokens_used"] == 25

@pytest.mark.asyncio
@patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'})
@patch('httpx.AsyncClient.post')
async def test_gemini_provider_success(mock_post):
    """Test Gemini provider with successful response"""
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "candidates": [{
            "content": {"parts": [{"text": "Hello! How can I assist you?"}]}
        }],
        "usageMetadata": {"totalTokenCount": 20}
    }
    mock_post.return_value = mock_response
    
    provider = LLMProvider(provider="gemini")
    response = await provider.generate_response("Hello", "en")
    
    assert response["content"] == "Hello! How can I assist you?"
    assert response["model"] == "gemini-pro"
    assert response["tokens_used"] == 20

@pytest.mark.asyncio
@patch.dict('os.environ', {}, clear=True)
async def test_openai_provider_no_api_key():
    """Test OpenAI provider without API key falls back to mock"""
    provider = LLMProvider(provider="openai")
    response = await provider.generate_response("Hello", "en")
    
    # Should fallback to mock
    assert response["model"] == "mock-model"

@pytest.mark.asyncio
@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('httpx.AsyncClient.post')
async def test_openai_provider_api_error(mock_post):
    """Test OpenAI provider with API error"""
    mock_response = AsyncMock()
    mock_response.status_code = 500
    mock_post.return_value = mock_response
    
    provider = LLMProvider(provider="openai")
    response = await provider.generate_response("Hello", "en")
    
    # Should fallback to mock
    assert response["model"] == "mock-model"

@pytest.mark.asyncio
async def test_invalid_provider():
    """Test invalid provider falls back to mock"""
    provider = LLMProvider(provider="invalid")
    response = await provider.generate_response("Hello", "en")
    
    assert response["model"] == "mock-model"
