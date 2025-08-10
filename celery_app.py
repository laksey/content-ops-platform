from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "content_ops",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.llm_tasks",
        "app.tasks.publish_tasks",
        "app.tasks.metrics_tasks",
        "app.tasks.plan_tasks",
        "app.tasks.model_tasks",
    ]
)

# Celery configuration
celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone=settings.CELERY_TIMEZONE,
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
    worker_max_memory_per_child=200000,  # 200MB
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    beat_schedule={
        # Update free models daily
        'update-free-models': {
            'task': 'app.tasks.model_tasks.update_free_models',
            'schedule': crontab(hour=2, minute=0),  # 2 AM daily
        },
        # Check scheduled publications every minute
        'check-scheduled-posts': {
            'task': 'app.tasks.publish_tasks.check_scheduled_posts',
            'schedule': crontab(),  # Every minute
        },
        # Collect metrics for published posts
        'collect-metrics': {
            'task': 'app.tasks.metrics_tasks.collect_metrics_batch',
            'schedule': crontab(hour='*/6'),  # Every 6 hours
        },
        # Generate weekly reports
        'weekly-report': {
            'task': 'app.tasks.plan_tasks.generate_weekly_report',
            'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Monday 9 AM
        },
    }
)

# Auto-discover tasks
celery_app.autodiscover_tasks()