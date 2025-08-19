# Testing Guide

Comprehensive testing documentation for Khmer AI Chatbot platform.

## 🧪 Test Categories

### 1. Backend Unit Tests
**Location:** `apps/backend/tests/`

#### Health Endpoint Tests
```bash
# Run health endpoint tests only
cd apps/backend
poetry run pytest tests/test_health.py -v

# Run with coverage
poetry run pytest tests/test_health.py --cov=app --cov-report=html
```

**Tests cover:**
- ✅ `/health` endpoint returns 200 OK
- ✅ `/metrics` endpoint returns 200 OK
- ✅ Database connectivity checks
- ✅ Response format validation
- ✅ Response time validation

#### Chat Endpoint Tests
```bash
# Run chat endpoint tests only
cd apps/backend
poetry run pytest tests/test_chat.py -v

# Run specific test cases
poetry run pytest tests/test_chat.py::TestChatEndpoint::test_chat_happy_path -v
```

**Tests cover:**
- ✅ Happy path: successful chat completion
- ✅ Rate limiting functionality
- ✅ Authentication requirements
- ✅ Khmer language support
- ✅ Error handling for invalid payloads
- ✅ Token usage tracking

### 2. Frontend E2E Tests
**Location:** `apps/frontend/tests/e2e/`

#### Playwright E2E Tests
```bash
# Install Playwright dependencies
cd apps/frontend
npm install -D @playwright/test
npx playwright install

# Run all E2E tests
npm run test:e2e

# Run specific test file
npm run test:e2e -- chat.spec.ts

# Run in headed mode for debugging
npm run test:e2e -- --headed --debug

# Run on specific browser
npm run test:e2e -- --project=chromium
```

**Tests cover:**
- ✅ Chat page renders correctly
- ✅ Language toggle between Khmer/English
- ✅ Message submission functionality
- ✅ Khmer language chat support
- ✅ Error handling and display
- ✅ Mobile responsiveness
- ✅ Accessibility compliance

### 3. Load Tests
**Location:** `tests/load/`

#### K6 Load Tests
```bash
# Install K6
# macOS: brew install k6
# Ubuntu: sudo apt-get install k6
# Windows: choco install k6

# Run smoke test (30s ramp to 20 RPS)
k6 run tests/load/k6-chat-smoke.js

# Run with custom parameters
k6 run --vus=5 --duration=2m tests/load/k6-chat-smoke.js

# Run with environment variables
BASE_URL=https://api.yourapp.com \
AUTH_TOKEN=your-token \
k6 run tests/load/k6-chat-smoke.js

# Run in cloud mode
k6 cloud tests/load/k6-chat-smoke.js
```

**Test scenarios:**
- ✅ 30-second ramp-up to 20 RPS
- ✅ Khmer language messages
- ✅ Error handling and metrics
- ✅ Response time validation
- ✅ Success rate monitoring

## 🚀 Quick Start Commands

### Run All Tests
```bash
# Using the comprehensive test script
./scripts/test.sh

# With specific options
./scripts/test.sh --coverage --verbose
./scripts/test.sh --unit-only
./scripts/test.sh --skip-e2e
```

### Run Individual Test Suites

#### Backend Tests
```bash
# All backend tests
./scripts/test.sh --backend-tests

# Specific test files
cd apps/backend
poetry run pytest tests/test_health.py -v
poetry run pytest tests/test_chat.py -v

# With coverage
cd apps/backend
poetry run pytest tests/ --cov=app --cov-report=html
```

#### Frontend Tests
```bash
# All frontend tests
./scripts/test.sh --frontend-tests

# E2E tests only
cd apps/frontend
npm run test:e2e

# Component tests
npm run test:unit
```

#### Load Tests
```bash
# Performance tests
./scripts/test.sh --performance

# Smoke test
k6 run tests/load/k6-chat-smoke.js

# Load test scenario
k6 run tests/load/k6-chat-smoke.js --env SCENARIO=loadTest
```

## 🔧 Environment Setup

### Backend Testing Environment
```bash
# Setup backend testing environment
cd apps/backend
poetry install --with dev
poetry run pytest --version

# Set test environment variables
cp .env.example .env.test
# Edit .env.test with test configurations
```

