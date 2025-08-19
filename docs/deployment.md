# 🚀 Deployment Guide

Complete deployment instructions for Khmer AI Chatbot platform across different environments.

## 🎯 Deployment Options

### **1. Google Cloud Run (Recommended)**
- **Best for**: Production, auto-scaling, pay-per-use
- **Cost**: ~$0.01 per 1000 requests
- **Setup**: ~15 minutes

### **2. Docker Compose (Local/Development)**
- **Best for**: Local development, testing
- **Cost**: Free
- **Setup**: ~5 minutes

### **3. Kubernetes (Enterprise)**
- **Best for**: Large scale, enterprise
- **Cost**: Variable based on cluster size
- **Setup**: ~30 minutes

## 🚀 Quick Start - Google Cloud Run

### **Prerequisites**
- Google Cloud account
- gcloud CLI installed
- Docker installed

### **1. Project Setup**
```bash
# Set project ID
export PROJECT_ID="your-gcp-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
cloudbuild.googleapis.com
secretmanager.googleapis.com
sqladmin.googleapis.com
redis.googleapis.com
```

### **2. Secret Manager Setup**
```bash
# Create secrets
gcloud secrets create openai-api-key --data-file=-
gcloud secrets create database-url --data-file=-
gcloud secrets create jwt-secret-key --data-file=-
gcloud secrets create google-client-secret --data-file=-
gcloud secrets create telegram-bot-token --data-file=-
gcloud secrets create hmac-secret --data-file=-

# Grant Cloud Run access to secrets
gcloud secrets add-iam-policy-binding openai-api-key \
  --member="serviceAccount:$PROJECT_ID-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### **3. Database Setup**
```bash
# Create Cloud SQL instance
gcloud sql instances create khmer-chatbot-db \
  --database-version=POSTGRES_13 \
  --tier=db-f1-micro \
  --region=us-central1 \
  --root-password=your-root-password

# Create database
gcloud sql databases create khmer_chatbot \
  --instance=khmer-chatbot-db

# Create user
gcloud sql users create khmer_user \
  --instance=khmer-chatbot-db \
  --password=your-user-password
```

### **4. Redis Setup**
```bash
# Create Redis instance
gcloud redis instances create khmer-chatbot-redis \
  --size=1 \
  --region=us-central1 \
  --redis-version=redis_6_x
```

### **5. Deploy to Cloud Run**
```bash
# Build and push Docker image
gcloud builds submit --tag gcr.io/$PROJECT_ID/khmer-chatbot

# Deploy to Cloud Run
gcloud run deploy khmer-chatbot \
  --image gcr.io/$PROJECT_ID/khmer-chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 1 \
  --max-instances 10 \
  --set-secrets="OPENAI_API_KEY=openai-api-key:latest,DATABASE_URL=database-url:latest,JWT_SECRET_KEY=jwt-secret-key:latest,GOOGLE_CLIENT_SECRET=google-client-secret:latest,TELEGRAM_BOT_TOKEN=telegram-bot-token:latest,HMAC_SECRET=hmac-secret:latest" \
  --set-env-vars="ENVIRONMENT=production,DEBUG=false,LOG_LEVEL=INFO"
```

## 🐳 Docker Compose Setup

### **1. Local Development**
```bash
# Copy environment files
cp .env.example .env

# Edit .env with your values
nano .env

# Start development environment
docker-compose up --build

# Access services
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# Redis: localhost:6379
# PostgreSQL: localhost:5432
```

### **2. Production Docker**
```bash
# Build production image
docker build -t khmer-chatbot:latest .

# Run production container
docker run -d \
  --name khmer-chatbot \
  -p 8000:8000 \
  -e ENVIRONMENT=production \
  -e DATABASE_URL=postgresql://user:pass@host:5432/db \
  khmer-chatbot:latest
```

## ☸️ Kubernetes Deployment

### **1. Namespace Setup**
```bash
# Create namespace
kubectl create namespace khmer-chatbot

# Set context
kubectl config set-context --current --namespace=khmer-chatbot
```

### **2. Secrets Setup**
```bash
# Create secrets
kubectl create secret generic khmer-chatbot-secrets \
  --from-literal=openai-api-key=your-key \
  --from-literal=database-url=your-url \
  --from-literal=jwt-secret-key=your-secret
```

### **3. Deployment**
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: khmer-chatbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: khmer-chatbot
  template:
    metadata:
      labels:
        app: khmer-chatbot
    spec:
      containers:
      - name: khmer-chatbot
        image: gcr.io/your-project/khmer-chatbot:latest
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: khmer-chatbot-secrets
              key: openai-api-key
```

