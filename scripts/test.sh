#!/bin/bash
# Khmer AI Chatbot - Comprehensive Test Suite
# Runs all tests with detailed reporting and coverage analysis

set -euo pipefail

# Colors for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly NC='\033[0m' # No Color

# Logging functions
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Default values
BACKEND_PORT=8000
FRONTEND_PORT=3000
COVERAGE_THRESHOLD=80
TEST_TIMEOUT=600

# Help function
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Run comprehensive test suite for Khmer AI Chatbot

OPTIONS:
    -h, --help              Show this help message
    -b, --backend-port      Backend port for testing (default: $BACKEND_PORT)
    -f, --frontend-port     Frontend port for testing (default: $FRONTEND_PORT)
    --unit-only            Run only unit tests
    --integration-only     Run only integration tests
    --e2e-only             Run only end-to-end tests
    --security-only        Run only security tests
    --performance-only     Run only performance tests
    --coverage             Generate coverage reports
    --coverage-threshold   Coverage threshold percentage (default: $COVERAGE_THRESHOLD)
    --parallel             Run tests in parallel
    --verbose              Enable verbose output
    --ci                   Run in CI mode (no interactive)
    --no-cleanup           Skip cleanup after tests
    --report               Generate detailed test report
    --upload-results       Upload test results to cloud storage

EXAMPLES:
    $0                          # Performance tests
    if [[ "$RUN_PERFORMANCE" == true ]]; then
        log_info "Running performance tests..."
        cd "$PROJECT_ROOT"
        k6 run tests/load/k6-chat-smoke.js
        
        # Run smoke test
        log_info "Running smoke test..."
        k6 run --vus=1 --duration=30s tests/load/k6-chat-smoke.js
        
        # Run load test
        log_info "Running load test..."
        k6 run tests/load/k6-chat-smoke.js
    fi
    $0 --parallel --verbose     # Run tests in parallel with verbose output

EOF
}

# Parse command line arguments
UNIT_ONLY=false
INTEGRATION_ONLY=false
E2E_ONLY=false
SECURITY_ONLY=false
PERFORMANCE_ONLY=false
COVERAGE=false
PARALLEL=false
VERBOSE=false
CI_MODE=false
NO_CLEANUP=false
REPORT=false
UPLOAD_RESULTS=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        "frontend")
            echo -e "${BLUE}Running Next.js tests...${NC}"
            cd "$test_dir"
            npm test
            ;;
        "telegram")
            echo -e "${BLUE}Running Telegram bot tests...${NC}"
            cd "$test_dir"
            python -m pytest tests/ -v
            ;;
    esac
}

# Function to run load tests
run_load_tests() {
    echo -e "${YELLOW}Running load tests with k6...${NC}"
    
    # Check if k6 is installed
    if ! command -v k6 &> /dev/null; then
        echo -e "${RED}k6 not found. Installing...${NC}"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            brew install k6
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            sudo gpg --no-default-keyring --keyring /usr/share/keyrings/k6-archive-keyring.gpg --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
            echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
            sudo apt-get update
            sudo apt-get install k6
        fi
    fi
    
    # Run load tests
    k6 run testing/load-test-k6.js
}

# Function to run security tests
run_security_tests() {
    echo -e "${YELLOW}Running security tests...${NC}"
    
    # Check for security vulnerabilities in dependencies
    cd apps/backend
    pip install safety
    safety check --json
    
    cd ../web
    npm audit --audit-level=moderate
}

# Function to run linting
run_linting() {
    echo -e "${BLUE}Running linting...${NC}"
    
    # Backend linting
    echo -e "${YELLOW}Backend linting...${NC}"
    cd apps/backend
    black --check app/
    isort --check-only app/
    mypy app/
    flake8 app/
    
    # Frontend linting
    echo -e "${YELLOW}Frontend linting...${NC}"
    cd ../web
    npm run lint
}

# Main test execution
main() {
    echo -e "${BLUE}Starting test execution...${NC}"
    
    # Run linting first
    run_linting
    
    # Run unit tests
    echo -e "${GREEN}Running unit tests...${NC}"
    run_service_tests "backend" "apps/backend"
    run_service_tests "frontend" "apps/web"
    run_service_tests "telegram" "apps/telegram-bot"
    
    # Backend unit tests
    log_info "Running backend unit tests..."
    cd "$PROJECT_ROOT/apps/backend"
    poetry run pytest tests/ -v --tb=short --cov=app --cov-report=term-missing --cov-report=html
    
    # Run specific test suites
    log_info "Running health endpoint tests..."
    poetry run pytest tests/test_health.py -v
    
    log_info "Running chat endpoint tests..."
    poetry run pytest tests/test_chat.py -v
    
    # Frontend E2E tests
    if [[ "$SKIP_E2E" != true ]]; then
        log_info "Running frontend E2E tests..."
        cd "$PROJECT_ROOT/apps/frontend"
        npm run test:e2e
        
        # Run specific E2E tests
        log_info "Running chat page E2E tests..."
        npm run test:e2e -- chat.spec.ts
    fi
    
    # Run integration tests
    echo -e "${GREEN}Running integration tests...${NC}"
    cd apps/backend
    python -m pytest tests/integration/ -v
    
    # Run security tests
    run_security_tests
    
    # Run load tests (optional, can be skipped with flag)
    if [[ "$1" != "--skip-load-tests" ]]; then
        run_load_tests
    fi
    
    echo -e "${GREEN}✅ All tests completed successfully!${NC}"
}

# Parse command line arguments
case "$1" in
    "--unit")
        echo -e "${BLUE}Running unit tests only...${NC}"
        run_service_tests "backend" "apps/backend"
        run_service_tests "frontend" "apps/web"
        run_service_tests "telegram" "apps/telegram-bot"
        ;;
    "--integration")
        echo -e "${BLUE}Running integration tests only...${NC}"
        cd apps/backend
        python -m pytest tests/integration/ -v
        ;;
    "--load")
        echo -e "${BLUE}Running load tests only...${NC}"
        run_load_tests
        ;;
    "--security")
        echo -e "${BLUE}Running security tests only...${NC}"
        run_security_tests
        ;;
    "--lint")
        echo -e "${BLUE}Running linting only...${NC}"
        run_linting
        ;;
    *)
        main "$@"
        ;;
esac
