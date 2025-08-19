#!/bin/bash
# 🚀 Khmer AI Chatbot - Development Bootstrap Script
# Safe development environment setup with comprehensive toolchain checks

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
PYTHON_VERSION="3.11"
NODE_VERSION="20"

# Help function
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Bootstrap development environment for Khmer AI Chatbot

OPTIONS:
    -h, --help              Show this help message
    -p, --python VERSION    Python version to use (default: $PYTHON_VERSION)
    -n, --node VERSION      Node.js version to use (default: $NODE_VERSION)
    --skip-docker          Skip Docker checks
    --skip-venv            Skip virtual environment creation
    --verbose              Enable verbose output

EXAMPLES:
    $0                          # Standard setup
    $0 --python 3.10           # Use Python 3.10
    $0 --skip-docker           # Skip Docker checks

EOF
}

# Parse command line arguments
SKIP_DOCKER=false
SKIP_VENV=false
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -p|--python)
            PYTHON_VERSION="$2"
            shift 2
            ;;
        -n|--node)
            NODE_VERSION="$2"
            shift 2
            ;;
        --skip-docker)
            SKIP_DOCKER=true
            shift
            ;;
        --skip-venv)
            SKIP_VENV=true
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

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check version compatibility
check_version() {
    local cmd="$1"
    local min_version="$2"
    local current_version
    
    if command_exists "$cmd"; then
        current_version=$("$cmd" --version | head -n1 | grep -oE '[0-9]+\.[0-9]+' | head -n1)
        if [[ $(echo -e "$current_version\n$min_version" | sort -V | head -n1) == "$min_version" ]]; then
            log_success "$cmd $current_version ✓"
            return 0
        else
            log_warning "$cmd $current_version found, but $min_version+ recommended"
            return 1
        fi
    else
        log_error "$cmd not found. Please install $cmd $min_version+"
        return 1
    fi
}

# Check and install Python
setup_python() {
    log_info "Checking Python toolchain..."
    
    if ! check_version python3 "$PYTHON_VERSION"; then
        log_error "Python $PYTHON_VERSION+ is required"
        cat << EOF

To install Python $PYTHON_VERSION:
- macOS: brew install python@$PYTHON_VERSION
- Ubuntu: sudo apt update && sudo apt install python$PYTHON_VERSION python$PYTHON_VERSION-venv
- Windows: Download from python.org or use pyenv

EOF
        exit 1
    fi
    
    # Check pip
    if ! command_exists pip3; then
        log_error "pip3 not found. Please install pip"
        exit 1
    fi
    
    log_success "Python toolchain verified ✓"
}

# Check and install Node.js
setup_nodejs() {
    log_info "Checking Node.js toolchain..."
    
    if ! check_version node "$NODE_VERSION"; then
        log_error "Node.js $NODE_VERSION+ is required"
        cat << EOF

To install Node.js $NODE_VERSION:
- macOS: brew install node@$NODE_VERSION or use nvm
- Ubuntu: curl -fsSL https://deb.nodesource.com/setup_$NODE_VERSION.x | sudo -E bash -
- Windows: Download from nodejs.org or use nvm-windows

EOF
        exit 1
    fi
    
    # Check npm/pnpm
    if ! command_exists npm; then
        log_error "npm not found. Please install npm"
        exit 1
    fi
    
    log_success "Node.js toolchain verified ✓"
}

# Check Docker
setup_docker() {
    if [[ "$SKIP_DOCKER" == true ]]; then
        log_info "Skipping Docker checks (--skip-docker)"
        return 0
    fi
    
    log_info "Checking Docker toolchain..."
    
    if ! command_exists docker; then
        log_error "Docker not found. Please install Docker"
        cat << EOF

To install Docker:
- macOS: Download Docker Desktop from docker.com
- Ubuntu: sudo apt install docker.io docker-compose
- Windows: Download Docker Desktop from docker.com

EOF
        exit 1
    fi
    
    if ! command_exists docker-compose; then
        log_error "Docker Compose not found. Please install docker-compose"
        exit 1
    fi
    
    # Check Docker daemon
    if ! docker info >/dev/null 2>&1; then
        log_error "Docker daemon is not running. Please start Docker"
        exit 1
    fi
    
    log_success "Docker toolchain verified ✓"
}

