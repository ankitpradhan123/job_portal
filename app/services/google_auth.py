from django.conf import settings
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token


class GoogleAuthService:
    """Verifies Google id_tokens and returns the verified user identity."""

    def verify(self, token):
        """Returns (email, name, google_sub) or raises ValueError on bad token."""
        if not token:
            raise ValueError('id_token is required')
        if not settings.GOOGLE_OAUTH_CLIENT_ID:
            raise ValueError('Google OAuth is not configured on the server')
        try:
            idinfo = id_token.verify_oauth2_token(
                token, google_requests.Request(), settings.GOOGLE_OAUTH_CLIENT_ID
            )
        except ValueError:
            raise ValueError('Invalid Google token')

        email = idinfo.get('email')
        if not email:
            raise ValueError('Google token did not include an email')
        if not idinfo.get('email_verified', False):
            raise ValueError('Google email is not verified')

        return email.strip().lower(), idinfo.get('name', ''), idinfo.get('sub')
