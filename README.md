# 🤖 Khmer AI Chatbot Platform

**Production-ready, Khmer-first AI assistant with voice, image, and web search capabilities**

## 🎯 Problem & Goals

**The Challenge**: Cambodia's 16M+ Khmer speakers lack AI tools in their native language. Existing solutions:
- ❌ Don't support Khmer Unicode
- ❌ Require English proficiency
- ❌ Lack cultural context
- ❌ No voice/image capabilities

**Our Solution**: A comprehensive AI platform that:
- ✅ **Speaks fluent Khmer** with cultural awareness
- ✅ **Voice interaction** for low-literacy users
- ✅ **Image analysis** for visual questions
- ✅ **Web search** for real-time information
- ✅ **Multi-platform** (Web, Telegram, future mobile)

## ✨ Feature Highlights

| Feature | Description | Status |
|---------|-------------|--------|
| **🗣️ Voice Chat** | Real-time Khmer speech-to-text & TTS | ✅ |
| **📸 Image Analysis** | Upload photos for AI interpretation | ✅ |
| **🔍 Web Search** | Real-time information retrieval | ✅ |
| **💬 Multi-Provider** | OpenAI, Gemini, OpenRouter support | ✅ |
| **🌐 Multi-Platform** | Web, Telegram, API access | ✅ |
| **📊 Analytics** | Usage tracking & cost monitoring | ✅ |
| **🔐 Security** | JWT auth, rate limiting, secrets mgmt | ✅ |

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        Web[Web App<br/>Next.js 14]
        Telegram[Telegram Bot<br/>Python]
        API[REST API<br/>FastAPI]
    end

    subgraph "AI Services"
        LLM[LLM Provider<br/>OpenAI/Gemini/OpenRouter]
        Voice[Voice Services<br/>Speech-to-Text/TTS]
        Vision[Vision Services<br/>Image Analysis]
        Search[Web Search<br/>Real-time Data]
    end

    subgraph "Infrastructure"
        PostgreSQL[(PostgreSQL<br/>Chat History)]
        Redis[(Redis<br/>Cache & Sessions)]
        GCP[GCP Cloud Run<br/>Auto-scaling]
    end

    Web --> LLM
    Telegram --> LLM
    API --> LLM
    
    LLM --> Voice
    LLM --> Vision
    LLM --> Search
    
    LLM --> PostgreSQL
    LLM --> Redis
    
    Web --> GCP
    Telegram --> GCP
    API --> GCP
```

## 🚀 Quick Start (3 Commands)

```bash
# 1. Clone & setup
git clone <your-repo-url> khmer-chatbot-ai
cd khmer-chatbot-ai

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys (see Configuration section)

# 3. Start everything
docker-compose up --build

# 🎉 Services ready at:
# - Web: http://localhost:3000
# - API: http://localhost:8000
# - Docs: http://localhost:8000/docs
# - Monitoring: http://localhost:9090
```

## ⚙️ Configuration

### **Environment Variables (.env)**
```bash
# Required: Copy from .env.example
cp .env.example .env

# Key variables to configure:
OPENAI_API_KEY=sk-your-openai-key-here
GEMINI_API_KEY=your-gemini-key-here
FIREBASE_PROJECT_ID=your-firebase-project
DATABASE_URL=postgresql://user:pass@localhost:5432/khmer_chatbot
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
```

### **Service Configuration (config/*.yaml)**
```yaml
# config/default.yaml
app:
  name: "Khmer AI Chatbot"
  version: "1.0.0"
  
rate_limits:
  free_tier: 60   # requests per minute
  pro_tier: 120   # requests per minute
  
providers:
  openai:
    models: ["gpt-4o-mini", "gpt-4o"]
  gemini:
    models: ["gemini-1.5-flash", "gemini-1.5-pro"]
```

## 🛠️ Common Development Tasks

### **Run Individual Services**
```bash
# Backend only
cd apps/backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend only
cd apps/web
npm install
npm run dev

# Telegram bot only
cd apps/telegram-bot
pip install -r requirements.txt
python bot.py
```

### **Run Tests**
```bash
# All tests
./scripts/test.sh

# Expected output:
# ✅ Backend tests: 45 passed, 2 skipped
# ✅ Frontend tests: 12 passed
# ✅ Load tests: p95=245ms < 300ms budget
# ✅ Coverage: 78% (passes 70% threshold)

