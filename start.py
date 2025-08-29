#!/usr/bin/env python3
"""
Startup script for the Game Leaderboard API.
This script provides an easy way to start the application and shows helpful information.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    """Print the application banner."""
    print("=" * 60)
    print("🎮 GAME LEADERBOARD API 🎮")
    print("=" * 60)
    print("FastAPI + Celery + Redis ZSET Leaderboard")
    print("=" * 60)

def check_dependencies():
    """Check if required dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    try:
        import fastapi
        import celery
        import redis
        import pydantic
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: uv add fastapi uvicorn pydantic pydantic-settings celery redis pymongo")
        return False

def check_redis():
    """Check if Redis is running."""
    print("🔍 Checking Redis connection...")
    
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=1)
        r.ping()
        print("✅ Redis is running")
        return True
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        print("💡 Start Redis with: docker compose up -d redis")
        return False

def start_application():
    """Start the FastAPI application."""
    print("\n🚀 Starting Game Leaderboard API...")
    print("📱 API will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        # Start the FastAPI application
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")

def show_help():
    """Show help information."""
    print("\n📖 USAGE GUIDE:")
    print("=" * 60)
    print("1. Start Redis:")
    print("   docker compose up -d redis")
    print()
    print("2. Start the API server:")
    print("   python start.py")
    print()
    print("3. Start Celery worker (in another terminal):")
    print("   celery -A app.core.celery_app worker --loglevel=info")
    print()
    print("4. Test the API:")
    print("   python test_app.py")
    print()
    print("5. View API documentation:")
    print("   http://localhost:8000/docs")
    print()
    print("6. Stop Redis:")
    print("   docker compose down")

def main():
    """Main function."""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check Redis
    if not check_redis():
        print("\n💡 To start Redis with Docker:")
        print("   docker compose up -d redis")
        print("\n💡 Or install Redis locally and start the service")
        print("\nContinue anyway? (y/N): ", end="")
        
        response = input().strip().lower()
        if response not in ['y', 'yes']:
            print("❌ Exiting. Please start Redis first.")
            sys.exit(1)
    
    # Show help
    show_help()
    
    # Ask if user wants to start the server
    print("\n🚀 Start the API server now? (Y/n): ", end="")
    response = input().strip().lower()
    
    if response in ['', 'y', 'yes']:
        start_application()
    else:
        print("💡 You can start the server later with:")
        print("   python start.py")
        print("   or")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")

if __name__ == "__main__":
    main()
