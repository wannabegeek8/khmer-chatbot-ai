# 🔒 Khmer AI Chatbot - Security Checklist

Complete security checklist for production deployment with actionable items and code examples.

## 🔐 Authentication & Authorization

### **JWT Implementation with Rotation**

**File**: `apps/backend/app/core/auth.py`

```python
from datetime import datetime, timedelta
from typing import Optional
import jwt
from passlib.context import CryptContext

class JWTManager:
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def create_access_token(self, data: dict, expires_delta: timedelta = None):
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, data: dict):
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=7)
        to_encode.update({"exp": expire, "type": "refresh"})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.JWTError:
            return None

# Usage in FastAPI
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token_data = jwt_manager.verify_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return token_data
```

### **Role-Based Access Control**

**File**: `apps/backend/app/core/authorization.py`

```python
from enum import Enum
from typing import List, Optional

class UserRole(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"
    ADMIN = "admin"

class PermissionChecker:
    def __init__(self, allowed_roles: List[UserRole]):
        self.allowed_roles = allowed_roles
    
    def __call__(self, user: dict = Depends(get_current_user)):
        user_role = UserRole(user.get("role", "free"))
        if user_role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user

# Usage in routes
@app.post("/api/v1/admin/users")
async def admin_endpoint(
    user: dict = Depends(PermissionChecker([UserRole.ADMIN]))
):
    return {"message": "Admin access granted"}
```

### **OAuth2 Google Integration**

**File**: `apps/backend/app/services/oauth.py`

```python
from google.oauth2 import id_token
from google.auth.transport import requests

class GoogleOAuth:
    def __init__(self, client_id: str):
        self.client_id = client_id
        self.request = requests.Request()
    
    def verify_google_token(self, token: str) -> dict:
        try:
            id_info = id_token.verify_oauth2_token(
                token, self.request, self.client_id
            )
            return {
                "email": id_info["email"],
                "name": id_info.get("name", ""),
                "picture": id_info.get("picture", "")
            }
        except Exception as e:
            raise ValueError(f"Invalid Google token: {str(e)}")
```

## 🛡️ Input Safety & Validation

### **Pydantic Validation**

**File**: `apps/backend/app/schemas/validation.py`

```python
from pydantic import BaseModel, validator, Field
from typing import Optional
import re

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field(..., regex="^(km|en)$")
    
    @validator('message')
    def validate_message(cls, v):
        # Remove potential SQL injection patterns
        if re.search(r'(union|select|insert|update|delete|drop)', v, re.IGNORECASE):
            raise ValueError("Invalid characters in message")
        
        # Sanitize HTML
        v = re.sub(r'<[^>]*>', '', v)
        return v.strip()

class FileUploadRequest(BaseModel):
    file: bytes
    filename: str = Field(..., regex=r'^[\w\.-]+$')
    content_type: str = Field(..., regex=r'^image\/(jpeg|png|gif)$')
    
    @validator('file')
    def validate_file_size(cls, v):
        max_size = 5 * 1024 * 1024  # 5MB
        if len(v) > max_size:
            raise ValueError("File too large")
        return v
```

### **SQL Injection Prevention**

**File**: `apps/backend/app/core/database.py`

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import text

class SecureDatabase:
    def __init__(self, database_url: str):
        self.engine = create_async_engine(
            database_url,
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=False  # Disable SQL logging in production
        )
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
    
    async def execute_secure_query(self, query: str, params: dict):
        # Use parameterized queries only
        async with self.async_session() as session:
            result = await session.execute(text(query), params)
            return result.fetchall()

# Usage example - NEVER use string concatenation
async def get_user_by_email(email: str):
    query = "SELECT * FROM users WHERE email = :email"
    return await db.execute_secure_query(query, {"email": email})
```

### **File Upload Security**

**File**: `apps/backend/app/services/file_upload.py`

```python
import magic
import hashlib
from pathlib import Path