### Frontend Testing Environment
```bash
# Setup frontend testing environment
cd apps/frontend
npm install

# Install Playwright browsers
npx playwright install

# Verify installation
npx playwright --version
```

### Load Testing Environment
```bash
# Install K6
# macOS
brew install k6

# Ubuntu
sudo apt-get update && sudo apt-get install k6

# Windows
choco install k6

# Verify installation
k6 version
```

## 📊 Test Reports

### Backend Coverage Reports
```bash
# Generate HTML coverage report
cd apps/backend
poetry run pytest tests/ --cov=app --cov-report=html

# Open coverage report
open htmlcov/index.html
```

### Frontend Test Reports
```bash
# Generate Playwright report
cd apps/frontend
npm run test:e2e -- --reporter=html

# Open report
npx playwright show-report
```

### Load Test Reports
```bash
# Generate HTML report
k6 run --out=html=report.html tests/load/k6-chat-smoke.js

# View report
open report.html
```

## 🎯 Test Configuration

### Backend Test Configuration
```bash
# Environment variables for testing
export TESTING=true
export DATABASE_URL=sqlite:///test.db
export REDIS_URL=redis://localhost:6379/1
export LLM_PROVIDER=dummy
```

### Frontend Test Configuration
```bash
# Playwright configuration
export PLAYWRIGHT_BASE_URL=http://localhost:3000
export TEST_USER_EMAIL=test@example.com
export TEST_USER_PASSWORD=test123
```

### Load Test Configuration
```bash
# K6 environment variables
export BASE_URL=http://localhost:8000
export AUTH_TOKEN=test-token
export TARGET_RPS=20
export RAMP_UP_DURATION=30s
```

## 🔍 Debugging Tests

### Backend Debugging
```bash
# Run with verbose output
poetry run pytest tests/test_chat.py -v -s

# Run specific test with debugging
poetry run pytest tests/test_chat.py::TestChatEndpoint::test_chat_happy_path -v --pdb

# Run with coverage debugging
poetry run pytest tests/ --cov=app --cov-report=term-missing --cov-branch
```

### Frontend Debugging
```bash
# Run in debug mode
npm run test:e2e -- --debug

# Run with video recording
npm run test:e2e -- --video=on

# Run with trace viewer
npm run test:e2e -- --trace=on
```

### Load Test Debugging
```bash
# Run with verbose logging
k6 run --verbose tests/load/k6-chat-smoke.js

# Run with debug output
k6 run --env DEBUG=true tests/load/k6-chat-smoke.js

# Run with custom ramp
k6 run --vus=1 --iterations=10 tests/load/k6-chat-smoke.js
```

## 📈 Performance Benchmarks

### Backend Performance Targets
- Health endpoint: < 100ms response time
- Chat endpoint: < 2s response time
- Rate limiting: 100 requests/minute per user

### Frontend Performance Targets
- Page load: < 3 seconds
- Chat response: < 2 seconds
- Language toggle: < 500ms

### Load Test Targets
- Smoke test: 30s ramp to 20 RPS
- Load test: 5 minutes at 20 RPS
- Stress test: 100 RPS for 10 minutes

## 🚨 Troubleshooting

### Common Issues

#### Backend Tests
```bash
# Database connection issues
export DATABASE_URL=sqlite:///test.db
poetry run pytest tests/test_health.py -v

# Missing dependencies
poetry install --with dev
```

#### Frontend Tests
```bash
# Playwright browser issues
npx playwright install chromium
npx playwright install-deps

# Port conflicts
lsof -ti:3000 | xargs kill -9
```

#### Load Tests
```bash
# Service unavailable
export BASE_URL=http://localhost:8000
k6 run tests/load/k6-chat-smoke.js

# Authentication issues
export AUTH_TOKEN=valid-token
```

## 🔄 CI/CD Integration

### GitHub Actions
All tests are integrated into the CI/CD pipeline:
- Backend tests run on every PR
- Frontend E2E tests run on every PR
- Load tests run on main branch
- Security scans run on every PR

### Local Development
```bash
# Pre-commit hooks
./scripts/test.sh --unit-only

# Before pushing
./scripts/test.sh --coverage
```
