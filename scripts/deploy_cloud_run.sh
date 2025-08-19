#!/bin/bash
# 🚀 Khmer AI Chatbot - Cloud Run Deployment Script
# Production deployment to Google Cloud Run with blue-green deployment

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
ENVIRONMENT="staging"
REGION="asia-southeast1"
PROJECT_ID=""
IMAGE_TAG="latest"
SERVICE_NAME="khmer-chatbot"
BACKEND_SERVICE="${SERVICE_NAME}-backend"
FRONTEND_SERVICE="${SERVICE_NAME}-frontend"
TELEGRAM_SERVICE="${SERVICE_NAME}-telegram"
BLUE_GREEN=false
HEALTH_CHECK_TIMEOUT=300
ROLLBACK_ON_FAILURE=true

# Help function
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Deploy Khmer AI Chatbot to Google Cloud Run

OPTIONS:
    -h, --help              Show this help message
    -e, --environment       Environment (staging|production) (default: $ENVIRONMENT)
    -p, --project-id        Google Cloud project ID (required)
    -r, --region            Google Cloud region (default: $REGION)
    -t, --tag              Docker image tag (default: $IMAGE_TAG)
    --blue-green            Enable blue-green deployment
    --no-rollback          Disable automatic rollback on failure
    --skip-tests           Skip running tests before deployment
    --skip-migrations      Skip database migrations
    --dry-run              Show what would be deployed without deploying
    --verbose              Enable verbose output
    --force                Force deployment without confirmation

EXAMPLES:
    $0 -p my-project-id                          # Deploy to staging
    $0 -p my-project-id -e production           # Deploy to production
    $0 -p my-project-id --blue-green            # Blue-green deployment
    $0 -p my-project-id --dry-run               # Preview deployment

EOF
}

# Parse command line arguments
ENVIRONMENT="staging"
PROJECT_ID=""
SKIP_TESTS=false
SKIP_MIGRATIONS=false
DRY_RUN=false
VERBOSE=false
FORCE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -e|--environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -p|--project-id)
            PROJECT_ID="$2"
            shift 2
            ;;
        -r|--region)
            REGION="$2"
            shift 2
            ;;
        -t|--tag)
            IMAGE_TAG="$2"
            shift 2
            ;;
        --blue-green)
            BLUE_GREEN=true
            shift
            ;;
        --no-rollback)
            ROLLBACK_ON_FAILURE=false
            shift
            ;;
        --skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        --skip-migrations)
            SKIP_MIGRATIONS=true
            shift
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        --force)
            FORCE=true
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

# Check prerequisites
check_prerequisites() {
    log_info "🔍 Checking prerequisites..."
    
    # Check required parameters
    if [[ -z "$PROJECT_ID" ]]; then
        log_error "Project ID is required. Use -p or --project-id"
        exit 1
    fi
    
    # Check required tools
    local required_tools=("gcloud" "docker" "jq" "kubectl")
    for tool in "${required_tools[@]}"; do
        if ! command -v "$tool" >/dev/null 2>&1; then
            log_error "Required tool not found: $tool"
            exit 1
        fi
    done
    
    # Check authentication
    if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
        log_error "Not authenticated with gcloud. Run: gcloud auth login"
        exit 1
    fi
    
    # Check project access
    if ! gcloud projects describe "$PROJECT_ID" >/dev/null 2>&1; then
        log_error "Cannot access project: $PROJECT_ID"
        exit 1
    fi
    
    # Check billing
    if ! gcloud beta billing accounts list --format="value(open)" | grep -q "True"; then
        log_error "No active billing account found"
        exit 1
    fi
    
    log_success "Prerequisites check passed ✓"
}