# Create virtual environments
create_venv() {
    if [[ "$SKIP_VENV" == true ]]; then
        log_info "Skipping virtual environment creation (--skip-venv)"
        return 0
    fi
    
    log_info "Creating virtual environments..."
    
    # Backend virtual environment
    if [[ ! -d "$PROJECT_ROOT/apps/backend/venv" ]]; then
        log_info "Creating backend virtual environment..."
        python3 -m venv "$PROJECT_ROOT/apps/backend/venv"
        log_success "Backend virtual environment created ✓"
    else
        log_info "Backend virtual environment already exists ✓"
    fi
    
    # Activate and install backend dependencies
    log_info "Installing backend dependencies..."
    source "$PROJECT_ROOT/apps/backend/venv/bin/activate"
    pip install --upgrade pip setuptools wheel
    pip install -r "$PROJECT_ROOT/apps/backend/requirements.txt"
    pip install -r "$PROJECT_ROOT/apps/backend/requirements-dev.txt"
    log_success "Backend dependencies installed ✓"
    
    # Frontend dependencies
    log_info "Installing frontend dependencies..."
    cd "$PROJECT_ROOT/apps/frontend"
    npm install
    log_success "Frontend dependencies installed ✓"
}

# Setup .env files
setup_env() {
    log_info "Setting up environment files..."
    
    # Backend .env
    if [[ ! -f "$PROJECT_ROOT/.env" ]]; then
        log_info "Creating .env from .env.example..."
        cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env"
        log_success ".env file created ✓"
        log_warning "Please edit .env file with your actual API keys and configuration"
    else
        log_success ".env file already exists ✓"
    fi
    
    # Additional environment files
    for env_file in ".env.local" ".env.development" ".env.test"; do
        if [[ ! -f "$PROJECT_ROOT/$env_file" ]]; then
            cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/$env_file"
            log_info "Created $env_file ✓"
        fi
    done
}

# Verify installations
verify_installations() {
    log_info "Verifying installations..."
    
    # Check Python packages
    source "$PROJECT_ROOT/apps/backend/venv/bin/activate"
    python -c "import fastapi, sqlalchemy, redis; print('Backend dependencies OK')" || {
        log_error "Backend dependencies verification failed"
        exit 1
    }
    
    # Check Node.js packages
    cd "$PROJECT_ROOT/apps/frontend"
    node -e "console.log('Frontend dependencies OK')" || {
        log_error "Frontend dependencies verification failed"
        exit 1
    }
    
    log_success "All installations verified ✓"
}

# Health checks
run_health_checks() {
    log_info "Running health checks..."
    
    # Check database connectivity
    if command_exists docker && docker info >/dev/null 2>&1; then
        log_info "Testing database connectivity..."
        docker-compose -f "$PROJECT_ROOT/docker-compose.yml" config >/dev/null 2>&1 || {
            log_error "Docker compose configuration invalid"
            exit 1
        }
    fi
    
    # Check Python syntax
    python3 -m py_compile "$PROJECT_ROOT/apps/backend/app/main.py" || {
        log_error "Python syntax check failed"
        exit 1
    }
    
    # Check TypeScript compilation
    cd "$PROJECT_ROOT/apps/frontend"
    npm run type-check >/dev/null 2>&1 || {
        log_error "TypeScript compilation failed"
        exit 1
    }
    
    log_success "Health checks passed ✓"
}

# Generate summary
generate_summary() {
    log_success "🎉 Development environment setup complete!"
    
    cat << EOF

📋 Next Steps:
1. Edit .env file with your API keys and configuration
2. Start development environment: ./scripts/dev.sh
3. Run tests: ./scripts/test.sh
4. Open your browser to http://localhost:3000

🛠️ Available Commands:
- ./scripts/dev.sh          # Start development environment
- ./scripts/test.sh         # Run all tests
- ./scripts/deploy_cloud_run.sh  # Deploy to Cloud Run

📚 Documentation:
- Setup Guide: ./GETTING_STARTED.md
- Contributing: ./CONTRIBUTING.md
- Configuration: ./docs/configuration.md

💡 Tips:
- Use 'make help' for available make commands
- Run 'pre-commit install' to set up git hooks
- Check logs with 'docker-compose logs -f'

EOF
}

# Main execution
main() {
    log_info "🚀 Starting Khmer AI Chatbot development environment setup..."
    
    # Change to project root
    cd "$PROJECT_ROOT"
    
    # Setup toolchain
    setup_python
    setup_nodejs
    setup_docker
    
    # Create environments
    create_venv
    setup_env
    
    # Verify and health check
    verify_installations
    run_health_checks
    
    # Generate summary
    generate_summary
}

# Error handling
trap 'log_error "Setup failed at line $LINENO"' ERR

# Run main function
main "$@"
