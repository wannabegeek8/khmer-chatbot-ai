"""
Test suite for chat endpoint functionality.

Tests cover:
- Happy path: successful chat completion
- Rate limiting: requests are throttled appropriately
- Authentication: protected endpoints require valid tokens
- Error handling: proper responses for invalid requests
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestChatEndpoint:
    """Test cases for chat endpoint."""

    def test_chat_happy_path(self):
        """Test successful chat completion."""
        mock_response = {
            "id": "chatcmpl-12345",
            "object": "chat.completion",
            "created": 1234567890,
            "model": "gpt-3.5-turbo",
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "សួស្តី! ខ្ញុំអាចជួយអ្នកយ៉ាងណាដែរ?"  # Hello! How can I help you?
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 15,
                "total_tokens": 25
            }
        }

        with patch('app.services.llm_service.LLMService.chat_completion') as mock_chat:
            mock_chat.return_value = mock_response

            payload = {
                "messages": [
                    {"role": "user", "content": "សួស្តី"}  # Hello
                ],
                "model": "gpt-3.5-turbo",
                "max_tokens": 100
            }

            response = client.post(
                "/v1/chat/completions",
                json=payload,
                headers={"Authorization": "Bearer test-token"}
            )

            assert response.status_code == 200
            data = response.json()
            assert "choices" in data
            assert len(data["choices"]) == 1
            assert "content" in data["choices"][0]["message"]
            assert data["choices"][0]["message"]["content"] is not None

    def test_chat_rate_limiting(self):
        """Test rate limiting functionality."""
        with patch('app.middleware.rate_limit.RateLimitMiddleware.check_rate_limit') as mock_limit:
            mock_limit.return_value = False  # Rate limit exceeded

            payload = {
                "messages": [{"role": "user", "content": "test"}],
                "model": "gpt-3.5-turbo"
            }

            # Make multiple requests to trigger rate limit
            for _ in range(10):
                response = client.post(
                    "/v1/chat/completions",
                    json=payload,
                    headers={"Authorization": "Bearer test-token"}
                )

            # Should receive rate limit error
            assert response.status_code == 429
            assert "rate limit" in response.json()["detail"].lower()

    def test_chat_auth_required(self):
        """Test that authentication is required for chat endpoint."""
        payload = {
            "messages": [{"role": "user", "content": "hello"}],
            "model": "gpt-3.5-turbo"
        }

        # Request without authorization header
        response = client.post("/v1/chat/completions", json=payload)
        assert response.status_code == 401

        # Request with invalid token
        response = client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": "Bearer invalid-token"}
        )
        assert response.status_code == 401

    def test_chat_invalid_payload(self):
        """Test error handling for invalid payload."""
        # Missing required field
        payload = {"model": "gpt-3.5-turbo"}  # Missing messages
        response = client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 422

        # Invalid message format
        payload = {
            "messages": "invalid",  # Should be array
            "model": "gpt-3.5-turbo"
        }
        response = client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 422

    def test_chat_khmer_language_support(self):
        """Test Khmer language support in chat."""
        mock_response = {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "ខ្ញុំអាចនិយាយភាសាខ្មែរបាន"  # I can speak Khmer
                }
            }]
        }

        with patch('app.services.llm_service.LLMService.chat_completion') as mock_chat:
            mock_chat.return_value = mock_response

            payload = {
                "messages": [{"role": "user", "content": "អ្នកនិយាយភាសាខ្មែរបានទេ?"}],  # Can you speak Khmer?
                "model": "gpt-3.5-turbo"
            }

            response = client.post(
                "/v1/chat/completions",
                json=payload,
                headers={"Authorization": "Bearer test-token"}
            )

            assert response.status_code == 200
            data = response.json()
            assert "ខ្មុំ" in data["choices"][0]["message"]["content"]  # Contains Khmer text

    def test_chat_empty_messages(self):
        """Test chat with empty messages array."""
        payload = {
            "messages": [],
            "model": "gpt-3.5-turbo"
        }

        response = client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 422

    @pytest.mark.parametrize("model", ["gpt-3.5-turbo", "gpt-4", "claude-3-sonnet"])
    def test_chat_different_models(self, model):
        """Test chat with different AI models."""
        with patch('app.services.llm_service.LLMService.chat_completion') as mock_chat:
            mock_chat.return_value = {
                "choices": [{"message": {"content": "test response"}}]
            }

            payload = {
                "messages": [{"role": "user", "content": "test"}],
                "model": model
            }

            response = client.post(
                "/v1/chat/completions",
                json=payload,
                headers={"Authorization": "Bearer test-token"}
            )

            assert response.status_code == 200
            mock_chat.assert_called_once()

    def test_chat_token_usage_tracking(self):
        """Test token usage is properly tracked and returned."""
        mock_response = {
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 15,
                "total_tokens": 25
            },
            "choices": [{"message": {"content": "response"}}]
        }

        with patch('app.services.llm_service.LLMService.chat_completion') as mock_chat:
            mock_chat.return_value = mock_response

            payload = {
                "messages": [{"role": "user", "content": "test"}],
                "model": "gpt-3.5-turbo"
            }

            response = client.post(
                "/v1/chat/completions",
                json=payload,
                headers={"Authorization": "Bearer test-token"}
            )

            assert response.status_code == 200
            data = response.json()
            assert "usage" in data
            assert data["usage"]["total_tokens"] == 25
