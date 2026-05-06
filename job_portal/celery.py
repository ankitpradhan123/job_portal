import os
from celery import Celery
from celery.schedules import crontab

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')

app = Celery('job_portal')

# Load settings from Django settings.py with CELERY_ namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
app.autodiscover_tasks()

# Optional: Configure beat schedule for periodic tasks
app.conf.beat_schedule = {
    'run_job_processor': {
        'task': 'app.tasks.run_job_processor',
        'schedule': crontab(hour=17, minute=00),  # 5:00 PM IST (0:30 UTC) DAILY
        'args': (),
        'options': {'queue': 'celery'},
    },
    'expire-subscriptions': {
        'task': 'accounts.tasks.expire_subscriptions',
        'schedule': crontab(hour=0, minute=30),
        'args': (),
        'options': {'queue': 'celery'},
    },
}