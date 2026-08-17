from celery import Celery

from app.infrastructure.config import get_settings

celery_app = Celery("insider_watch", broker=get_settings().redis_url, backend=get_settings().redis_url)
celery_app.conf.update(task_serializer="json", result_serializer="json", timezone="UTC")

@celery_app.task(name="sync.supported_companies")
def sync_supported_companies() -> dict:
    # The next slice persists idempotent gateway results through the repository port.
    return {"status": "scheduled", "tickers": ["NVDA", "PLTR", "MU"]}
