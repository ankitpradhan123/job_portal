from django.conf import settings
from django.urls import path
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenRefreshView

from .views import GoogleLoginView, LogoutView, MeView, PreferencesView

urlpatterns = [
    path('google/', GoogleLoginView.as_view(), name='auth-google'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('preferences/', PreferencesView.as_view(), name='auth-preferences'),
    # path('test/login/', TemplateView.as_view(
    #     template_name='google_login_test.html',
    #     extra_context={'google_client_id': settings.GOOGLE_OAUTH_CLIENT_ID},
    # ), name='test-login'),
]
