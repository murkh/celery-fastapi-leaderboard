#!/usr/bin/env python3
"""
Celery Worker Startup Script for Production
This script starts Celery workers with production-optimized settings.
"""

import os
import sys
import logging
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent / "app"
sys.path.insert(0, str(app_dir))

from app.core.celery_app import celery_app
from app.core.config import settings

# Configure logging for production
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main entry point for Celery worker."""
    try:
        logger.info("🚀 Starting Celery worker...")
        logger.info(f"Broker URL: {settings.celery_broker_url}")
        logger.info(f"Result Backend: {settings.celery_result_backend}")
        
        # Start Celery worker with production settings
        celery_app.worker_main([
            'worker',
            '--loglevel=INFO',
            '--concurrency=4',  # Number of worker processes
            '--max-tasks-per-child=1000',  # Restart worker after 1000 tasks
            '--prefetch-multiplier=1',  # Don't prefetch tasks
            '--without-gossip',  # Disable gossip for single worker
            '--without-mingle',  # Disable mingle for single worker
            '--without-heartbeat',  # Disable heartbeat for single worker
        ])
        
    except KeyboardInterrupt:
        logger.info("🛑 Celery worker stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Failed to start Celery worker: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
