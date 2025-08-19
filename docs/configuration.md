# ⚙️ Configuration System Documentation

Complete guide to the Khmer AI Chatbot configuration system with YAML and environment variable support.

## 🎯 Configuration Precedence

The system uses a **three-tier configuration hierarchy**:

1. **Environment Variables** (highest priority)
2. **production.yaml** (production overrides)
3. **default.yaml** (local development defaults)

### Precedence Order
```
ENV > production.yaml > default.yaml
```

## 📁 Configuration Files

### **default.yaml** - Local Development
- **Purpose**: Sane defaults for local development
- **Location**: `config/default.yaml`
- **Secrets**: Use .env file for local secrets
- **Provider**: OpenAI `gpt-4o-mini` as default

### **production.yaml** - Production Overrides  
- **Purpose**: Production-specific configuration
- **Location**: `config/production.yaml`
- **Secrets**: Use Google Secret Manager
- **Provider**: OpenAI `gpt-4o` for production

### **.env.example** - Environment Template
- **Purpose**: Template for environment variables
- **Location**: `.env.example`
- **Usage**: Copy to `.env` and fill values

## 🔧 Environment Variables

### Required Variables
```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/khmer_chatbot

# Redis
REDIS_URL=redis://localhost:6379/0

# Authentication
JWT_SECRET_KEY=your-jwt-secret-key-32-chars-minimum
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
FIREBASE_PROJECT_ID=your-firebase-project-id

# API Keys
OPENAI_API_KEY=sk-your-openai-key
GEMINI_API_KEY=your-gemini-key
OPENROUTER_API_KEY=your-openrouter-key

# Telegram Bot
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
TELEGRAM_WEBHOOK_SECRET=your-webhook-secret

# Security
HMAC_SECRET=your-hmac-secret-key-32-chars-minimum
ENCRYPTION_KEY=your-encryption-key-32-bytes-base64

# Cloud
GCP_PROJECT=your-gcp-project-id
```

## 🚀 Usage Examples

### **1. Local Development Setup**

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your values
nano .env

# Start development server
docker-compose up --build
```

### **2. Production Setup with Secret Manager**

```bash
# Set up Google Secret Manager
gcloud secrets create openai-api-key --data-file=-
gcloud secrets create database-url --data-file=-

# Deploy with production configuration
gcloud run deploy --image gcr.io/$PROJECT/khmer-chatbot \
  --set-secrets="OPENAI_API_KEY=openai-api-key:latest,DATABASE_URL=database-url:latest"
```

### **3. Configuration Access in Code**

```python
from app.core.config import get_settings, get_config_manager

# Get settings instance
settings = get_settings()

# Access configuration values
openai_key = settings.OPENAI_API_KEY
database_url = settings.DATABASE_URL

# Get provider-specific config
config_manager = get_config_manager()
provider_config = config_manager.get_provider_config('openai')
```

## 📊 Provider Configuration

### **OpenAI Configuration**
```yaml
providers:
  openai:
    model: "gpt-4o-mini"        # Local development
    max_tokens: 1000
    temperature: 0.7
    timeout: 30
    max_cost_per_request: 0.01
```

### **Production Provider Settings**
```yaml
providers:
  openai:
    model: "gpt-4o"            # Production
    max_tokens: 2000
    temperature: 0.7
    timeout: 30
    max_cost_per_request: 0.05
```

## 🎯 Feature Flags

### **Enable/Disable Features**
```yaml
features:
  voice_input: true
  image_upload: true
  web_search: true
  horoscope: true
  feng_shui: true
```

### **Rate Limiting**
```yaml
rate_limit:
  default:
    requests_per_minute: 60
    requests_per_hour: 1000
    burst_limit: 10
```

## 💰 Cost Controls

### **Daily Spend Limits**
```yaml
cost_control:
  daily_spend_cap_usd: 100.0
  max_cost_per_request_usd: 0.01
  soft_limit_ratio: 0.8
  
  tier_limits:
    free:
      max_cost_per_request: 0.001
      timeout: 4
    pro:
      max_cost_per_request: 0.01
      timeout: 8
    enterprise:
      max_cost_per_request: 0.05
      timeout: 12
