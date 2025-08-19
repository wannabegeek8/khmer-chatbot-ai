"""
Health check endpoints for Khmer Chatbot AI v6.0
Includes comprehensive health monitoring for production readiness
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import asyncio
import redis
import psycopg2
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    checks: Dict[str, Any]


class HealthCheck:
    def __init__(self):
        self.checks = {}
    
    async def check_database(self, db: Session) -> Dict[str, Any]:
        """Check database connectivity"""
        try:
            db.execute("SELECT 1")
            return {"status": "healthy", "response_time_ms": 0}
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
            return {"status": "unhealthy", "error": str(e)}
    
    async def check_redis(self) -> Dict[str, Any]:
        """Check Redis connectivity"""
        try:
            redis_client = redis.from_url(settings.REDIS_URL)
            await redis_client.ping()
            info = await redis_client.info()
            return {
                "status": "healthy",
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients")
            }
        except Exception as e:
            logger.error(f"Redis health check failed: {str(e)}")
            return {"status": "unhealthy", "error": str(e)}
    
    async def check_llm_service(self) -> Dict[str, Any]:
        """Check LLM service availability"""
        try:
            # Test LLM service with a simple prompt
            from app.services.llm_service import LLMService
            llm_service = LLMService()
            test_response = await llm_service.generate_response(
                message="test",
                tier="free",
                max_tokens=10
            )
            return {
                "status": "healthy",
                "response_time_ms": test_response.get("processing_time_ms", 0)
            }
        except Exception as e:
            logger.error(f"LLM service health check failed: {str(e)}")
            return {"status": "unhealthy", "error": str(e)}
    
    async def check_external_services(self) -> Dict[str, Any]:
        """Check external service dependencies"""
        checks = {}
        
        # Check OpenAI API
        try:
            import openai
            openai.api_key = settings.OPENAI_API_KEY
            await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5
            )
            checks["openai"] = {"status": "healthy"}
        except Exception as e:
            checks["openai"] = {"status": "unhealthy", "error": str(e)}
        
        # Check Hugging Face API
        try:
            import requests
            response = requests.get("https://huggingface.co/api/whoami", 
                                  headers={"Authorization": f"Bearer {settings.HF_API_TOKEN}"})
            checks["huggingface"] = {"status": "healthy" if response.status_code == 200 else "unhealthy"}
        except Exception as e:
            checks["huggingface"] = {"status": "unhealthy", "error": str(e)}
        
        return checks
    
    async def check_rate_limits(self) -> Dict[str, Any]:
        """Check rate limiting system"""
        try:
            from app.core.rate_limiter import RateLimiter
            rate_limiter = RateLimiter()
            
            # Test rate limiting for each tier
            tiers = ["free", "pro", "enterprise"]
            rate_check = {}
            
            for tier in tiers:
                limits = rate_limiter.get_tier_limits(tier)
                rate_check[tier] = {
                    "requests_per_minute": limits.get("rpm"),
                    "requests_per_hour": limits.get("rph"),
                    "requests_per_day": limits.get("rpd")
                }
            
            return {"status": "healthy", "limits": rate_check}
        except Exception as e:
            logger.error(f"Rate limiting health check failed: {str(e)}")
            return {"status": "unhealthy", "error": str(e)}
    
    async def check_cost_tracking(self) -> Dict[str, Any]:
        """Check cost tracking system"""
        try:
            from app.services.cost_tracker import CostTracker
            cost_tracker = CostTracker()
            
            # Test cost calculation
            test_cost = await cost_tracker.calculate_cost(
                tier="free",
                tokens_used=100,
                model="gpt-3.5-turbo"
            )
            
            return {
                "status": "healthy",
                "cost_calculation": test_cost,
                "daily_limit": settings.DAILY_SPEND_CAP_USD
            }
        except Exception as e:
            logger.error(f"Cost tracking health check failed: {str(e)}")
            return {"status": "unhealthy", "error": str(e)}


health_checker = HealthCheck()


@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Kubernetes readiness probe"""
    checks = {}
    
    # Database check
    checks["database"] = await health_checker.check_database(db)
    
    # Redis check
    checks["redis"] = await health_checker.check_redis()
    
    # Overall status
    all_healthy = all(check.get("status") == "healthy" for check in checks.values())
    
    return HealthResponse(
        status="healthy" if all_healthy else "unhealthy",
        timestamp=datetime.utcnow().isoformat(),
        version="6.0.0",
        checks=checks
    )


@router.get("/live")
async def liveness_check() -> Dict[str, str]:
    """Kubernetes liveness probe"""
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "6.0.0"
    }


@router.get("/ready/detailed")
async def detailed_health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Detailed health check for monitoring"""
    checks = {}
    
    # Run all health checks concurrently
    db_task = health_checker.check_database(db)
    redis_task = health_checker.check_redis()
    llm_task = health_checker.check_llm_service()
    external_task = health_checker.check_external_services()
    rate_limit_task = health_checker.check_rate_limits()
    cost_task = health_checker.check_cost_tracking()
    
    # Wait for all checks to complete
    results = await asyncio.gather(
        db_task, redis_task, llm_task, external_task,
        rate_limit_task, cost_task
    )
    
    checks["database"] = results[0]
    checks["redis"] = results[1]
    checks["llm_service"] = results[2]
    checks["external_services"] = results[3]
    checks["rate_limits"] = results[4]
    checks["cost_tracking"] = results[5]
    
    # Overall status
    all_healthy = all(
        check.get("status") == "healthy" 
        for category in checks.values() 
        for check in ([category] if isinstance(category, dict) else category.values())
    )
    
    return HealthResponse(
        status="healthy" if all_healthy else "unhealthy",
        timestamp=datetime.utcnow().isoformat(),
        version="6.0.0",
        checks=checks
    )


@router.get("/startup")
async def startup_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Startup probe for initial checks"""
    checks = {}
    
    try:
        # Check if database migrations are applied
        result = db.execute(
            """SELECT COUNT(*) FROM information_schema.tables 
               WHERE table_schema = 'public' AND table_name = 'users'"""
        )
        table_count = result.scalar()
        checks["database_migrations"] = {"status": "healthy" if table_count > 0 else "unhealthy"}
        
        # Check if required environment variables are set
        required_vars = [
            'OPENAI_API_KEY',
            'DATABASE_URL',
            'REDIS_URL',
            'JWT_SECRET_KEY'
        ]
        missing_vars = [var for var in required_vars if not getattr(settings, var, None)]
        checks["environment_variables"] = {
            "status": "healthy" if not missing_vars else "unhealthy",
            "missing_vars": missing_vars
        }
        
        return {
            "status": "ready" if all(check["status"] == "healthy" for check in checks.values()) else "not_ready",
            "checks": checks
        }
        
    except Exception as e:
        logger.error(f"Startup check failed: {str(e)}")
        return {"status": "not_ready", "error": str(e)}