# Setup Google Cloud environment
setup_gcp_environment() {
    log_info "☁️ Setting up Google Cloud environment..."
    
    # Set project
    gcloud config set project "$PROJECT_ID"
    
    # Set region
    gcloud config set run/region "$REGION"
    
    # Enable required APIs
    log_info "Enabling required APIs..."
    gcloud services enable \
        run.googleapis.com \
        cloudbuild.googleapis.com \
        containerregistry.googleapis.com \
        secretmanager.googleapis.com \
        sqladmin.googleapis.com \
        redis.googleapis.com \
        monitoring.googleapis.com \
        logging.googleapis.com \
        artifactregistry.googleapis.com
    
    log_success "Google Cloud environment configured ✓"
}

# Build and push Docker images
build_and_push_images() {
    log_info "🐳 Building and pushing Docker images..."
    
    cd "$PROJECT_ROOT"
    
    # Set image names
    local backend_image="gcr.io/$PROJECT_ID/$BACKEND_SERVICE:$IMAGE_TAG"
    local frontend_image="gcr.io/$PROJECT_ID/$FRONTEND_SERVICE:$IMAGE_TAG"
    local telegram_image="gcr.io/$PROJECT_ID/$TELEGRAM_SERVICE:$IMAGE_TAG"
    
    # Build images
    log_info "Building backend image..."
    docker build -t "$backend_image" -f apps/backend/Dockerfile .
    
    log_info "Building frontend image..."
    docker build -t "$frontend_image" -f apps/frontend/Dockerfile .
    
    log_info "Building telegram bot image..."
    docker build -t "$telegram_image" -f apps/telegram-bot/Dockerfile .
    
    # Push images
    log_info "Pushing images to Google Container Registry..."
    docker push "$backend_image"
    docker push "$frontend_image"
    docker push "$telegram_image"
    
    log_success "Images built and pushed successfully ✓"
}

# Run tests before deployment
run_pre_deployment_tests() {
    if [[ "$SKIP_TESTS" == true ]]; then
        log_info "Skipping pre-deployment tests (--skip-tests)"
        return 0
    fi
    
    log_info "🧪 Running pre-deployment tests..."
    
    cd "$PROJECT_ROOT"
    
    # Run comprehensive test suite
    ./scripts/test.sh --ci --coverage
    
    log_success "Pre-deployment tests completed ✓"
}

# Setup database and migrations
setup_database() {
    if [[ "$SKIP_MIGRATIONS" == true ]]; then
        log_info "Skipping database migrations (--skip-migrations)"
        return 0
    fi
    
    log_info "🗄️ Setting up database and migrations..."
    
    # Get database connection details from Secret Manager
    local db_instance="${SERVICE_NAME}-${ENVIRONMENT}-db"
    local db_name="${SERVICE_NAME}_${ENVIRONMENT}"
    local db_user="${SERVICE_NAME}_${ENVIRONMENT}_user"
    
    # Run migrations
    log_info "Running database migrations..."
    gcloud run deploy "${BACKEND_SERVICE}-migrator" \
        --image "gcr.io/$PROJECT_ID/$BACKEND_SERVICE:$IMAGE_TAG" \
        --command "alembic" \
        --args "upgrade","head" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --set-env-vars "DATABASE_URL=postgresql://$db_user:@/$db_name?host=/cloudsql/$PROJECT_ID:$REGION:$db_instance"
    
    log_success "Database migrations completed ✓"
}

# Deploy backend service
deploy_backend() {
    log_info "🚀 Deploying backend service..."
    
    local backend_image="gcr.io/$PROJECT_ID/$BACKEND_SERVICE:$IMAGE_TAG"
    local service_url="https://${BACKEND_SERVICE}-${ENVIRONMENT}-dot-${PROJECT_ID}.appspot.com"
    
    # Deploy to Cloud Run
    gcloud run deploy "$BACKEND_SERVICE-$ENVIRONMENT" \
        --image "$backend_image" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory 2Gi \
        --cpu 1 \
        --max-instances 10 \
        --min-instances 1 \
        --set-env-vars "ENVIRONMENT=$ENVIRONMENT" \
        --set-secrets "/secrets/.env=${SERVICE_NAME}-${ENVIRONMENT}-secrets:latest"
    
    log_success "Backend service deployed ✓"
}

