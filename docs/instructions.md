# 📋 Khmer AI Chatbot - Development Instructions & Enforceable Rules

## 🎯 Language & Version Requirements

### **Python 3.11**
```bash
# Check Python version
python --version  # Must output Python 3.11.x

# Install Python 3.11 if needed
pyenv install 3.11.7
pyenv global 3.11.7
```

### **Node.js 20**
```bash
# Check Node version
node --version  # Must output v20.x.x

# Install Node 20 if needed
nvm install 20
nvm use 20
```

## 🎨 Code Style & Formatting

### **Python Style (Black + isort + ruff)**
```bash
# Install formatting tools
pip install black isort ruff

# Format Python code
black apps/backend/app/
isort apps/backend/app/
ruff apps/backend/app/

# Pre-commit hook (save as .pre-commit-config.yaml)
repos:
  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        language_version: python3.11
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
  - repo: https://github.com/charliermarsh/ruff-pre-commit
    rev: v0.1.6
    hooks:
      - id: ruff
```

### **JavaScript Style (Prettier + ESLint)**
```bash
# Install formatting tools
npm install --save-dev prettier eslint @typescript-eslint/parser

# Format JavaScript/TypeScript code
npx prettier --write apps/web/
npx eslint --fix apps/web/

# Prettier config (save as .prettierrc.json)
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 80,
  "tabWidth": 2
}
```

## 🌳 Branching Strategy

### **Branch Naming Convention**
```bash
# Main branches
main          # Production-ready code
develop       # Integration branch

# Feature branches
feature/khmer-tts-support      # New features
feature/api-rate-limiting      # Feature description

# Bug fix branches
fix/auth-token-validation      # Bug fixes
fix/memory-leak-chat-handler   # Fix description

# Create feature branch
git checkout develop
git pull origin develop
git checkout -b feature/khmer-tts-support
```

## 🔍 Pull Request Rules

### **PR Template (save as .github/pull_request_template.md)**
```markdown
## 📝 PR Checklist
- [ ] Branch follows naming convention (feature/*, fix/*)
- [ ] Tests added/updated (unit > integration > e2e)
- [ ] Security checklist reviewed
- [ ] Code coverage ≥ 70%
- [ ] No hardcoded secrets
- [ ] i18n strings externalized
- [ ] Performance budget met (p95 < 300ms)

## 🔗 Related Issues
Fixes: #issue-number

## 🧪 Testing Instructions
1. Run `./scripts/test.sh`
2. Test API endpoints with provided curl commands
3. Verify i18n strings display correctly
```

## 🔐 Secrets Management

### **Local Development (.env)**
```bash
# NEVER commit these files
echo ".env" >> .gitignore
echo "service-account-key.json" >> .gitignore

# Example .env file
DATABASE_URL=postgresql://user:pass@localhost:5432/khmer_chatbot
OPENAI_API_KEY=sk-your-openai-key-here
JWT_SECRET_KEY=your-jwt-secret-at-least-32-chars
```

### **Production (GCP Secret Manager)**
```bash
# Create secrets in GCP
export PROJECT_ID=your-gcp-project
gcloud secrets create openai-api-key --data-file=<(echo "sk-your-key")
gcloud secrets create jwt-secret --data-file=<(echo "your-jwt-secret")

# Access secrets in code
from google.cloud import secretmanager
client = secretmanager.SecretManagerServiceClient()
secret = client.access_secret_version(
    name=f"projects/{PROJECT_ID}/secrets/openai-api-key/versions/latest"
).payload.data.decode("UTF-8")
```

## ⚙️ Configuration Strategy (12-Factor)

