@echo off
REM Production Deployment Script for Game Leaderboard API (Windows)
REM This script handles building, deploying, and managing the production environment

setlocal enabledelayedexpansion

REM Configuration
set PROJECT_NAME=game-leaderboard
set COMPOSE_FILE=docker-compose.prod.yml
set ENV_FILE=env.production

REM Function to print colored output
:print_status
echo [INFO] %~1
goto :eof

:print_success
echo [SUCCESS] %~1
goto :eof

REM Function to check if Docker is running
:check_docker
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running. Please start Docker and try again.
    exit /b 1
)
call :print_success "Docker is running"
goto :eof

REM Function to check if docker-compose is available
:check_docker_compose
docker compose version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not available. Please install Docker Compose and try again.
    exit /b 1
)
call :print_success "Docker Compose is available"
goto :eof

REM Function to build and start services
:deploy
call :print_status "Starting production deployment..."
docker compose -f %COMPOSE_FILE% up -d --build
if errorlevel 1 (
    echo [ERROR] Failed to deploy services
    exit /b 1
)
call :print_success "Production deployment completed successfully!"
call :print_status "Services are starting up. Check status with: deploy.bat status"
goto :eof

REM Function to stop services
:stop
call :print_status "Stopping production services..."
docker compose -f %COMPOSE_FILE% down
call :print_success "Production services stopped"
goto :eof

REM Function to restart services
:restart
call :print_status "Restarting production services..."
docker compose -f %COMPOSE_FILE% restart
call :print_success "Production services restarted"
goto :eof

REM Function to show service status
:status
call :print_status "Production service status:"
docker compose -f %COMPOSE_FILE% ps
echo.
call :print_status "Service logs (last 50 lines):"
docker compose -f %COMPOSE_FILE% logs --tail=50
goto :eof

REM Function to show logs
:logs
if "%~1"=="" (
    call :print_status "Showing logs for all services:"
    docker compose -f %COMPOSE_FILE% logs -f
) else (
    call :print_status "Showing logs for service: %~1"
    docker compose -f %COMPOSE_FILE% logs -f "%~1"
)
goto :eof

REM Function to scale services
:scale
if "%~1"=="" (
    echo [ERROR] Usage: deploy.bat scale ^<service^> ^<replicas^>
    echo [ERROR] Example: deploy.bat scale celery-worker 3
    exit /b 1
)
if "%~2"=="" (
    echo [ERROR] Usage: deploy.bat scale ^<service^> ^<replicas^>
    echo [ERROR] Example: deploy.bat scale celery-worker 3
    exit /b 1
)
call :print_status "Scaling %~1 to %~2 replicas..."
docker compose -f %COMPOSE_FILE% up -d --scale "%~1=%~2"
call :print_success "Scaled %~1 to %~2 replicas"
goto :eof

REM Function to update services
:update
call :print_status "Updating production services..."
docker compose -f %COMPOSE_FILE% pull
docker compose -f %COMPOSE_FILE% up -d --build
call :print_success "Production services updated"
goto :eof

REM Function to show help
:show_help
echo Production Deployment Script for Game Leaderboard API
echo.
echo Usage: deploy.bat [COMMAND]
echo.
echo Commands:
echo   deploy      Build and start all production services
echo   stop        Stop all production services
echo   restart     Restart all production services
echo   status      Show status of all services
echo   logs        Show logs (all services or specific service)
echo   scale       Scale a specific service
echo   update      Update and restart all services
echo   help        Show this help message
echo.
echo Examples:
echo   deploy.bat deploy
echo   deploy.bat logs api
echo   deploy.bat scale celery-worker 3
echo   deploy.bat status
goto :eof

REM Main script logic
if "%~1"=="" goto show_help
if "%~1"=="deploy" goto deploy
if "%~1"=="stop" goto stop
if "%~1"=="restart" goto restart
if "%~1"=="status" goto status
if "%~1"=="logs" goto logs
if "%~1"=="scale" goto scale
if "%~1"=="update" goto update
if "%~1"=="help" goto show_help
if "%~1"=="--help" goto show_help
if "%~1"=="-h" goto show_help

echo [ERROR] Unknown command: %~1
call :show_help
exit /b 1
