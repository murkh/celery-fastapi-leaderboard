from celery import Celery
from app.core.config import settings
import logging

# Configure logging
logger = logging.getLogger(__name__)


def create_celery_app() -> Celery:
    """Create and configure Celery application."""
    
    try:
        celery_app = Celery(
            "game_leaderboard",
            broker=settings.celery_broker_url,
            backend=settings.celery_result_backend,
            include=["app.tasks.game_tasks"]
        )
        
        # Celery configuration
        celery_app.conf.update(
            # Serialization
            task_serializer="json",
            accept_content=["json"],
            result_serializer="json",
            
            # Time and timezone
            timezone="UTC",
            enable_utc=True,
            
            # Task settings
            task_track_started=True,
            task_time_limit=settings.celery_task_time_limit,
            task_soft_time_limit=settings.celery_task_soft_time_limit,
            
            # Worker settings
            worker_prefetch_multiplier=1,
            worker_max_tasks_per_child=settings.celery_max_tasks_per_child,
            worker_concurrency=settings.celery_worker_concurrency,
            
            # Result backend settings
            result_expires=3600,  # 1 hour
            result_persistent=True,
            
            # Broker settings
            broker_connection_retry_on_startup=True,
            broker_connection_max_retries=10,
            
            # Task routing
            task_routes={
                'app.tasks.game_tasks.*': {'queue': 'game_tasks'}
            },
            
            # Queue configuration
            task_default_queue='default',
            task_queues={
                'default': {
                    'exchange': 'default',
                    'routing_key': 'default',
                },
                'game_tasks': {
                    'exchange': 'game_tasks',
                    'routing_key': 'game_tasks',
                }
            },
            
            # Monitoring
            worker_send_task_events=True,
            task_send_sent_event=True,
        )
        
        logger.info(f"✅ Celery app configured successfully")
        logger.info(f"Broker: {settings.celery_broker_url}")
        logger.info(f"Backend: {settings.celery_result_backend}")
        
        return celery_app
        
    except Exception as e:
        logger.error(f"❌ Failed to create Celery app: {e}")
        raise


celery_app = create_celery_app()
