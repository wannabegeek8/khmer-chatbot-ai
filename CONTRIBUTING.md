# 🤝 Contributing to Khmer AI Chatbot

Thank you for your interest in contributing to the Khmer AI Chatbot platform! This guide will help you set up your development environment and contribute effectively.

## 🚀 Development Environment Setup

### **Prerequisites**
- **Python 3.11+** for backend development
- **Node.js 20+** for frontend development
- **Docker & Docker Compose** for containerized development
- **Git** for version control
- **Make** (optional, for convenience commands)

### **1. Quick Setup (5 minutes)**
```bash
# Clone the repository
git clone <your-repo-url>
cd khmer-chatbot-ai

# Copy environment template
cp .env.example .env

# Install development tools
make setup-dev  # or follow manual steps below
```

### **2. Manual Setup**

#### **Backend Setup**
```bash
# Navigate to backend
cd apps/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run database migrations
alembic upgrade head

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### **Frontend Setup**
```bash
# Navigate to frontend
cd apps/frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Access frontend at http://localhost:3000
```

#### **Docker Development (Recommended)**
```bash
# Start all services
docker-compose up --build

# Access services:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Redis: localhost:6379
# - PostgreSQL: localhost:5432
```

### **3. IDE Setup**

#### **VS Code Extensions**
```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.black-formatter",
    "charliermarsh.ruff",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss",
    "ms-playwright.playwright"
  ]
}
```

#### **PyCharm/IntelliJ Setup**
- Import project as Python project
- Set interpreter to `apps/backend/venv`
- Configure Docker integration
- Install Node.js plugin for frontend

## 📋 Branch & PR Rules

### **Branch Naming Convention**
```
<type>/<scope>/<description>

Examples:
- feature/auth/google-oauth
- fix/api/rate-limiting
- docs/deployment/cloud-run
- refactor/backend/config-loader
```

### **Branch Types**
- **feature/**: New features
- **fix/**: Bug fixes
- **docs/**: Documentation updates
- **refactor/**: Code refactoring
- **test/**: Test improvements
- **chore/**: Build process or auxiliary tool changes

### **Pull Request Rules**

#### **Before Creating PR**
- [ ] Code follows project conventions
- [ ] All tests pass locally
- [ ] Documentation updated if needed
- [ ] Security checklist reviewed
- [ ] Performance impact assessed
- [ ] i18n considerations reviewed

#### **PR Template**
```markdown
## 📝 Description
Brief description of changes

## 🔗 Related Issues
Closes #123

## 🧪 Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## 📊 Performance Impact
- [ ] No performance regression
- [ ] Performance improvements documented

## 🔐 Security Checklist
- [ ] No sensitive data exposed
- [ ] Input validation implemented
- [ ] Rate limiting considered

## 🌍 i18n Checklist
- [ ] Khmer language support maintained
- [ ] RTL layout considerations
- [ ] Cultural context preserved

## 📋 Review Checklist
- [ ] Code follows conventions
- [ ] Tests are comprehensive
- [ ] Documentation is clear
- [ ] Security best practices followed
```

## 🎯 Commit Style (Conventional Commits)

We use **Conventional Commits** for consistent, readable commit messages.

### **Format**
```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

### **Types**
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc)
- **refactor**: Code refactoring
- **test**: Adding or modifying tests
- **chore**: Build process or auxiliary tool changes
- **perf**: Performance improvements
- **security**: Security-related changes

### **Examples**
```bash
# Good commits
feat(auth): add Google OAuth2 integration
fix(api): resolve rate limiting bypass vulnerability
docs(deployment): add Cloud Run setup instructions
refactor(backend): simplify configuration loader
test(auth): add unit tests for JWT validation
security(api): implement input sanitization for user data
perf(cache): add Redis caching for API responses

# Bad commits (avoid these)
fix stuff
update code
changes
```

### **Commit Message Guidelines**
- **Use present tense** ("add" not "added")
- **Use lowercase** for description
- **Keep subject line under 50 characters**
- **Add detailed body for complex changes**

## ✅ Code Review Checklist

### **🔍 Performance Review**
- [ ] **Database queries** are optimized (N+1 queries avoided)
- [ ] **Caching** is implemented where appropriate (Redis, in-memory)
- [ ] **API response times** are under 2 seconds
- [ ] **Memory usage** is reasonable for expected load
- [ ] **Async/await** is used for I/O operations
- [ ] **Database indexing** is considered for frequent queries

#### **Performance Testing**
```bash
# Run performance tests
pytest tests/performance/ -v

# Load testing with locust
locust -f tests/load/locustfile.py

# Database query analysis
python -m pytest tests/ --durations=10
```

### **🔐 Security Review**
- [ ] **Input validation** implemented for all user inputs
- [ ] **SQL injection** prevention (parameterized queries)
- [ ] **XSS prevention** (output encoding)
- [ ] **Rate limiting** implemented (per-user and global)
- [ ] **Authentication** tokens properly managed
- [ ] **Secrets** not hardcoded in source code
- [ ] **HTTPS** enforced in production

