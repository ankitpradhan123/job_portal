from functools import wraps
from django.http import JsonResponse
from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """SessionAuthentication without CSRF enforcement — for cross-origin endpoints."""
    def enforce_csrf(self, request):
        return


def api_login_required(view_func):
    """
    Decorator for API endpoints.
    Checks: Django session → authenticated user
    Sets request.app_user_email.
    """

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # For DRF views, use request._request for the underlying Django request
        django_request = getattr(request, '_request', request)
        user = getattr(django_request, 'user', None)

        if not user or not user.is_authenticated:
            return JsonResponse({
                'status': 'error',
                'code': 'NOT_LOGGED_IN',
                'message': 'Authentication required. Please login first.',
            }, status=401)

        email = user.username
        request.app_user_email = email
        return view_func(request, *args, **kwargs)

    return _wrapped_view
