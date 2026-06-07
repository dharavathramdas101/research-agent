from celery import Celery

from src.config import get_settings

_settings = get_settings()

celery_app = Celery(
    "research_agent",
    broker=_settings.redis_url,
    backend=_settings.redis_url,
    include=["src.tasks"],
)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    task_track_started=True,
)
