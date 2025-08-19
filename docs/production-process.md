# 🚀 Khmer AI Chatbot - Production Process Guide

Complete guide for production deployments, releases, and incident management.

## 🌳 Branch Strategy & Versioning

### **Git Flow with Semantic Versioning**

```
main (production)
├── release/v1.2.0 (release candidate)
├── develop (integration)
├── feature/khmer-tts-support
├── fix/auth-token-validation
└── hotfix/security-patch
```

### **Branch Rules**
```bash
# Branch naming conventions
feature/{ticket-id}-{description}  # New features
fix/{ticket-id}-{description}      # Bug fixes
hotfix/{ticket-id}-{description}   # Critical fixes
release/{version}                 # Release candidates

# Semantic versioning
MAJOR.MINOR.PATCH
1.2.3 = 1 (major), 2 (minor), 3 (patch)
```

### **Version Tagging**
```bash
# Create release branch
git checkout develop
git pull origin develop
git checkout -b release/v1.2.0

# Update version files
./scripts/bump-version.sh 1.2.0

# Tag release
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```

## 🌍 Environment Strategy

| Environment | Purpose | URL Pattern | Database |
|-------------|---------|-------------|----------|
| **Local** | Development | `localhost:*` | Local PostgreSQL |
| **Staging** | Pre-production testing | `staging.khmer-chatbot.ai` | Staging DB |
| **Production** | Live service | `khmer-chatbot.ai` | Production DB |

### **Promotion Gates**
```bash
# Local → Staging
./scripts/promote.sh staging
# Requirements: All tests pass, security scan clean

# Staging → Production
./scripts/promote.sh production
# Requirements: Load test pass, manual approval, 24h staging soak
```

## 🔄 CI/CD Pipeline