```

## 🔐 Security Configuration

### **JWT Settings**
```yaml
auth:
  jwt:
    secret_key: "${JWT_SECRET_KEY}"  # From Secret Manager
    algorithm: "HS256"
    access_token_expire_minutes: 60
    refresh_token_expire_days: 7
```

### **CORS Configuration**
```yaml
security:
  cors:
    origins:
      - "http://localhost:3000"
      - "https://khmer-chatbot.ai"
    allow_credentials: true
    allow_methods: ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
```

## 🗄️ Database Configuration

### **Local Development**
```yaml
database:
  url: "postgresql://khmer_user:khmer_password@localhost:5432/khmer_chatbot"
  pool_size: 5
  max_overflow: 10
```

### **Production Cloud SQL**
```yaml
database:
  url: "${DATABASE_URL}"  # From Secret Manager
  pool_size: 20
  max_overflow: 30
  cloud_sql_instance: "${GCP_PROJECT}:us-central1:khmer-chatbot-db"
```

## 🚀 Quick Commands

### **Configuration Validation**
```bash
# Validate configuration
python -c "from app.core.config import config_manager; print(config_manager.validate_configuration())"

# Check loaded configuration
python -c "from app.core.config import get_settings; print(get_settings().dict())"

# Test YAML loading
python -c "from app.core.config import config_loader; print(config_loader.load_all_configs())"
```

### **Secret Manager Commands**
```bash
# Create secrets
gcloud secrets create openai-api-key --data-file=-
gcloud secrets create database-url --data-file=-

# Access secrets
gcloud secrets versions access latest --secret=openai-api-key

# List secrets
gcloud secrets list
```

## 🔧 Troubleshooting

### **Common Issues**

1. **Configuration Not Loading**
   ```bash
   # Check file permissions
   ls -la config/default.yaml
   
   # Validate YAML syntax
   python -c "import yaml; yaml.safe_load(open('config/default.yaml'))"
   ```

2. **Environment Variables Not Found**
   ```bash
   # Check .env file
   cat .env | grep OPENAI
   
   # Verify environment loading
   python -c "import os; print(os.getenv('OPENAI_API_KEY'))"
   ```

3. **Secret Manager Issues**
   ```bash
   # Check secret existence
   gcloud secrets describe openai-api-key
   
   # Verify permissions
   gcloud secrets get-iam-policy openai-api-key
   ```

## 📋 Configuration Checklist

### **Before Deployment**
- [ ] Copy `.env.example` to `.env`
- [ ] Fill in all required environment variables
- [ ] Validate configuration with `config_manager.validate_configuration()`
- [ ] Test YAML configuration loading
- [ ] Verify secret manager setup (production)
- [ ] Test all provider API keys
- [ ] Validate database connection
- [ ] Test Redis connection

### **Environment-Specific Setup**

#### **Local Development**
```bash
# Use default.yaml + .env
export ENVIRONMENT=development
export DEBUG=true
```

#### **Production**
```bash
# Use production.yaml + Secret Manager
export ENVIRONMENT=production
export DEBUG=false
```

#### **Staging**
```bash
# Use staging.yaml + staging secrets
export ENVIRONMENT=staging
export DEBUG=false
```

## 🎯 Best Practices

1. **Never commit real secrets** to configuration files
2. **Use environment variables** for sensitive data
3. **Test configuration changes** before deployment
4. **Document configuration changes** in commit messages
5. **Use configuration validation** in CI/CD pipelines
6. **Rotate secrets regularly** using secret manager
7. **Monitor configuration changes** with alerts

## 🔗 Related Documentation

- [Security Checklist](security-checklist.md)
- [Production Process](production-process.md)
- [Development Instructions](instructions.md)
- [Secret Manager Setup](secrets-rotation.yml)

---

**Configuration System Status**: ✅ **Complete & Production Ready**

The configuration system supports all required features:
- ✅ YAML configuration with environment override
- ✅ Secret Manager integration
- ✅ Environment-specific settings
- ✅ Provider configuration
- ✅ Feature flags
- ✅ Cost controls
- ✅ Rate limiting
- ✅ Security settings
- ✅ Comprehensive documentation
