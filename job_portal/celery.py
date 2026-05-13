import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')

app = Celery('job_portal')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


# Beat schedule for periodic tasks.
# All times in Asia/Kolkata per CELERY_TIMEZONE in settings.
# Both jobs are commented out for Phase 1 — uncomment when you're ready to
# run real ingestion / nightly expiry sweeps.
app.conf.beat_schedule = {
    'ingest-jobs-daily': {
        'task': 'app.ingest_jobs',
        'schedule': crontab(hour=7, minute=0),  # 7:00 AM IST daily
    },
    'expire-overdue-subscriptions-daily': {
        'task': 'app.expire_overdue_subscriptions',
        'schedule': crontab(hour=2, minute=0),  # 2:00 AM IST daily
    },
}