### **Config Schema (save as config/default.yaml)**
```yaml
# Service-specific configuration
app:
  name: "Khmer AI Chatbot"
  version: "1.0.0"
  debug: false

database:
  url: "postgresql://user:pass@localhost:5432/khmer_chatbot"
  pool_size: 20
  max_overflow: 30

redis:
  url: "redis://localhost:6379/0"
  decode_responses: true

api:
  rate_limit_per_minute: 60
  timeout_seconds: 30
  cors_origins: ["http://localhost:3000"]

# Environment overlay validation
import os
from pydantic import BaseSettings, validator

class Config(BaseSettings):
    database_url: str
    redis_url: str
    openai_api_key: str
    jwt_secret_key: str
    
    @validator('jwt_secret_key')
    def validate_jwt_secret(cls, v):
        if len(v) < 32:
            raise ValueError('JWT secret must be at least 32 characters')
        return v
```

## 🌐 API Design Standards

### **Versioned Endpoints**
```python
# FastAPI router with versioning
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")

@router.post("/chat")
async def send_message(request: ChatRequest):
    """Send message to AI assistant"""
    pass

# Future version
# router = APIRouter(prefix="/api/v2")
```

### **Error Envelope**
```python
from pydantic import BaseModel
from typing import Any, Optional

class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    request_id: str
    timestamp: datetime

# Usage in FastAPI
@app.exception_handler(Exception)
async def validation_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=400,
        content={
            "error": "validation_error",
            "message": str(exc),
            "request_id": request.headers.get("X-Request-ID"),
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

### **Idempotency for POST**
```python
from fastapi import Header, HTTPException

@router.post("/chat", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    idempotency_key: str = Header(..., description="Unique key for idempotency")
):
    # Check if request already processed
    cached_result = await redis.get(f"idempotency:{idempotency_key}")
    if cached_result:
        return json.loads(cached_result)
    
    # Process request and cache result
    result = await process_chat_request(request)
    await redis.setex(f"idempotency:{idempotency_key}", 3600, json.dumps(result))
    return result
```

## 📊 Logging Standards

### **Structured JSON Logging**
```python
import structlog
import uuid
from typing import Dict, Any

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Request ID middleware
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    
    # Add to request state
    request.state.request_id = request_id
    
    # Add to response headers
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    
    return response

# Usage in endpoints
logger = structlog.get_logger()

@app.post("/chat")
async def send_message(request: ChatRequest, request_id: str = Depends(get_request_id)):
    logger.info(
        "Chat request received",
        request_id=request_id,
        user_id=request.user_id,
        message_length=len(request.message),
        language=request.language
    )
    
    try:
        result = await process_chat(request)
        logger.info(
            "Chat processed successfully",
            request_id=request_id,
            tokens_used=result.tokens_used,
            response_time_ms=result.response_time_ms
        )
        return result
    except Exception as e:
        logger.error(
            "Chat processing failed",
            request_id=request_id,
            error=str(e),
            error_type=type(e).__name__
        )
        raise
```

### **PII Masking Rules**
```python
import re
from typing import Dict, Any

def mask_pii(data: Dict[str, Any]) -> Dict[str, Any]:
    """Mask personally identifiable information"""
    masked = data.copy()
    
    # Email masking
    if 'email' in masked:
        masked['email'] = re.sub(r'(.).+@(.+)', r'\1***@\2', masked['email'])
    
    # Phone masking
    if 'phone' in masked:
        masked['phone'] = re.sub(r'\d(?=\d{4})', '*', masked['phone'])
    
    # Credit card masking
    if 'credit_card' in masked:
        masked['credit_card'] = re.sub(r'\d(?=\d{4})', '*', masked['credit_card'])
    
    return masked

# Usage
masked_data = mask_pii({"email": "user@example.com", "phone": "+1234567890"})
```

## 🧪 Testing Pyramid

### **Unit Tests (70% coverage minimum)**
```bash
# Backend unit tests
cd apps/backend
pytest tests/unit/ -v --cov=app --cov-report=html --cov-report=term