class SecureFileUpload:
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif'}
    ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'image/gif'}
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    def __init__(self, upload_dir: str):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, file_content: bytes, filename: str) -> dict:
        # Check file extension
        file_ext = Path(filename).suffix.lower()
        if file_ext not in self.ALLOWED_EXTENSIONS:
            raise ValueError(f"Invalid file extension: {file_ext}")
        
        # Check MIME type
        mime_type = magic.from_buffer(file_content, mime=True)
        if mime_type not in self.ALLOWED_MIME_TYPES:
            raise ValueError(f"Invalid MIME type: {mime_type}")
        
        # Check file size
        if len(file_content) > self.MAX_FILE_SIZE:
            raise ValueError("File too large")
        
        # Generate secure filename
        file_hash = hashlib.sha256(file_content).hexdigest()
        secure_filename = f"{file_hash}{file_ext}"
        
        return {
            "filename": secure_filename,
            "mime_type": mime_type,
            "size": len(file_content)
        }
```

## 🌐 Network Security

### **CORS Policy**

**File**: `apps/backend/app/main.py`

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://khmer-chatbot.ai",
        "https://staging.khmer-chatbot.ai",
        "http://localhost:3000"  # Only for development
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"]
)
```

### **Rate Limiting**

**File**: `apps/backend/app/middleware/rate_limit.py`

```python
import time
from typing import Dict
import redis

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    def is_rate_limited(self, key: str, limit: int, window: int) -> bool:
        current = int(time.time())
        window_start = current - window
        
        # Use Redis sorted set for sliding window
        key_name = f"rate_limit:{key}"
        
        # Remove old entries
        self.redis.zremrangebyscore(key_name, 0, window_start)
        
        # Count current entries
        current_count = self.redis.zcard(key_name)
        
        if current_count >= limit:
            return True
        
        # Add current request
        self.redis.zadd(key_name, {current: current})
        self.redis.expire(key_name, window)
        
        return False

# Usage in FastAPI middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    user_id = request.state.user_id if hasattr(request.state, 'user_id') else client_ip
    
    rate_limiter = RateLimiter(redis_client)
    
    if rate_limiter.is_rate_limited(user_id, limit=60, window=60):
        return JSONResponse(
            status_code=429,
            content={"error": "Rate limit exceeded"}
        )
    
    response = await call_next(request)
    return response
```

### **TLS Termination**

**File**: `config/nginx.conf` (for production)

```nginx
server {
    listen 443 ssl http2;
    server_name khmer-chatbot.ai;
    
    ssl_certificate /etc/ssl/certs/khmer-chatbot.crt;
    ssl_certificate_key /etc/ssl/private/khmer-chatbot.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE+AESGCM:ECDHE+AES256:ECDHE+AES128:!aNULL:!MD5:!DSS;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
}
```

## 🔐 Data Protection

### **PII Classification Table**

| Data Type | Classification | Storage | Retention | Encryption |
|-----------|----------------|---------|-----------|------------|
| **User ID** | Internal | Database | 2 years | AES-256 |
| **Email** | PII | Database | 2 years | AES-256 |
| **Chat Messages** | Internal | Database | 30 days | AES-256 |
| **Voice Recordings** | PII | GCS | 7 days | AES-256 |
| **Images** | PII | GCS | 30 days | AES-256 |
| **IP Addresses** | Internal | Database | 90 days | AES-256 |

### **Data Encryption**

**File**: `apps/backend/app/core/encryption.py`

```python
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

class DataEncryption:
    def __init__(self, key: bytes):
        self.cipher_suite = Fernet(key)
    
    def encrypt_data(self, data: str) -> str:
        return self.cipher_suite.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        return self.cipher_suite.decrypt(encrypted_data.encode()).decode()
    
    @staticmethod
    def generate_key() -> bytes:
        return Fernet.generate_key()

# Usage
encryption = DataEncryption(os.getenv("ENCRYPTION_KEY"))
encrypted_email = encryption.encrypt_data(user_email)
decrypted_email = encryption.decrypt_data(encrypted_email)
```

