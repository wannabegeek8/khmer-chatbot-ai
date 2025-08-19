#!/bin/bash
# 🚀 Khmer AI Chatbot - Development Environment Script
# Safe development environment with Docker Compose and hot reload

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
REDIS_PORT=6379
POSTGRES_PORT=5432

# Help function
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Start development environment with Docker Compose and hot reload

OPTIONS:
    -h, --help              Show this help message
    -b, --backend-port      Backend port (default: $BACKEND_PORT)
    -f, --frontend-port     Frontend port (default: $FRONTEND_PORT)
    -r, --redis-port        Redis port (default: $REDIS_PORT)
    -p, --postgres-port     PostgreSQL port (default: $POSTGRES_PORT)
    --no-docker            Skip Docker, run locally
    --skip-migrations      Skip database migrations
    --skip-seed            Skip database seeding
    --verbose              Enable verbose output

EXAMPLES:
    $0                          # Standard development setup
    $0 --backend-port 8001      # Use different backend port
    $0 --no-docker             # Run without Docker

EOF
}

# Parse command line arguments
NO_DOCKER=false
SKIP_MIGRATIONS=false
SKIP_SEED=false
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -b|--backend-port)
            BACKEND_PORT="$2"
            shift 2
            ;;
        -f|--frontend-port)
            FRONTEND_PORT="$2"
            shift 2
            ;;
        -r|--redis-port)
            REDIS_PORT="$2"
            shift 2
            ;;
        -p|--postgres-port)
            POSTGRES_PORT="$2"
            shift 2
            ;;
        --no-docker)
            NO_DOCKER=true
            shift
            ;;
        --skip-migrations)
            SKIP_MIGRATIONS=true
            shift
            ;;
        --skip-seed)
            SKIP_SEED=true
            shift
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        *)
            log_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Verbose logging
verbose_log() {
    [[ $VERBOSE == true ]] && log_info "$1"
}

# Check if port is available
check_port() {
    local port=$1
    local service=$2
    
    if lsof -i :$port >/dev/null 2>&1; then
        log_error "Port $port is already in use by $service"
        return 1
    fi
    return 0
}

# Check prerequisites
check_prerequisites() {
    log_info "🔍 Checking prerequisites..."
    
    # Check .env file
    if [[ ! -f "$PROJECT_ROOT/.env" ]]; then
        log_error ".env file not found. Please run ./scripts/bootstrap.sh first"
        exit 1
    fi
    
    # Check Docker if using Docker mode
    if [[ "$NO_DOCKER" == false ]]; then
        if ! command -v docker >/dev/null 2>&1; then
            log_error "Docker not found. Install Docker or use --no-docker"
            exit 1
        fi
        
        if ! command -v docker-compose >/dev/null 2>&1; then
            log_error "Docker Compose not found. Install docker-compose or use --no-docker"
            exit 1
        fi
    fi
    
    # Check port availability
    check_port $BACKEND_PORT "backend" || exit 1
    check_port $FRONTEND_PORT "frontend" || exit 1
    check_port $REDIS_PORT "redis" || exit 1
    check_port $POSTGRES_PORT "postgres" || exit 1
    
    log_success "Prerequisites check passed ✓"
}

# Setup Docker environment
setup_docker_env() {
    log_info "🐳 Setting up Docker development environment..."
    
    cd "$PROJECT_ROOT"
    
    # Create .env file if it doesn't exist
    if [[ ! -f ".env" ]]; then
        log_warning ".env file not found, copying from .env.example"
        cp .env.example .env
    fi
    
    # Export environment variables for Docker Compose
    export BACKEND_PORT=$BACKEND_PORT
    export FRONTEND_PORT=$FRONTEND_PORT
    export REDIS_PORT=$REDIS_PORT
    export POSTGRES_PORT=$POSTGRES_PORT
    
    log_success "Docker environment configured ✓"
}

# Start Docker services
start_docker_services() {
    log_info "🚀 Starting Docker services..."
    
    cd "$PROJECT_ROOT"
    
    # Pull latest images
    log_info "Pulling latest images..."
    docker-compose pull
    
    # Start services
    log_info "Starting services with hot reload..."
    docker-compose up --build
    
    log_success "Docker services started successfully ✓"
}

# Start local development
start_local_dev() {
    log_info "💻 Starting local development environment..."
    
    # Terminal 1: Backend
    log_info "Starting backend on port $BACKEND_PORT..."
    (
        cd "$PROJECT_ROOT/apps/backend"
        source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null
        uvicorn app.main:app --reload --host 0.0.0.0 --port $BACKEND_PORT
    ) &
    
    # Terminal 2: Frontend
    log_info "Starting frontend on port $FRONTEND_PORT..."
    (
        cd "$PROJECT_ROOT/apps/frontend"
        npm run dev -- --port $FRONTEND_PORT
    ) &
    
    # Terminal 3: Database (PostgreSQL)
    log_info "Starting PostgreSQL on port $POSTGRES_PORT..."
    (
        cd "$PROJECT_ROOT"
        postgres -D /usr/local/var/postgres -p $POSTGRES_PORT
    ) &
    
    # Terminal 4: Redis
    log_info "Starting Redis on port $REDIS_PORT..."
    (
        redis-server --port $REDIS_PORT
    ) &
    
    log_success "Local development services started ✓"
    
    # Wait for all services
    wait
}