#### **Security Testing**
```bash
# Run security tests
pytest tests/security/ -v

# Security linting
bandit -r apps/backend/app/

# Dependency vulnerability scan
safety check
```

### **🧪 Test Coverage Review**
- [ ] **Unit tests** cover new functionality
- [ ] **Integration tests** verify component interactions
- [ ] **End-to-end tests** cover user workflows
- [ ] **Edge cases** are tested
- [ ] **Error scenarios** are tested
- [ ] **Test coverage** > 70% maintained

#### **Test Commands**
```bash
# Run all tests
make test

# Run specific test suite
pytest tests/unit/test_auth.py -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run integration tests
pytest tests/integration/ -v
```

### **🌍 i18n Review (Khmer Focus)**
- [ ] **Khmer language** support maintained
- [ ] **RTL layout** considerations implemented
- [ ] **Cultural context** preserved in translations
- [ ] **Date/time formatting** follows Khmer conventions
- [ ] **Currency formatting** uses Khmer Riel
- [ ] **Text direction** supports RTL when needed

#### **i18n Testing**
```bash
# Test Khmer translations
pytest tests/i18n/ -v

# Check for missing translations
python scripts/check_translations.py

# Test RTL layout
npm run test:rtl
```

## 🛠️ Running Linters & Tests Locally

### **Backend Development**
```bash
# Navigate to backend
cd apps/backend

# Install dev dependencies
pip install -r requirements-dev.txt

# Run linters
ruff check .                    # Linting
black --check .                # Formatting
isort --check-only .           # Import sorting

# Fix linting issues automatically
ruff check . --fix
black .
isort .

# Run tests with coverage
pytest tests/ -v --cov=app --cov-report=html

# Run specific test
pytest tests/unit/test_auth.py::test_login -v

# Run integration tests
docker-compose up -d postgres redis
pytest tests/integration/ -v
docker-compose down
```

### **Frontend Development**
```bash
# Navigate to frontend
cd apps/frontend

# Run linters
npm run lint                    # ESLint
npm run type-check             # TypeScript
npm run format:check           # Prettier

# Fix formatting issues
npm run format

# Run tests
npm run test                   # Unit tests
npm run test:e2e              # Playwright E2E tests

# Run specific test
npm run test -- --testNamePattern="Login"
```

### **Pre-commit Hooks**
```bash
# Install pre-commit hooks
pre-commit install

# Run all hooks manually
pre-commit run --all-files

# Skip hooks for WIP commits
SKIP=pre-commit git commit -m "WIP: work in progress"
```

### **Make Commands (Convenience)**
```bash
# Setup development environment
make setup-dev

# Run all tests
make test

# Run linting
make lint

# Run formatting
make format

# Run security checks
make security

# Run performance tests
make perf

# Clean up development environment
make clean
```

## 🎯 Development Workflow

### **1. Feature Development**
```bash
# Create feature branch
git checkout -b feature/auth/google-oauth

# Make changes
# ... develop feature ...

# Commit changes
git add .
git commit -m "feat(auth): add Google OAuth2 integration

- Implement OAuth2 flow with Google
- Add user profile synchronization
- Update tests for new auth flow
- Add i18n support for Khmer language"

# Push branch
git push origin feature/auth/google-oauth

# Create PR via GitHub UI
```

### **2. Code Review Process**
1. **Self-review** your changes
2. **Run tests** locally
3. **Check formatting** and linting
4. **Create PR** with detailed description
5. **Address review comments**
6. **Squash commits** if needed
7. **Merge after approval**

### **3. Release Process**
```bash
# Create release branch
git checkout -b release/v1.2.0

# Update version numbers
# ... update changelog ...

# Create release PR
git commit -m "chore(release): prepare v1.2.0 release

- Update version numbers
- Update changelog
- Finalize release notes"

# After approval, merge to main
git checkout main
git merge release/v1.2.0
git tag v1.2.0
git push origin v1.2.0
```

## 📞 Getting Help

### **Documentation**
- **Setup Guide**: `GETTING_STARTED.md`
- **Configuration**: `docs/configuration.md`
- **Deployment**: `docs/deployment.md`
- **Security**: `docs/security-checklist.md`

### **Support Channels**
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions
- **Slack**: #khmer-chatbot-dev
- **Email**: dev@khmer-chatbot.ai

### **Code Review Guidelines**
- **Be constructive** in feedback
- **Explain reasoning** for suggestions
- **Test changes** before reviewing
- **Consider performance** implications
- **Check security** implications
- **Verify i18n** considerations

---

**Happy coding!** 🚀

Remember: **Quality over quantity**. Every contribution makes Khmer AI Chatbot better for the Khmer community.
