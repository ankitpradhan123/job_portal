from rest_framework.permissions import BasePermission


class IsActiveSubscriber(BasePermission):
    """User must be authenticated AND have an active, non-expired subscription."""
    message = 'An active paid subscription is required.'

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        from app.services.subscription import SubscriptionService
        return SubscriptionService().has_active_subscription(user)
