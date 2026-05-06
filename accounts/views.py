import json
import logging
from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.models import User as DjangoUser
from django.core.cache import cache
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from app.auth import api_login_required
from accounts.models import AppUser, Plan, Order,CouponUsage,Coupon, Payment, Subscription
from .services import create_razorpay_order, verify_webhook_signature

logger = logging.getLogger(__name__)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def google_login(request):
    """
    Verify Google id_token, check AppUser + subscription, create session.
    """
    token = request.data.get('id_token')
    print(token)
    if not token:
        return Response(
            {'status': 'error', 'message': 'id_token is required'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        idinfo = id_token.verify_oauth2_token(
            token, google_requests.Request(), settings.GOOGLE_OAUTH_CLIENT_ID
        )
    except ValueError:
        return Response(
            {'status': 'error', 'message': 'Invalid Google token'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    email = idinfo.get('email')
    name = idinfo.get('name', '')
    google_id = idinfo.get('sub')

    # Check AppUser exists
    try:
        app_user = AppUser.objects.get(email=email)
    except AppUser.DoesNotExist:
        return Response(
            {'status': 'error', 'code': 'NOT_MEMBER', 'message': 'Not a ClearTrend member'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Check is_active
    if not app_user.is_active:
        return Response(
            {'status': 'error', 'code': 'INACTIVE', 'message': 'Your account is inactive'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Check active subscription
    has_active_sub = app_user.subscriptions.filter(
        status='ACTIVE', end_date__gt=timezone.now()
    ).exists()
    if not has_active_sub:
        return Response(
            {'status': 'error', 'code': 'EXPIRED', 'message': 'Your subscription has expired'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Update google_id if not set
    if not app_user.google_id:
        app_user.google_id = google_id
        app_user.save(update_fields=['google_id', 'updated_at'])

    # Create or get Django auth user for session
    django_user, _ = DjangoUser.objects.get_or_create(
        username=email,
        defaults={'email': email, 'first_name': name},
    )

    # Create session
    login(request._request, django_user)

    # Cache member info
    cache.set(f'member:{email}', {
        'status': 'active',
        'user_id': app_user.id,
        'email': email,
        'name': name,
    }, 300)

    return Response({
        'status': 'success',
        'message': 'Login successful',
        'user': {
            'name': name,
            'email': email,
        },
    })


@api_view(['GET'])
def auth_status(request):
    if request.session.get("is_guest"):
        email = request.session.get("guest_email")

        cached = cache.get(f'guest:{email}')

        return Response({
            "status": "success",
            "user": {
                "name": cached.get("name") if cached else "",
                "email": email,
                "is_guest": True
            }
        })

    """Check if current session is valid and user has active subscription."""
    if not request.user.is_authenticated:
        return Response(
            {'status': 'error', 'code': 'NOT_LOGGED_IN', 'message': 'Not logged in'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    email = request.user.username
    cached = cache.get(f'member:{email}')
    if cached and cached.get('status') == 'active':
        return Response({
            'status': 'success',
            'user': {
                'name': cached['name'],
                'email': cached['email'],
            },
        })

    # Cache miss - check DB
    try:
        app_user = AppUser.objects.get(email=email)
    except AppUser.DoesNotExist:
        return Response(
            {'status': 'error', 'code': 'NOT_MEMBER', 'message': 'Not a ClearTrend member'},
            status=status.HTTP_403_FORBIDDEN,
        )

    if not app_user.is_active:
        return Response(
            {'status': 'error', 'code': 'INACTIVE', 'message': 'Account inactive'},
            status=status.HTTP_403_FORBIDDEN,
        )

    has_active_sub = app_user.subscriptions.filter(
        status='ACTIVE', end_date__gt=timezone.now()
    ).exists()
    if not has_active_sub:
        return Response(
            {'status': 'error', 'code': 'EXPIRED', 'message': 'Subscription expired'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Cache for next time
    cache.set(f'member:{email}', {
        'status': 'active',
        'user_id': app_user.id,
        'email': email,
        'name': app_user.name,
    }, 300)

    return Response({
        'status': 'success',
        'user': {'name': app_user.name, 'email': email},
    })


@api_view(['POST'])
@api_login_required
def logout_view(request):
    """Logout and clear session."""
    logout(request._request)
    return Response({'status': 'success', 'message': 'Logged out'})


@api_view(['GET'])
@api_login_required
def user_details(request):
    """Get full user profile + subscription info."""
    email = request.app_user_email
    try:
        app_user = AppUser.objects.get(email=email)
    except AppUser.DoesNotExist:
        return Response(
            {'status': 'error', 'message': 'User not found'},
            status=status.HTTP_404_NOT_FOUND,
        )

    # Get active subscription
    active_sub = app_user.subscriptions.filter(
        status='ACTIVE', end_date__gt=timezone.now()
    ).select_related('plan').first()

    subscription_info = None
    if active_sub:
        subscription_info = {
            'plan_name': active_sub.plan.plan_name,
            'start_date': active_sub.start_date.isoformat(),
            'end_date': active_sub.end_date.isoformat(),
            'days_remaining': max(0, (active_sub.end_date - timezone.now()).days),
        }

    return Response({
        'status': 'success',
        'user': {
            'name': app_user.name,
            'user_id':app_user.id,
            'email': app_user.email,
            'phone_no': app_user.phone_no,
            'user_status': app_user.user_status,
            'state': app_user.state,
            'country': app_user.country,
        },
        'subscription': subscription_info,
    })

@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def list_plans(request):
    """List all active plans (public endpoint)."""
    plans = Plan.objects.filter(is_active=True).values(
        'id', 'plan_name', 'duration_days', 'price', 'currency'
    )
    return Response({
        'status': 'success',
        'plans': list(plans),
    })


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def create_order(request):
    """Create Razorpay order for a plan."""
    email = request.data.get('email')
    name = request.data.get('name')
    phone_no = request.data.get('phone_no', '')
    country_code = request.data.get('country_code', '+91')
    plan_id = request.data.get('plan_id')
    coupon_code = request.data.get('coupon_code')

    if email:
        email = email.strip().lower()

    if not email or not name or not plan_id:
        return Response(
            {'status': 'error', 'message': 'email, name, and plan_id are required'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    # ✅ Gmail validation
    if not email.endswith('@gmail.com'):
        return Response(
            {'status': 'error', 'message': 'Only Gmail addresses are allowed'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        plan = Plan.objects.get(id=plan_id, is_active=True)
    except Plan.DoesNotExist:
        return Response(
            {'status': 'error', 'message': 'Plan not found'},
            status=status.HTTP_404_NOT_FOUND,
        )

    # Get or create AppUser
    app_user, created = AppUser.objects.get_or_create(
        email=email,
        defaults={
            'name': name,
            'phone_no': phone_no,
            'country_code': country_code,
            'user_status': 'PENDING_PAYMENT',
        },
    )
    coupon = None
    # final_amount = plan.price
    discount = 0
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            return Response(
                {'status': 'error', 'message': 'Invalid coupon'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Plan validation
        if coupon.plan_id != plan.id:
            return Response(
                {'status': 'error', 'message': 'Coupon not valid for this plan'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Expiry check
        if coupon.expiry_date and coupon.expiry_date < timezone.now():
            return Response(
                {'status': 'error', 'message': 'Coupon expired'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check already used
        already_used = CouponUsage.objects.filter(
            user__email=email,
            coupon=coupon
        ).exists()

        if already_used:
            return Response(
                {'status': 'error', 'message': 'Coupon already used'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        discount = coupon.discount_value

    final_amount = round(plan.price + (plan.price * Decimal("0.12")) - discount,0)

    # Create Razorpay order
    amount_paise = int(final_amount * 100)
    receipt = f'order_{app_user.id}_{plan.id}'

    razorpay_order = create_razorpay_order(
        amount_paise=amount_paise ,
        currency=plan.currency,
        receipt=receipt,
        notes={'user_email': email, 'plan_id': str(plan.id)},
    )

    # Save order in DB
    order = Order.objects.create(
        user=app_user,
        plan=plan,
        coupon=coupon,
        razorpay_order_id=razorpay_order['id'],
        amount=final_amount,
        currency=plan.currency,
        order_status='CREATED',
    )

    return Response({
        'status': 'success',
        'order_id': razorpay_order['id'],
        'amount': amount_paise,
        'currency': plan.currency,
        'key_id': settings.RAZORPAY_KEY_ID,
        'user': {
            'name': app_user.name,
            'email': app_user.email,
            'phone_no': app_user.phone_no,
            'country_code': app_user.country_code,
        },
    })

@csrf_exempt
@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def razorpay_webhook(request):
    """Handle Razorpay webhook (payment.captured event)."""
    signature = request.headers.get('X-Razorpay-Signature', '')
    payload = request.body.decode('utf-8')

    try:
        verify_webhook_signature(payload, signature)
    except Exception:
        logger.warning("Razorpay webhook signature verification failed")
        return Response(
            {'status': 'error', 'message': 'Invalid signature'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    event_data = json.loads(payload)
    event = event_data.get('event')

    if event == 'payment.captured':
        payment_entity = event_data['payload']['payment']['entity']
        razorpay_order_id = payment_entity['order_id']
        razorpay_payment_id = payment_entity['id']
        amount = payment_entity['amount'] / 100  # Convert paise to rupees

        try:
            order = Order.objects.select_related('user', 'plan', 'coupon').get(
                razorpay_order_id=razorpay_order_id
            )
        except Order.DoesNotExist:
            logger.error(f"Webhook: Order not found for {razorpay_order_id}")
            return Response({'status': 'error'}, status=status.HTTP_404_NOT_FOUND)

        # Idempotency: skip if already processed
        if order.order_status == 'PAID':
            logger.info(f"Webhook: Order {razorpay_order_id} already processed, skipping")
            return Response({'status': 'success', 'message': 'already processed'})

        # Update order
        order.order_status = 'PAID'
        order.save(update_fields=['order_status', 'updated_at'])

        # Create payment record
        Payment.objects.create(
            order=order,
            user=order.user,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_order_id=razorpay_order_id,
            razorpay_signature=signature,
            amount=amount,
            currency=order.currency,
            payment_status='SUCCESS',
        )

        # Activate user
        order.user.user_status = 'ACTIVE'
        order.user.is_active = True
        order.user.save(update_fields=['user_status', 'is_active', 'updated_at'])

        # Create or extend subscription
        now = timezone.now()
        duration = timedelta(days=order.plan.duration_days)

        active_sub = order.user.subscriptions.filter(
            status='ACTIVE', end_date__gt=now
        ).order_by('-end_date').first()

        if active_sub:
            # Extend from current end_date
            new_end = active_sub.end_date + duration
            active_sub.end_date = new_end
            active_sub.save(update_fields=['end_date', 'updated_at'])
        else:
            # New subscription
            Subscription.objects.create(
                user=order.user,
                plan=order.plan,
                status='ACTIVE',
                start_date=now,
                end_date=now + duration,
            )

        # Record coupon usage
        if order.coupon:
            CouponUsage.objects.get_or_create(user=order.user, coupon=order.coupon)

        # Invalidate cache
        cache.delete(f'member:{order.user.email}')

        logger.info(f"Payment successful: {razorpay_payment_id} for {order.user.email}")

    elif event == 'payment.failed':
        payment_entity = event_data['payload']['payment']['entity']
        razorpay_order_id = payment_entity.get('order_id')
        razorpay_payment_id = payment_entity.get('id')
        error_description = payment_entity.get('error_description', 'Unknown error')

        if not razorpay_order_id:
            logger.warning("Webhook: payment.failed event missing order_id")
            return Response({'status': 'success'})

        try:
            order = Order.objects.select_related('user').get(
                razorpay_order_id=razorpay_order_id
            )
        except Order.DoesNotExist:
            logger.error(f"Webhook: Order not found for failed payment {razorpay_order_id}")
            return Response({'status': 'success'})

        if order.order_status not in ('PAID',):
            order.order_status = 'FAILED'
            order.save(update_fields=['order_status', 'updated_at'])

            Payment.objects.create(
                order=order,
                user=order.user,
                razorpay_payment_id=razorpay_payment_id,
                razorpay_order_id=razorpay_order_id,
                razorpay_signature='',
                amount=order.amount,
                currency=order.currency,
                payment_status='FAILED',
            )

            logger.info(f"Payment failed: {razorpay_payment_id} for {order.user.email} — {error_description}")

    return Response({'status': 'success', 'message': 'webhook processed'})

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def validate_coupon(request):
    email = request.data.get('email')
    coupon_code = request.data.get('coupon_code')
    plan_id = request.data.get('plan_id')

    try:
        coupon = Coupon.objects.get(code=coupon_code, is_active=True)
    except Coupon.DoesNotExist:
        return Response({'valid': False, 'message': 'Invalid coupon'})

    if coupon.plan_id != int(plan_id):
        return Response({'valid': False, 'message': 'Invalid for this plan'})

    already_used = CouponUsage.objects.filter(
        user__email=email,
        coupon=coupon
    ).exists()

    if already_used:
        return Response({'valid': False, 'message': 'Already used'})

    return Response({
        'valid': True,
        'discount': str(coupon.discount_value),
        'type': coupon.coupon_type
    })