from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import UserPreference, UserProfile
from .serializers import (
    GoogleLoginSerializer,
    UserPreferenceSerializer,
    UserProfileSerializer,
    UserSerializer,
)


class GoogleLoginView(APIView):
    """Sole authentication entrypoint.

    Verifies a Google id_token, then requires the user to exist in our DB,
    be active, and have an active subscription. Otherwise: 403 with
    'Please contact administrator.'
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Defer imports to avoid circular dependencies at app startup
        from app.services.google_auth import GoogleAuthService
        from app.services.subscription import SubscriptionService

        try:
            email, name, google_id = GoogleAuthService().verify(serializer.validated_data['id_token'])
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_401_UNAUTHORIZED)

        from .models import CustomUser
        contact_admin = {'error': 'Please contact administrator.', 'code': 'NOT_AUTHORISED'}

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response(contact_admin, status=status.HTTP_403_FORBIDDEN)

        if not user.is_active:
            return Response(contact_admin, status=status.HTTP_403_FORBIDDEN)

        if not SubscriptionService().has_active_subscription(user):
            return Response(contact_admin, status=status.HTTP_403_FORBIDDEN)

        # First-time login: store the Google sub for audit
        if not user.google_id:
            user.google_id = google_id
            user.save(update_fields=['google_id'])

        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
        except Exception:
            pass
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        user = request.user
        for field in ['first_name', 'last_name']:
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()

        profile_data = request.data.get('profile')
        if profile_data:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            serializer = UserProfileSerializer(profile, data=profile_data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

        return Response(UserSerializer(user).data)


class PreferencesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pref, _ = UserPreference.objects.get_or_create(user=request.user)
        return Response(UserPreferenceSerializer(pref).data)

    def patch(self, request):
        pref, _ = UserPreference.objects.get_or_create(user=request.user)
        serializer = UserPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