# Database setup
setup_database() {
    if [[ "$SKIP_MIGRATIONS" == true ]]; then
        log_info "Skipping database migrations (--skip-migrations)"
        return 0
    fi
    
    log_info "🗄️ Setting up database..."
    
    if [[ "$NO_DOCKER" == false ]]; then
        # Wait for PostgreSQL to be ready
        log_info "Waiting for PostgreSQL to be ready..."
        timeout 60 bash -c 'until docker-compose exec postgres pg_isready -U postgres; do sleep 2; done'
        
        # Run migrations
        log_info "Running database migrations..."
        docker-compose exec backend alembic upgrade head
        
        # Seed database if requested
        if [[ "$SKIP_SEED" == false ]]; then
            log_info "Seeding database..."
            docker-compose exec backend python -m app.seed_data
        fi
    else
        # Local database setup
        log_info "Setting up local database..."
        
        # Check if PostgreSQL is running
        if ! pg_isready -h localhost -p $POSTGRES_PORT >/dev/null 2>&1; then
            log_error "PostgreSQL is not running on port $POSTGRES_PORT"
            exit 1
        fi
        
        # Run migrations
        cd "$PROJECT_ROOT/apps/backend"
        source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null
        alembic upgrade head
        
        # Seed database
        if [[ "$SKIP_SEED" == false ]]; then
            python -m app.seed_data
        fi
    fi
    
    log_success "Database setup completed ✓"
}

# Health checks
run_health_checks() {
    log_info "🏥 Running health checks..."
    
    # Backend health check
    local backend_url="http://localhost:$BACKEND_PORT"
    local max_attempts=30
    local attempt=0
    
    log_info "Waiting for backend to be ready..."
    while [[ $attempt -lt $max_attempts ]]; do
        if curl -s "$backend_url/health" >/dev/null 2>&1; then
            log_success "Backend is ready ✓"
            break
        fi
        
        attempt=$((attempt + 1))
        log_info "Backend check attempt $attempt/$max_attempts..."
        sleep 2
    done
    
    if [[ $attempt -eq $max_attempts ]]; then
        log_error "Backend failed to start within timeout"
        exit 1
    fi
    
    # Frontend health check
    local frontend_url="http://localhost:$FRONTEND_PORT"
    attempt=0
    
    log_info "Waiting for frontend to be ready..."
    while [[ $attempt -lt $max_attempts ]]; do
        if curl -s "$frontend_url" >/dev/null 2>&1; then
            log_success "Frontend is ready ✓"
            break
        fi
        
        attempt=$((attempt + 1))
        log_info "Frontend check attempt $attempt/$max_attempts..."
        sleep 2
    done
    
    if [[ $attempt -eq $max_attempts ]]; then
        log_error "Frontend failed to start within timeout"
        exit 1
    fi
    
    log_success "All health checks passed ✓"
}

# Display development summary
display_summary() {
    log_success "🎉 Development environment is ready!"
    
    cat << EOF

📋 Development Environment Summary:
================================

🌐 Services Available:
- Backend API: http://localhost:$BACKEND_PORT
- Frontend: http://localhost:$FRONTEND_PORT
- API Documentation: http://localhost:$BACKEND_PORT/docs
- Health Check: http://localhost:$BACKEND_PORT/health
- Redis: localhost:$REDIS_PORT
- PostgreSQL: localhost:$POSTGRES_PORT

🛠️ Available Commands:
- Run tests: ./scripts/test.sh
- Deploy: ./scripts/deploy_cloud_run.sh
- Bootstrap: ./scripts/bootstrap.sh

📊 Monitoring:
- Backend logs: docker-compose logs -f backend
- Frontend logs: docker-compose logs -f frontend
- Database logs: docker-compose logs -f postgres
- Redis logs: docker-compose logs -f redis

💡 Development Tips:
- Use 'make help' for available commands
- Hot reload is enabled for both backend and frontend
- Database changes are automatically migrated
- Environment variables are loaded from .env

EOF
}

# Cleanup function
cleanup() {
    log_info "🧹 Cleaning up..."
    
    if [[ "$NO_DOCKER" == false ]]; then
        cd "$PROJECT_ROOT"
        docker-compose down || true
    else
        # Kill local processes
        pkill -f "uvicorn.*$BACKEND_PORT" || true
        pkill -f "npm.*$FRONTEND_PORT" || true
        pkill -f "postgres.*$POSTGRES_PORT" || true
        pkill -f "redis.*$REDIS_PORT" || true
    fi
    
    log_success "Cleanup completed ✓"
}

# Main execution
main() {
    log_info "🚀 Starting Khmer AI Chatbot development environment..."
    
    # Trap cleanup on exit
    trap cleanup EXIT
    
    # Change to project root
    cd "$PROJECT_ROOT"
    
    # Check prerequisites
    check_prerequisites
    
    # Setup environment
    if [[ "$NO_DOCKER" == false ]]; then
        setup_docker_env
        setup_database
        start_docker_services
    else
        setup_database
        start_local_dev
    fi
    
    # Run health checks
    run_health_checks
    
    # Display summary
    display_summary
    
    # Keep the script running
    log_info "Development environment is running. Press Ctrl+C to stop."
    wait
}

# Error handling
trap 'log_error "Development setup failed at line $LINENO"' ERR

# Run main function
main "$@"

echo -e "${GREEN}✅ Development environment is running!${NC}"
echo -e "${BLUE}Press Ctrl+C to stop all services${NC}"
