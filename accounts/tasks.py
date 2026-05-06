from celery import shared_task
from zoneinfo import ZoneInfo
import logging
from django.utils import timezone
from django.core.cache import cache

logger = logging.getLogger(__name__)
IST = ZoneInfo("Asia/Kolkata")

@shared_task
def expire_subscriptions():
    from accounts.models import Subscription
    now = timezone.now()
    expired_subs = Subscription.objects.filter(status='ACTIVE', end_date__lt=now)
    count = 0

    for sub in expired_subs:
        sub.status = 'EXPIRED'
        sub.save(update_fields=['status', 'updated_at'])
        count += 1

        # Check if user has any other active subscription
        has_active = sub.user.subscriptions.filter(
            status='ACTIVE', end_date__gt=now
        ).exists()

        if not has_active:
            sub.user.user_status = 'EXPIRED'
            sub.user.is_active = False
            sub.user.save(update_fields=['user_status', 'is_active', 'updated_at'])
            # Invalidate cache
            cache.delete(f'member:{sub.user.email}')

    logger.info(f"Expired {count} subscriptions")