### **Data Retention Policy**

**File**: `apps/backend/app/services/data_retention.py`

```python
from datetime import datetime, timedelta
from sqlalchemy import and_

class DataRetentionManager:
    def __init__(self, retention_days: int = 30):
        self.retention_days = retention_days
    
    async def cleanup_expired_data(self):
        cutoff_date = datetime.utcnow() - timedelta(days=self.retention_days)
        
        # Delete old chat messages
        await ChatMessage.filter(
            created_at__lt=cutoff_date
        ).delete()
        
        # Anonymize old user data
        await User.filter(
            last_activity__lt=cutoff_date
        ).update(
            email="anonymized@example.com",
            name="Anonymized User"
        )
```

## 🔑 Key & Secret Management

### **GCP Secret Manager Integration**

**File**: `apps/backend/app/core/secrets.py`

```python
from google.cloud import secretmanager
import os

class SecretManager:
    def __init__(self, project_id: str):
        self.client = secretmanager.SecretManagerServiceClient()
        self.project_id = project_id
    
    def get_secret(self, secret_name: str, version: str = "latest") -> str:
        name = f"projects/{self.project_id}/secrets/{secret_name}/versions/{version}"
        response = self.client.access_secret_version(name=name)
        return response.payload.data.decode("UTF-8")
    
    def rotate_secret(self, secret_name: str, new_value: str):
        parent = f"projects/{self.project_id}/secrets/{secret_name}"
        
        # Add new version
        response = self.client.add_secret_version(
            parent=parent,
            payload={'data': new_value.encode('UTF-8')}
        )
        
        # Disable old versions (keep last 2)
        versions = self.client.list_secret_versions(parent=parent)
        for version in versions:
            if version.name != response.name:
                self.client.disable_secret_version(name=version.name)

# Usage
secrets = SecretManager(os.getenv("GCP_PROJECT_ID"))
openai_key = secrets.get_secret("openai-api-key")
```

### **Rotation Schedule**

| Secret Type | Rotation Frequency | Method |
|-------------|-------------------|--------|
| **API Keys** | 90 days | Automated rotation |
| **JWT Secrets** | 30 days | Manual coordination |
| **Database Passwords** | 180 days | Rolling update |
| **OAuth Secrets** | 90 days | Provider rotation |

## 🔏 Request Integrity & HMAC

### **HMAC Signing for Webhooks**

**File**: `apps/backend/app/middleware/hmac.py`

```python
import hmac
import hashlib
from fastapi import Request, HTTPException

class HMACValidator:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode()
    
    def generate_signature(self, payload: bytes) -> str:
        return hmac.new(
            self.secret_key,
            payload,
            hashlib.sha256
        ).hexdigest()
    
    def verify_signature(self, signature: str, payload: bytes) -> bool:
        expected_signature = self.generate_signature(payload)
        return hmac.compare_digest(signature, expected_signature)

# Usage in FastAPI middleware
@app.middleware("http")
async def validate_telegram_signature(request: Request, call_next):
    if request.url.path.startswith("/webhook/telegram"):
        signature = request.headers.get("X-Telegram-Signature")
        if not signature:
            raise HTTPException(status_code=401, detail="Missing signature")
        
        body = await request.body()
        validator = HMACValidator(os.getenv("TELEGRAM_WEBHOOK_SECRET"))
        
        if not validator.verify_signature(signature, body):
            raise HTTPException(status_code=401, detail="Invalid signature")
    
    response = await call_next(request)
    return response
```

## 🛡️ Third-Party Security

### **LLM Provider Security**

**File**: `apps/backend/app/services/llm_provider.py`

