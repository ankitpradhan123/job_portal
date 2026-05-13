from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import CustomUser, UserPreference, UserProfile


@receiver(post_save, sender=CustomUser)
def create_user_related_objects(sender, instance, created, **kwargs):
    """Create empty profile + preference rows when a new user is added.

    Subscriptions are NOT created here — they are granted manually via the
    grant_subscription management command (or via the Razorpay flow once wired).
    """
    if not created:
        return
    UserProfile.objects.get_or_create(user=instance)
    UserPreference.objects.get_or_create(user=instance)