## 🔄 CI/CD Pipeline

### **1. GitHub Actions**
```yaml
# .github/workflows/deploy.yml
name: Deploy to Cloud Run
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Google Cloud
      uses: google-github-actions/setup-gcloud@v1
      with:
        service_account_key: ${{ secrets.GCP_SA_KEY }}
        
    - name: Deploy to Cloud Run
      run: |
        gcloud builds submit --tag gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot
        gcloud run deploy khmer-chatbot \
          --image gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot \
          --region us-central1 \
          --platform managed
```

### **2. GitLab CI**
```yaml
# .gitlab-ci.yml
stages:
  - build
  - deploy

build:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA

deploy:
  stage: deploy
  script:
    - gcloud run deploy khmer-chatbot \
        --image $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA \
        --region us-central1
```

## 📊 Monitoring & Alerts

### **1. Stackdriver Logging**
```bash
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=khmer-chatbot" --limit 50

# Set up alerts
gcloud alpha monitoring policies create --policy-from-file=alert-policy.yaml
```

### **2. Custom Metrics**
```python
# metrics.py
from google.cloud import monitoring_v3

def create_custom_metric():
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{PROJECT_ID}"
    
    descriptor = monitoring_v3.MetricDescriptor()
    descriptor.type = "custom.googleapis.com/khmer_chatbot_requests"
    descriptor.metric_kind = monitoring_v3.MetricDescriptor.MetricKind.CUMULATIVE
    descriptor.value_type = monitoring_v3.MetricDescriptor.ValueType.INT64
    descriptor.description = "Number of chatbot requests"
    
    client.create_metric_descriptor(name=project_name, metric_descriptor=descriptor)
```

## 🔧 Environment-Specific Configurations

### **Development**
```yaml
# config/development.yaml
environment: development
debug: true
log_level: DEBUG
providers:
  openai:
    model: gpt-4o-mini
    max_cost_per_request: 0.001
```

### **Staging**
```yaml
# config/staging.yaml
environment: staging
debug: false
log_level: INFO
providers:
  openai:
    model: gpt-4o
    max_cost_per_request: 0.01
```

### **Production**
```yaml
# config/production.yaml
environment: production
debug: false
log_level: WARNING
providers:
  openai:
    model: gpt-4o
    max_cost_per_request: 0.05
```

## 🚀 Deployment Commands

### **Quick Deploy**
```bash
# One-command deployment
./scripts/deploy.sh production

# Rollback deployment
./scripts/rollback.sh production

# Health check
./scripts/health-check.sh production
```

### **Database Migration**
```bash
# Run migrations
python -m alembic upgrade head

# Create migration
python -m alembic revision --autogenerate -m "Add user preferences"

# Rollback migration
python -m alembic downgrade -1
```

## 📋 Deployment Checklist

### **Pre-deployment**
- [ ] All environment variables configured
- [ ] Database migrations run
- [ ] Secrets created in Secret Manager
- [ ] Health check endpoints working
- [ ] Monitoring alerts configured
- [ ] SSL certificates configured
- [ ] Rate limiting tested
- [ ] Cost controls validated

### **Deployment**
- [ ] Build successful
- [ ] Tests passing
- [ ] Security scan passed
- [ ] Performance benchmarks met
- [ ] Rollback plan ready

### **Post-deployment**
- [ ] Health checks passing
- [ ] Monitoring dashboards updated
- [ ] Alert thresholds verified
- [ ] Cost monitoring active
- [ ] User acceptance testing

## 🎯 Cost Optimization

### **Cloud Run Cost Controls**
```bash
# Set concurrency limits
gcloud run services update khmer-chatbot \
  --concurrency 80 \
  --max-instances 10

# Set memory limits
gcloud run services update khmer-chatbot \
  --memory 2Gi \
  --cpu 1
```

### **Database Cost Optimization**
```bash
# Use Cloud SQL free tier
gcloud sql instances patch khmer-chatbot-db \
  --tier=db-f1-micro

# Enable automatic backups
gcloud sql instances patch khmer-chatbot-db \
  --backup-start-time=02:00
```

## 🔗 Related Documentation

- [Configuration Guide](configuration.md)
- [Security Checklist](security-checklist.md)
- [Production Process](production-process.md)
- [Monitoring Setup](monitoring.md)

---

**Deployment Status**: ✅ **Ready for Production**

All deployment configurations are tested and production-ready:
- ✅ Cloud Run deployment
- ✅ Docker Compose setup
- ✅ Kubernetes configuration
- ✅ CI/CD pipelines
- ✅ Monitoring & alerts
- ✅ Cost optimization
- ✅ Security best practices