# Specific test suites
./scripts/test.sh --unit        # Unit tests only
./scripts/test.sh --integration # Integration tests
./scripts/test.sh --load        # Load tests with k6
```

### **Code Formatting**
```bash
# Format all code
./scripts/format.sh

# Manual formatting
black apps/backend/app/
isort apps/backend/app/
npx prettier --write apps/web/

# Expected output:
# ✨ All files formatted successfully
```

## 🚀 Deployment

### **One-Command Deployment**
```bash
# Deploy to Cloud Run
./scripts/deploy_cloud_run.sh production

# Expected output:
# 🚀 Building image... done
# 🚀 Deploying to Cloud Run... done
# 🚀 Service URL: https://khmer-chatbot-xxxxx.a.run.app
# 🚀 Database migrated... done
# 🚀 Health check passed... done
```

### **Manual Cloud Run Deployment**
```bash
# Build and push
gcloud builds submit --tag gcr.io/$PROJECT_ID/khmer-chatbot

# Deploy
gcloud run deploy khmer-chatbot \
  --image gcr.io/$PROJECT_ID/khmer-chatbot \
  --platform managed \
  --region asia-southeast1 \
  --allow-unauthenticated
```

## 🔒 Security Posture

**Security is built-in, not bolt-on:**

- **🔐 Authentication**: JWT tokens + Firebase Auth
- **🛡️ Authorization**: Role-based access control
- **🚫 Secrets**: Never in code, GCP Secret Manager in prod
- **⚡ Rate Limiting**: Per-user limits with Redis
- **🔍 Validation**: Input sanitization + schema validation
- **📊 Monitoring**: Security events logged to SIEM

**📋 Complete security checklist**: [docs/security-checklist.md](docs/security-checklist.md)

## 📊 Monitoring & Observability

```bash
# Check service health
curl http://localhost:8000/health
# {"status": "healthy", "timestamp": "2024-01-13T14:30:00Z"}

# View metrics
curl http://localhost:8000/metrics
# khmer_chatbot_requests_total 1234
# khmer_chatbot_response_time_seconds 0.245
```

## 🗺️ Tech Stack & Services Map

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | Next.js 14, React, TypeScript | Web interface |
| **Backend** | FastAPI, Python 3.11, async/await | REST API |
| **AI Engine** | OpenAI, Gemini, OpenRouter | LLM providers |
| **Database** | PostgreSQL 15, asyncpg | Data persistence |
| **Cache** | Redis, aioredis | Session & rate limiting |
| **Queue** | Celery, Redis | Background tasks |
| **Storage** | Google Cloud Storage | File uploads |
| **Monitoring** | Prometheus, Grafana | Metrics & alerts |
| **Deployment** | Docker, Cloud Run | Scalable hosting |

## 🗺️ Roadmap

| Phase | Features | Timeline |
|-------|----------|----------|
| **Phase 1** ✅ | Basic chat, voice, web interface | Complete |
| **Phase 2** 🚧 | Mobile app, advanced analytics | Q1 2024 |
| **Phase 3** 📅 | WhatsApp integration, enterprise features | Q2 2024 |
| **Phase 4** 🎯 | Offline mode, local LLM support | Q3 2024 |

## 🤝 Contributing

**Ready to contribute? Here's your path:**

1. **Read the docs**: [docs/instructions.md](docs/instructions.md)
2. **Set up locally**: Follow the Quick Start above
3. **Pick an issue**: Check GitHub issues labeled `good-first-issue`
4. **Create PR**: Follow our PR template
5. **Get reviewed**: Automated tests + code review

**Contribution areas:**
- 🐛 Bug fixes
- ✨ New features
- 📚 Documentation
- 🧪 Testing improvements
- 🎨 UI/UX enhancements

## 📞 Support & Community

- **💬 Discord**: [Join our community](https://discord.gg/khmer-ai)
- **📧 Email**: support@khmer-chatbot.ai
- **🐛 Issues**: [GitHub Issues](https://github.com/your-org/khmer-chatbot-ai/issues)
- **📖 Docs**: [Full documentation](docs/)

---

**Built with ❤️ for the Khmer community**