```python
class SecureLLMProvider:
    ALLOWED_PROVIDERS = {
        "openai": {"models": ["gpt-4o-mini", "gpt-4o"]},
        "gemini": {"models": ["gemini-1.5-flash", "gemini-1.5-pro"]},
        "openrouter": {"models": ["gpt-4o-mini", "gpt-4o"]}
    }
    
    def __init__(self, provider: str, api_key: str):
        if provider not in self.ALLOWED_PROVIDERS:
            raise ValueError(f"Provider {provider} not allowed")
        
        self.provider = provider
        self.api_key = api_key
        self.timeout = 30  # seconds
        self.max_retries = 3
    
    def redact_sensitive_text(self, text: str) -> str:
        # Remove PII patterns
        patterns = {
            r'\b\d{16}\b': '[CREDIT_CARD]',
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b': '[EMAIL]',
            r'\b\d{3}-\d{2}-\d{4}\b': '[SSN]',
            r'\b\+?\d{10,15}\b': '[PHONE]'
        }
        
        for pattern, replacement in patterns.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text
    
    async def make_secure_request(self, prompt: str):
        # Redact sensitive information
        safe_prompt = self.redact_sensitive_text(prompt)
        
        # Add timeout and retry logic
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
            for attempt in range(self.max_retries):
                try:
                    async with session.post(
                        self.endpoint,
                        json={"prompt": safe_prompt},
                        headers={"Authorization": f"Bearer {self.api_key}"}
                    ) as response:
                        if response.status == 200:
                            return await response.json()
                        elif response.status == 429:
                            await asyncio.sleep(2 ** attempt)  # Exponential backoff
                        else:
                            response.raise_for_status()
                except asyncio.TimeoutError:
                    if attempt == self.max_retries - 1:
                        raise
```

## 📊 Logging & Monitoring

### **PII-Free Logging**

**File**: `apps/backend/app/core/logging.py`

```python
import re
import logging

class PIIFilter(logging.Filter):
    def filter(self, record):
        # Patterns to redact
        patterns = [
            r'\b\d{16}\b',  # Credit cards
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Emails
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'token[=:]\s*\w+',  # API tokens
        ]
        
        message = str(record.msg)
        for pattern in patterns:
            message = re.sub(pattern, '[REDACTED]', message, flags=re.IGNORECASE)
        
        record.msg = message
        return True

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.addFilter(PIIFilter())
```

### **Audit Events**

**File**: `apps/backend/app/core/audit.py`

```python
from datetime import datetime
from enum import Enum

class AuditEventType(str, Enum):
    LOGIN = "login"
    LOGOUT = "logout"
    FILE_UPLOAD = "file_upload"
    CHAT_REQUEST = "chat_request"
    ADMIN_ACTION = "admin_action"

class AuditLogger:
    def log_event(self, event_type: AuditEventType, user_id: str, details: dict):
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "details": self.sanitize_details(details),
            "ip_address": request.client.host,
            "user_agent": request.headers.get("user-agent")
        }
        
        logger.info("AUDIT", extra=audit_entry)
    
    def sanitize_details(self, details: dict) -> dict:
        # Remove sensitive data from audit logs
        sensitive_keys = ['password', 'token', 'secret', 'key']
        sanitized = {}
        
        for key, value in details.items():
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                sanitized[key] = '[REDACTED]'
            else:
                sanitized[key] = value
        
        return sanitized
```

### **Alert Thresholds**

**File**: `monitoring/alerts.yaml`

```yaml
alerts:
  - name: "HighErrorRate"
    condition: "error_rate > 5%"
    duration: "5m"
    severity: "warning"
    
  - name: "MultipleFailedLogins"
    condition: "failed_logins > 10 in 5m"
    severity: "critical"
    
  - name: "SuspiciousActivity"
    condition: "unusual_traffic_pattern"
    severity: "warning"
```

## 📜 Compliance & Disclaimers

### **Entertainment Disclaimer**

**File**: `apps/web/components/disclaimer.tsx`

