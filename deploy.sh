#!/bin/bash

# Production Deployment Script for Game Leaderboard API
# This script handles building, deploying, and managing the production environment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="game-leaderboard"
COMPOSE_FILE="docker-compose.prod.yml"
ENV_FILE="env.production"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    print_success "Docker is running"
}

# Function to check if docker-compose is available
check_docker_compose() {
    if ! docker compose version > /dev/null 2>&1; then
        print_error "Docker Compose is not available. Please install Docker Compose and try again."
        exit 1
    fi
    print_success "Docker Compose is available"
}

# Function to build and start services
deploy() {
    print_status "Starting production deployment..."
    
    # Build and start all services
    docker compose -f $COMPOSE_FILE up -d --build
    
    print_success "Production deployment completed successfully!"
    print_status "Services are starting up. Check status with: ./deploy.sh status"
}

# Function to stop services
stop() {
    print_status "Stopping production services..."
    
    docker compose -f $COMPOSE_FILE down
    
    print_success "Production services stopped"
}

# Function to restart services
restart() {
    print_status "Restarting production services..."
    
    docker compose -f $COMPOSE_FILE restart
    
    print_success "Production services restarted"
}

# Function to show service status
status() {
    print_status "Production service status:"
    docker compose -f $COMPOSE_FILE ps
    
    echo ""
    print_status "Service logs (last 50 lines):"
    docker compose -f $COMPOSE_FILE logs --tail=50
}

# Function to show logs
logs() {
    local service=${1:-""}
    
    if [ -z "$service" ]; then
        print_status "Showing logs for all services:"
        docker compose -f $COMPOSE_FILE logs -f
    else
        print_status "Showing logs for service: $service"
        docker compose -f $COMPOSE_FILE logs -f "$service"
    fi
}

# Function to scale services
scale() {
    local service=$1
    local replicas=$2
    
    if [ -z "$service" ] || [ -z "$replicas" ]; then
        print_error "Usage: ./deploy.sh scale <service> <replicas>"
        print_error "Example: ./deploy.sh scale celery-worker 3"
        exit 1
    fi
    
    print_status "Scaling $service to $replicas replicas..."
    
    docker compose -f $COMPOSE_FILE up -d --scale "$service=$replicas"
    
    print_success "Scaled $service to $replicas replicas"
}

# Function to update services
update() {
    print_status "Updating production services..."
    
    # Pull latest images and rebuild
    docker compose -f $COMPOSE_FILE pull
    docker compose -f $COMPOSE_FILE up -d --build
    
    print_success "Production services updated"
}

# Function to show help
show_help() {
    echo "Production Deployment Script for Game Leaderboard API"
    echo ""
    echo "Usage: ./deploy.sh [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  deploy      Build and start all production services"
    echo "  stop        Stop all production services"
    echo "  restart     Restart all production services"
    echo "  status      Show status of all services"
    echo "  logs        Show logs (all services or specific service)"
    echo "  scale       Scale a specific service"
    echo "  update      Update and restart all services"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./deploy.sh deploy"
    echo "  ./deploy.sh logs api"
    echo "  ./deploy.sh scale celery-worker 3"
    echo "  ./deploy.sh status"
}

# Main script logic
case "${1:-help}" in
    deploy)
        check_docker
        check_docker_compose
        deploy
        ;;
    stop)
        check_docker
        check_docker_compose
        stop
        ;;
    restart)
        check_docker
        check_docker_compose
        restart
        ;;
    status)
        check_docker
        check_docker_compose
        status
        ;;
    logs)
        check_docker
        check_docker_compose
        logs "$2"
        ;;
    scale)
        check_docker
        check_docker_compose
        scale "$2" "$3"
        ;;
    update)
        check_docker
        check_docker_compose
        update
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
