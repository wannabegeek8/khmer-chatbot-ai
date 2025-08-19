"""
Test suite for health and metrics endpoints.

Tests cover:
- /health endpoint returns 200 OK
- /metrics endpoint returns 200 OK
- Response format validation
- Health check status validation
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test cases for health and metrics endpoints."""

    def test_health_endpoint_returns_200(self):
        """Test that /health endpoint returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data

    def test_health_endpoint_with_database_check(self):
        """Test health endpoint with database connectivity check."""
        with patch("app.api.health.check_db_connection") as mock_db_check:
            mock_db_check.return_value = True
            
            response = client.get("/health")
            assert response.status_code == 200
            
            data = response.json()
            assert data["database"] == "connected"

    def test_health_endpoint_database_failure(self):
        """Test health endpoint when database is unavailable."""
        with patch("app.api.health.check_db_connection") as mock_db_check:
            mock_db_check.return_value = False
            
            response = client.get("/health")
            assert response.status_code == 200
            
            data = response.json()
            assert data["database"] == "disconnected"
            assert data["status"] == "degraded"

    def test_metrics_endpoint_returns_200(self):
        """Test that /metrics endpoint returns 200 OK."""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        # Check that response contains expected metrics format
        data = response.json()
        assert "uptime" in data
        assert "requests_total" in data
        assert "memory_usage" in data

    def test_metrics_endpoint_format(self):
        """Test metrics endpoint response format."""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        data = response.json()
        
        # Validate data types
        assert isinstance(data["uptime"], (int, float))
        assert isinstance(data["requests_total"], int)
        assert isinstance(data["memory_usage"], (int, float))
        assert data["uptime"] >= 0
        assert data["requests_total"] >= 0

    @pytest.mark.parametrize("endpoint", ["/health", "/metrics"])
    def test_endpoints_content_type(self, endpoint):
        """Test that endpoints return JSON content type."""
        response = client.get(endpoint)
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"

    def test_health_response_time(self):
        """Test health endpoint response time is reasonable."""
        import time
        
        start_time = time.time()
        response = client.get("/health")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond within 1 second

    def test_metrics_response_time(self):
        """Test metrics endpoint response time is reasonable."""
        import time
        
        start_time = time.time()
        response = client.get("/metrics")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 2.0  # Should respond within 2 seconds