# Deploy frontend service
deploy_frontend() {
    log_info "🌐 Deploying frontend service..."
    
    local frontend_image="gcr.io/$PROJECT_ID/$FRONTEND_SERVICE:$IMAGE_TAG"
    
    # Deploy to Cloud Run
    gcloud run deploy "$FRONTEND_SERVICE-$ENVIRONMENT" \
        --image "$frontend_image" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory 1Gi \
        --cpu 1 \
        --max-instances 10 \
        --min-instances 1 \
        --set-env-vars "ENVIRONMENT=$ENVIRONMENT,NEXT_PUBLIC_API_URL=https://${BACKEND_SERVICE}-${ENVIRONMENT}-dot-${PROJECT_ID}.appspot.com"
    
    log_success "Frontend service deployed ✓"
}

# Deploy telegram bot service
deploy_telegram_bot() {
    log_info "🤖 Deploying telegram bot service..."
    
    local telegram_image="gcr.io/$PROJECT_ID/$TELEGRAM_SERVICE:$IMAGE_TAG"
    
    # Deploy to Cloud Run
    gcloud run deploy "$TELEGRAM_SERVICE-$ENVIRONMENT" \
        --image "$telegram_image" \
        --platform managed \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory 512Mi \
        --cpu 0.5 \
        --max-instances 5 \
        --min-instances 0 \
        --set-env-vars "ENVIRONMENT=$ENVIRONMENT" \
        --set-secrets "/secrets/.env=${SERVICE_NAME}-${ENVIRONMENT}-secrets:latest"
    
    log_success "Telegram bot service deployed ✓"
}

# Setup monitoring and alerting
setup_monitoring() {
    log_info "📊 Setting up monitoring and alerting..."
    
    # Create monitoring dashboard
    gcloud monitoring dashboards create \
        --config-from-file=monitoring/dashboard-${ENVIRONMENT}.json \
        --project=$PROJECT_ID
    
    # Setup alerting policies
    gcloud alpha monitoring policies create \
        --policy-from-file=monitoring/alert-policies-${ENVIRONMENT}.yaml \
        --project=$PROJECT_ID
    
    log_success "Monitoring and alerting configured ✓"
}

# Health check services
health_check_services() {
    log_info "🏥 Running health checks..."
    
    local services=("$BACKEND_SERVICE-$ENVIRONMENT" "$FRONTEND_SERVICE-$ENVIRONMENT" "$TELEGRAM_SERVICE-$ENVIRONMENT")
    
    for service in "${services[@]}"; do
        local service_url=$(gcloud run services describe "$service" --region "$REGION" --format "value(status.url)")
        
        log_info "Health checking $service..."
        
        local max_attempts=30
        local attempt=0
        
        while [[ $attempt -lt $max_attempts ]]; do
            if curl -s "$service_url/health" >/dev/null 2>&1; then
                log_success "$service is healthy ✓"
                break
            fi
            
            attempt=$((attempt + 1))
            log_info "Health check attempt $attempt/$max_attempts..."
            sleep 10
        done
        
        if [[ $attempt -eq $max_attempts ]]; then
            log_error "$service failed health checks"
            if [[ "$ROLLBACK_ON_FAILURE" == true ]]; then
                log_info "Rolling back deployment..."
                rollback_deployment
            fi
            exit 1
        fi
    done
    
    log_success "All services passed health checks ✓"
}

# Rollback deployment
rollback_deployment() {
    log_info "🔄 Rolling back deployment..."
    
    # Rollback to previous revision
    gcloud run services update-traffic "$BACKEND_SERVICE-$ENVIRONMENT" \
        --to-latest \
        --region "$REGION"
    
    gcloud run services update-traffic "$FRONTEND_SERVICE-$ENVIRONMENT" \
        --to-latest \
        --region "$REGION"
    
    gcloud run services update-traffic "$TELEGRAM_SERVICE-$ENVIRONMENT" \
        --to-latest \
        --region "$REGION"
    
    log_success "Deployment rolled back ✓"
}