### **GitHub Actions Workflow** (`.github/workflows/ci.yml`)

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [develop, release/*, main]
  pull_request:
    branches: [develop, release/*, main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install lint tools
        run: |
          pip install black isort ruff
      - name: Lint Python
        run: |
          black --check apps/backend/app/
          isort --check-only apps/backend/app/
          ruff apps/backend/app/
      - name: Lint JavaScript
        run: |
          cd apps/web && npm ci
          npm run lint

  unit-tests:
    runs-on: ubuntu-latest
    needs: lint
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Run unit tests
        run: |
          cd apps/backend
          pip install -r requirements.txt
          pytest tests/unit/ -v --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./apps/backend/coverage.xml

  integration-tests:
    runs-on: ubuntu-latest
    needs: unit-tests
    steps:
      - uses: actions/checkout@v4
      - name: Build test environment
        run: |
          docker-compose -f docker-compose.test.yml build
          docker-compose -f docker-compose.test.yml up --abort-on-container-exit

  build-and-push:
    runs-on: ubuntu-latest
    needs: integration-tests
    if: github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/heads/release/')
    steps:
      - uses: actions/checkout@v4
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      - name: Login to GCR
        uses: docker/login-action@v2
        with:
          registry: gcr.io
          username: _json_key
          password: ${{ secrets.GCP_SA_KEY }}
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: |
            gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot:${{ github.sha }}
            gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot:latest

  deploy-staging:
    runs-on: ubuntu-latest
    needs: build-and-push
    if: github.ref == 'refs/heads/develop'
    environment: staging
    steps:
      - name: Deploy to staging
        run: |
          gcloud run deploy khmer-chatbot-staging \
            --image gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot:${{ github.sha }} \
            --region asia-southeast1 \
            --platform managed

  deploy-production:
    runs-on: ubuntu-latest
    needs: build-and-push
    if: startsWith(github.ref, 'refs/heads/release/')
    environment: production
    steps:
      - name: Deploy to production
        run: |
          gcloud run deploy khmer-chatbot \
            --image gcr.io/${{ secrets.GCP_PROJECT }}/khmer-chatbot:${{ github.sha }} \
            --region asia-southeast1 \
            --platform managed
```

## ✅ Release Checklist

### **Pre-Release Checklist**
```bash
# 1. Version bump
./scripts/bump-version.sh 1.2.0

# 2. Database migrations
alembic upgrade head
alembic history --verbose

# 3. Security scan
docker run --rm -v $(pwd):/app \
  securecodewarrior/docker-security-scan \
  --severity-threshold medium

# 4. Load test gates
k6 run testing/load-test.js
# Expected: p95 < 300ms, error rate < 1%

# 5. Configuration diff
./scripts/config-diff.sh staging production

# 6. Secrets verification
./scripts/verify-secrets.sh production
```

### **Release Checklist Template**
```markdown
## Release v1.2.0 Checklist

### Code Quality
- [ ] All tests passing (unit, integration, e2e)
- [ ] Code coverage ≥ 70%
- [ ] Security scan clean
- [ ] Performance benchmarks met

### Database
- [ ] Migrations tested on staging
- [ ] Database backup created
- [ ] Migration rollback tested

### Configuration
- [ ] Environment variables documented
- [ ] Configuration changes reviewed
- [ ] Secrets rotated if needed

### Deployment
- [ ] Staging deployment successful
- [ ] Load test passed
- [ ] Health checks passing
- [ ] Manual approval received
```

## 🔄 Rollback Plan

### **Automated Rollback**
```bash
# Immediate rollback script
./scripts/rollback.sh production v1.1.9

# Expected output:
# 🔄 Rolling back to v1.1.9...
# ✅ Previous image deployed
# ✅ Database backup restored
# ✅ Health checks passing
# ✅ Rollback complete
```

### **Rollback Strategies**

```bash
# 1. Image rollback
gcloud run deploy khmer-chatbot \
  --image gcr.io/$PROJECT/khmer-chatbot:v1.1.9 \
  --region asia-southeast1

# 2. Database rollback
pg_restore --clean --no-owner \
  -h $DB_HOST -U $DB_USER \
  -d khmer_chatbot \
  backups/pre-release-$(date +%Y%m%d).dump

# 3. Feature flag rollback
./scripts/toggle-feature.sh khmer-tts-support off
```

### **Feature Flag Management**
```yaml
# config/features.yaml
features:
  khmer-tts-support:
    enabled: true
    rollout_percentage: 100
    rollback_on_failure: true
  
  image-analysis:
    enabled: true
    rollout_percentage: 50
    rollback_on_failure: true
```

## 🚨 Incident Response

### **Severity Levels**

| Level | Description | Response Time | Examples |
|-------|-------------|---------------|----------|
| **SEV 1** | Critical | < 15 min | Service down, data loss |
| **SEV 2** | High | < 1 hour | Major feature broken |
| **SEV 3** | Medium | < 4 hours | Minor feature degradation |
| **SEV 4** | Low | < 24 hours | Documentation issues |

### **Incident Response Runbook**

```bash
# 1. Acknowledge incident
./scripts/incident-start.sh "SEV 1: Service down"

# 2. Assess impact
./scripts/check-health.sh
./scripts/check-metrics.sh

# 3. Mitigate
./scripts/emergency-scale.sh up 5
./scripts/toggle-feature.sh problematic-feature off

# 4. Communicate
./scripts/notify-slack.sh "Incident SEV 1: Service restored"

# 5. Post-incident
./scripts/incident-close.sh --postmortem
```

### **On-Call Schedule**
```yaml
# .github/oncall-schedule.yml
schedule:
  - name: "Week 1"
    primary: "alice@company.com"
    secondary: "bob@company.com"
    escalation: "manager@company.com"
  - name: "Week 2"
    primary: "charlie@company.com"
    secondary: "diana@company.com"
    escalation: "manager@company.com"
```

### **Postmortem Template**
```markdown
# Incident Postmortem: [Title]

## Incident Summary
- **Date**: 2024-01-13
- **Duration**: 45 minutes
- **Severity**: SEV 1
- **Impact**: 5000 users affected

## Timeline
- 14:30 - Issue first detected
- 14:35 - Incident declared
- 14:40 - Root cause identified
- 14:45 - Fix deployed
- 15:15 - Service fully restored

## Root Cause
Database connection pool exhaustion due to slow query

## Action Items
- [ ] Add connection pool monitoring
- [ ] Implement query timeout alerts
- [ ] Increase connection pool size
```

## 📊 Observability & SLOs

### **Service Level Objectives**

| Metric | SLO Target | Alert Threshold |
|--------|------------|-----------------|
| **Availability** | 99.9% | < 99.5% |
| **Latency (p95)** | 300ms | > 400ms |
| **Error Rate** | < 1% | > 2% |
| **Database Connections** | < 80% | > 90% |

### **Monitoring Setup**

```yaml
# monitoring/alerts.yaml
alerts:
  - name: "HighErrorRate"
    condition: "error_rate > 2%"
    duration: "5m"
    severity: "warning"
    
  - name: "HighLatency"
    condition: "p95_latency > 400ms"
    duration: "5m"
    severity: "warning"
    
  - name: "ServiceDown"
    condition: "availability < 99%"
    duration: "1m"
    severity: "critical"
```

### **Alert Commands**
```bash
# Check service health
kubectl get pods -l app=khmer-chatbot

# Check metrics
gcloud monitoring read \
  "custom.googleapis.com/khmer_chatbot/availability" \
  --time-frame=1h

# Check logs
gcloud logging read \
  "resource.type=cloud_run_revision AND resource.labels.service_name=khmer-chatbot" \
  --limit=50
```

### **Log Aggregation**
```bash
# Centralized logging setup
./scripts/setup-logging.sh

# Query logs
./scripts/query-logs.sh "error" --since=1h
./scripts/query-logs.sh "latency>300" --since=30m
```

### **Dashboard URLs**
- **Grafana**: https://grafana.khmer-chatbot.ai/d/production
- **Prometheus**: https://prometheus.khmer-chatbot.ai
- **Cloud Run**: https://console.cloud.google.com/run

## 📋 Quick Reference Commands

### **Daily Operations**
```bash
# Check service health
./scripts/health-check.sh

# View current version
./scripts/current-version.sh

# Check deployment status
./scripts/deployment-status.sh

# Emergency contact
./scripts/escalate.sh "SEV 1 incident"
```

### **Weekly Tasks**
```bash
# Security scan
./scripts/security-scan.sh

# Performance review
./scripts/performance-review.sh

# Backup verification
./scripts/verify-backups.sh

# Dependency updates
./scripts/update-dependencies.sh
```

---

**Remember**: Always test rollback procedures before they're needed!
