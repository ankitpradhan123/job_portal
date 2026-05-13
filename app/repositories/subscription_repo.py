from django.utils import timezone

from app.models import Subscription
from core.constants import SubscriptionStatus


class SubscriptionRepository:

    def get_for_user(self, user):
        return Subscription.objects.select_related('plan').filter(user=user).first()

    def get_active_for_user(self, user):
        sub = self.get_for_user(user)
        if not sub:
            return None
        if sub.status != SubscriptionStatus.ACTIVE:
            return None
        if sub.end_date < timezone.now():
            return None
        return sub

    def upsert_active(self, user, plan, start_date, end_date):
        sub, _ = Subscription.objects.update_or_create(
            user=user,
            defaults={
                'plan': plan,
                'status': SubscriptionStatus.ACTIVE,
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        return sub

    def extend_end_date(self, sub, new_end_date, plan=None):
        sub.end_date = new_end_date
        sub.status = SubscriptionStatus.ACTIVE
        if plan is not None:
            sub.plan = plan
        sub.save(update_fields=['end_date', 'status', 'plan', 'updated_at'])
        return sub

    def list_expiring_before(self, cutoff):
        return Subscription.objects.filter(
            status=SubscriptionStatus.ACTIVE, end_date__lt=cutoff
        )