```typescript
const EntertainmentDisclaimer = () => (
  <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4">
    <p className="text-sm text-yellow-700">
      <strong>Disclaimer:</strong> This AI assistant is for entertainment and educational purposes only. 
      Any horoscope, feng shui, or similar features should be considered entertainment and not professional advice. 
      Please use your own judgment and consult professionals for important decisions.
    </p>
  </div>
);
```

### **Privacy Policy Integration**

**File**: `apps/backend/app/core/privacy.py`

```python
class PrivacyCompliance:
    def __init__(self):
        self.data_retention_days = 30
        self.user_rights = ["access", "rectification", "erasure", "portability"]
    
    def generate_privacy_notice(self, user_id: str) -> dict:
        return {
            "data_collected": ["email", "chat_history", "usage_analytics"],
            "purposes": ["service_improvement", "user_support"],
            "retention_period": f"{self.data_retention_days} days",
            "user_rights": self.user_rights,
            "contact": "privacy@khmer-chatbot.ai"
        }
```

## 🧪 Security Testing Plan

### **OWASP Top 10 Checklist**

```bash
# 1. Injection Testing
./scripts/test-injection.sh
# Tests: SQL injection, NoSQL injection, command injection

# 2. Broken Authentication
./scripts/test-auth.sh
# Tests: JWT manipulation, session fixation, brute force

# 3. Sensitive Data Exposure
./scripts/test-data-exposure.sh
# Tests: Unencrypted data, directory traversal

# 4. XML External Entities (XXE)
./scripts/test-xxe.sh
# Tests: XML parsing vulnerabilities

# 5. Broken Access Control
./scripts/test-access-control.sh
# Tests: IDOR, privilege escalation

# 6. Security Misconfiguration
./scripts/test-misconfiguration.sh
# Tests: Default credentials, exposed ports

# 7. Cross-Site Scripting (XSS)
./scripts/test-xss.sh
# Tests: Stored, reflected, DOM-based XSS

# 8. Insecure Deserialization
./scripts/test-deserialization.sh
# Tests: Deserialization attacks

# 9. Using Components with Known Vulnerabilities
./scripts/test-dependencies.sh
# Tests: Outdated dependencies, CVE scanning

# 10. Insufficient Logging & Monitoring
./scripts/test-logging.sh
# Tests: Missing security events, insufficient monitoring
```

### **Dependency Scanning**

**File**: `.github/workflows/security-scan.yml`

```yaml
name: Security Scanning
on:
  schedule:
    - cron: '0 2 * * 1'  # Weekly on Monday 2 AM
  push:
    branches: [main, develop]

jobs:
  dependency-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Python Dependency Scan
        uses: pypa/gh-action-pip-audit@v1.0.8
        with:
          inputs: apps/backend/requirements.txt
      
      - name: Container Security Scan
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: 'gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot:latest'
          format: 'sarif'
          output: 'trivy-results.sarif'
      
      - name: Upload Trivy scan results
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'
```

### **Security Test Commands**

```bash
# Run all security tests
./scripts/security-test.sh

# Individual security tests
./scripts/test-auth.sh
./scripts/test-injection.sh
./scripts/test-xss.sh

# Container security scan
docker run --rm -v $(pwd):/app \
  aquasec/trivy image \
  gcr.io/$PROJECT/khmer-chatbot:latest

# Dependency vulnerability scan
pip install safety
safety check -r apps/backend/requirements.txt
```

## 🔗 Security Checklist Summary

### **Pre-Deployment Checklist**

```bash
# Run security checklist
./scripts/security-checklist.sh

# Expected output:
✅ Authentication implemented
✅ Input validation active
✅ Data encryption enabled
✅ Secrets management configured
✅ Logging sanitized
✅ Dependencies scanned
✅ Container security verified
✅ Compliance disclaimers added
```

### **Security Contacts**
- **Security Team**: security@khmer-chatbot.ai
- **Incident Response**: incident@khmer-chatbot.ai
- **Bug Bounty**: security-reports@khmer-chatbot.ai

---

**Remember**: Security is a continuous process, not a one-time setup. Regular reviews and updates are essential!
