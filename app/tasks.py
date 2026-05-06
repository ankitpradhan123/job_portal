from celery import shared_task
from zoneinfo import ZoneInfo
import logging
from app.services.job_processor import run_fetch_cycle

logger = logging.getLogger(__name__)
IST = ZoneInfo("Asia/Kolkata")

@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def run_job_processor(self):
    """
        Celery task wrapper for your existing function
        """
    try:
        logger.info(f"Starting run_fetch_cycle task {self.request.id}")
        result = run_fetch_cycle()
        logger.info(f"Task completed successfully. Processed {len(result)} stocks")
        return {
            "status": "success",
            "task_id": self.request.id
        }

    except Exception as e:
        logger.error(f"Task failed: {str(e)}")
        # Retry the task after 5 minutes
        raise self.retry(exc=e, countdown=300)