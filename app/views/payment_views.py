import json
import logging

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Order, Plan
from app.repositories.plan_repo import PlanRepository
from app.serializers.subscription import (
    CreateOrderSerializer,
    OrderSerializer,
    PlanSerializer,
    SubscriptionSerializer,
    VerifyPaymentSerializer,
)
from app.services.payment import PaymentService

logger = logging.getLogger(__name__)


class PlanListView(generics.ListAPIView):
    """Public pricing page. No subscription required."""
    permission_classes = [AllowAny]
    pagination_class = None
    serializer_class = PlanSerializer

    def get_queryset(self):
        return PlanRepository().list_active()


class MySubscriptionView(APIView):
    """Returns the current user's subscription details (status + days remaining)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from app.services.subscription import SubscriptionService
        sub = SubscriptionService().get_subscription(request.user)
        if not sub:
            return Response({'subscription': None})
        return Response({'subscription': SubscriptionSerializer(sub).data})


class CreateOrderView(APIView):
    """Authenticated user requests a payment order for a chosen Plan slug.

    Auth: user must be logged in but does NOT need an active subscription
    (otherwise renewals can't be paid for). They DO need to exist + be active.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            plan = PlanRepository().get_by_slug(serializer.validated_data['plan_slug'])
        except Plan.DoesNotExist:
            return Response({'error': 'Plan not found.'}, status=status.HTTP_404_NOT_FOUND)

        result = PaymentService().create_order(user=request.user, plan=plan)
        return Response({
            'order_id': result['gateway_order_id'],
            'amount': result['amount_paise'],
            'currency': result['currency'],
            'public_key': result['public_key'],
            'plan': PlanSerializer(plan).data,
        }, status=status.HTTP_201_CREATED)


class VerifyPaymentView(APIView):
    """Called by the frontend after Razorpay Checkout returns the signed payload."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            result = PaymentService().verify_and_activate(
                gateway_order_id=data['razorpay_order_id'],
                gateway_payment_id=data['razorpay_payment_id'],
                signature=data['razorpay_signature'],
            )
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as exc:
            logger.warning('Payment verification failed: %s', exc)
            return Response({'error': 'Invalid payment signature.'}, status=status.HTTP_400_BAD_REQUEST)

        if result.get('idempotent'):
            return Response({'status': 'already_processed'})

        return Response({
            'status': 'success',
            'order': OrderSerializer(result['order']).data,
            'subscription': SubscriptionSerializer(result['subscription']).data,
        })


class RazorpayWebhookView(APIView):
    """Server-to-server callback from Razorpay. Signature-verified via webhook secret.

    NOT protected by IsActiveSubscriber — Razorpay obviously can't have a user JWT.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        signature = request.headers.get('X-Razorpay-Signature', '')
        try:
            event_payload = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return Response({'error': 'Invalid JSON.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            result = PaymentService().handle_webhook(
                payload_bytes=request.body,
                signature=signature,
                event_payload=event_payload,
            )
        except Exception as exc:
            logger.warning('Razorpay webhook rejected: %s', exc)
            return Response({'error': 'Invalid signature.'}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'status': 'ok', 'detail': result})