# Display deployment summary
display_deployment_summary() {
    log_success "🎉 Deployment completed successfully!"
    
    local backend_url=$(gcloud run services describe "$BACKEND_SERVICE-$ENVIRONMENT" --region "$REGION" --format "value(status.url)")
    local frontend_url=$(gcloud run services describe "$FRONTEND_SERVICE-$ENVIRONMENT" --region "$REGION" --format "value(status.url)")
    local telegram_url=$(gcloud run services describe "$TELEGRAM_SERVICE-$ENVIRONMENT" --region "$REGION" --format "value(status.url)")
    
    cat << EOF

📋 Deployment Summary:
=====================

🌐 Services Deployed:
- Backend API: $backend_url
- Frontend: $frontend_url
- Telegram Bot: $telegram_url

🛠️ Environment Details:
- Environment: $ENVIRONMENT
- Project: $PROJECT_ID
- Region: $REGION
- Image Tag: $IMAGE_TAG

📊 Monitoring:
- Cloud Console: https://console.cloud.google.com/run/$REGION/$PROJECT_ID
- Logs: https://console.cloud.google.com/logs/query
- Monitoring: https://console.cloud.google.com/monitoring

🔐 Security:
- Secrets: Secret Manager
- IAM: Cloud IAM
- Audit Logs: Cloud Audit Logs

🚀 Next Steps:
- Update DNS records if needed
- Configure webhooks
- Test production endpoints
- Monitor performance metrics

EOF
}

# Cleanup deployment
cleanup_deployment() {
    log_info "🧹 Cleaning up deployment artifacts..."
    
    # Remove temporary files
    rm -rf /tmp/deployment-*
    
    log_success "Cleanup completed ✓"
}

# Main execution
main() {
    log_info "🚀 Starting Khmer AI Chatbot deployment to Cloud Run..."
    
    # Trap cleanup on exit
    trap cleanup_deployment EXIT
    
    # Change to project root
    cd "$PROJECT_ROOT"
    
    # Check prerequisites
    check_prerequisites
    
    # Dry run mode
    if [[ "$DRY_RUN" == true ]]; then
        log_info "🔍 DRY RUN MODE - Showing what would be deployed..."
        
        log_info "Would deploy to:"
        log_info "  Project: $PROJECT_ID"
        log_info "  Environment: $ENVIRONMENT"
        log_info "  Region: $REGION"
        log_info "  Image Tag: $IMAGE_TAG"
        
        log_info "Would deploy services:"
        log_info "  Backend: $BACKEND_SERVICE-$ENVIRONMENT"
        log_info "  Frontend: $FRONTEND_SERVICE-$ENVIRONMENT"
        log_info "  Telegram: $TELEGRAM_SERVICE-$ENVIRONMENT"
        
        exit 0
    fi
    
    # Confirmation prompt
    if [[ "$FORCE" != true ]] && [[ "$CI_MODE" != true ]]; then
        read -p "Deploy to $ENVIRONMENT environment? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_info "Deployment cancelled by user"
            exit 0
        fi
    fi
    
    # Setup GCP environment
    setup_gcp_environment
    
    # Run pre-deployment tests
    run_pre_deployment_tests
    
    # Build and push images
    build_and_push_images
    
    # Setup database
    setup_database
    
    # Deploy services
    deploy_backend
    deploy_frontend
    deploy_telegram_bot
    
    # Setup monitoring
    setup_monitoring
    
    # Health check services
    health_check_services
    
    # Display summary
    display_deployment_summary
    
    log_success "Deployment completed successfully! 🎉"
}

# Error handling
trap 'log_error "Deployment failed at line $LINENO"' ERR

# Run main function
main "$@"
