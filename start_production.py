#!/usr/bin/env python3
"""
Production Startup Script for FastAPI Application
This script starts the FastAPI application with production-optimized settings.
"""

import os
import sys
import logging
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent / "app"
sys.path.insert(0, str(app_dir))

# Set production environment
os.environ["ENVIRONMENT"] = "production"
os.environ["DEBUG"] = "false"

from app.main import app
from app.core.config import settings
import uvicorn

# Configure production logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format=settings.log_format,
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main entry point for production FastAPI application."""
    try:
        logger.info("🚀 Starting FastAPI application in production mode...")
        logger.info(f"Environment: {settings.environment}")
        logger.info(f"Debug mode: {settings.debug}")
        logger.info(f"Host: {settings.host}")
        logger.info(f"Port: {settings.port}")
        logger.info(f"Log level: {settings.log_level}")
        
        # Start uvicorn server with production settings
        uvicorn.run(
            "app.main:app",
            host=settings.host,
            port=settings.port,
            reload=False,  # Disable reload in production
            log_level=settings.log_level.lower(),
            access_log=True,
            workers=1,  # Single worker for now, can be scaled with load balancer
        )
        
    except KeyboardInterrupt:
        logger.info("🛑 FastAPI application stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Failed to start FastAPI application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
