from datetime import timedelta

from django.utils import timezone

from app.repositories.subscription_repo import SubscriptionRepository
from core.constants import SubscriptionStatus


class SubscriptionService:
    """High-level subscription operations: activation, renewal, status checks."""

    def __init__(self):
        self.repo = SubscriptionRepository()

    # --- Status checks ---

    def has_active_subscription(self, user):
        return self.repo.get_active_for_user(user) is not None

    def get_subscription(self, user):
        return self.repo.get_for_user(user)

    # --- Activation / renewal ---

    def activate_or_extend(self, user, plan):
        """Single source of truth used by both /verify/ and /webhook/ on payment success.

        Idempotent at the subscription layer — if called twice for the same payment,
        we extend the period twice. Caller is responsible for idempotency at the
        Order/Payment layer (see PaymentService).

        Behaviour:
          - No existing subscription → create one (now → now + plan.duration_days)
          - Existing active sub      → extend end_date by plan.duration_days
          - Existing expired sub     → reset to start now → now + plan.duration_days
        """
        now = timezone.now()
        duration = timedelta(days=plan.duration_days)
        existing = self.repo.get_for_user(user)

        if existing is None:
            return self.repo.upsert_active(user, plan, start_date=now, end_date=now + duration)

        if existing.status == SubscriptionStatus.ACTIVE and existing.end_date > now:
            return self.repo.extend_end_date(existing, existing.end_date + duration, plan=plan)

        # Expired / cancelled — start a fresh period from now
        return self.repo.upsert_active(user, plan, start_date=now, end_date=now + duration)

    def expire_overdue(self):
        """Mark all subscriptions whose end_date has passed as EXPIRED. Run via Celery beat."""
        now = timezone.now()
        return self.repo.list_expiring_before(now).update(status=SubscriptionStatus.EXPIRED)