# Coverage configuration (.coveragerc)
[run]
source = app
omit = 
    */tests/*
    */migrations/*
    app/main.py

[coverage:report]
fail_under = 70
show_missing = True
```

### **Integration Tests**
```python
# FastAPI integration test example
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_chat_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/chat", json={
            "message": "សួស្តី",
            "language": "km"
        })
    assert response.status_code == 200
    assert "content" in response.json()
```

### **End-to-End Tests**
```python
# Playwright e2e test
from playwright.sync_api import sync_playwright

def test_chat_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        page.goto("http://localhost:3000/chat")
        page.fill("[data-testid='chat-input']", "សួស្តី")
        page.click("[data-testid='send-button']")
        
        # Wait for response
        page.wait_for_selector("[data-testid='assistant-message']")
        assert "សួស្តី" in page.text_content("[data-testid='assistant-message']")
        
        browser.close()
```

### **Rate Limiting Tests**
```python
@pytest.mark.asyncio
async def test_rate_limiting():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Make 60 requests (rate limit)
        for i in range(60):
            response = await ac.post("/api/v1/chat", json={"message": "test"})
        
        # 61st request should be rate limited
        response = await ac.post("/api/v1/chat", json={"message": "test"})
        assert response.status_code == 429
```

### **Authentication Tests**
```python
@pytest.mark.asyncio
async def test_jwt_auth():
    # Test valid token
    headers = {"Authorization": f"Bearer {valid_jwt_token}"}
    response = await ac.get("/api/v1/user/profile", headers=headers)
    assert response.status_code == 200
    
    # Test invalid token
    headers = {"Authorization": "Bearer invalid_token"}
    response = await ac.get("/api/v1/user/profile", headers=headers)
    assert response.status_code == 401
```

## 🌏 Internationalization (i18n)

### **String Externalization**
```python
# BAD - Hardcoded strings
return {"message": "Hello, how can I help?"}

# GOOD - Externalized strings
from app.i18n import get_translation

return {"message": get_translation("greeting", language=language)}

# Translation files (locales/km.json)
{
  "greeting": "សួស្តី! ខ្ញុំអាចជួយអ្នកយ៉ាងដូចម្តេច?",
  "error_generic": "សូមអភ័យទោស! មានបញ្ហាបន្តិចបន្តួច។",
  "loading": "កំពុងដំណើរការ..."
}
```

## ⚡ Performance Budgets

### **Performance Testing**
```bash
# k6 load test script (save as testing/performance-test.js)
import http from 'k6/http';
import { check } from 'k6';

export let options = {
  stages: [
    { duration: '2m', target: 50 },  // Ramp up to 50 users
    { duration: '5m', target: 50 },  // Stay at 50 users
    { duration: '2m', target: 0 },   // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<300'],  // 95th percentile < 300ms
    http_req_failed: ['rate<0.1'],     // Error rate < 10%
  },
};

export default function() {
  let response = http.post('http://localhost:8000/api/v1/chat', JSON.stringify({
    message: 'សួស្តី',
    language: 'km'
  }), {
    headers: { 'Content-Type': 'application/json' }
  });
  
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 300ms': (r) => r.timings.duration < 300,
  });
}

# Run performance test
k6 run testing/performance-test.js
```

### **Performance Monitoring**
```python
# Prometheus metrics for performance
from prometheus_client import Histogram, Counter

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint', 'status']
)

request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

# Usage in FastAPI middleware
@app.middleware("http")
async def add_performance_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    request_duration.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).observe(duration)
    
    return response
```

## 🚀 Quick Start Commands

```bash
# 1. Setup development environment
./scripts/bootstrap.sh

# 2. Run all formatting
./scripts/format.sh

# 3. Run all tests with coverage
./scripts/test.sh

# 4. Run performance tests
./scripts/test.sh --load

# 5. Security scan
./scripts/test.sh --security

# 6. Deploy to staging
./scripts/deploy.sh staging

# 7. Deploy to production
./scripts/deploy.sh production
```

## 📋 Development Checklist

Before committing code:
- [ ] Code formatted with black + isort + ruff
- [ ] JavaScript formatted with prettier + eslint
- [ ] Tests pass with ≥70% coverage
- [ ] No hardcoded secrets
- [ ] i18n strings externalized
- [ ] Performance budget met
- [ ] Security checklist reviewed
- [ ] Commit message follows conventional commits
- [ ] PR description includes test instructions
