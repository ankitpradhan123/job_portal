from django.conf import settings
from django.db import models

from core.base_models import TimeStampedModel
from core.constants import (
    OrderStatus,
    PaymentGateway,
    PaymentStatus,
    SubscriptionStatus,
)


class Plan(TimeStampedModel):
    """One row per SKU shown on the pricing page.

    Adding a new duration (3-month, 6-month, etc.) is just an INSERT.

    Example seed:
      Pro Monthly  — slug=pro_monthly, duration_days=30,  price=499
      Pro Yearly   — slug=pro_yearly,  duration_days=365, price=4990
    """
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=50, unique=True)
    duration_days = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    features = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = '"app"."plan"'
        ordering = ['price']

    def __str__(self):
        return f'{self.name} ({self.currency} {self.price} / {self.duration_days}d)'


class Subscription(TimeStampedModel):
    """User's currently-effective subscription period.

    Renewal extends end_date in place rather than creating a new row, so each
    user has at most one Subscription. Audit trail lives in Order/Payment.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription'
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='subscriptions')
    status = models.CharField(
        max_length=20, choices=SubscriptionStatus.CHOICES, default=SubscriptionStatus.ACTIVE
    )
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(db_index=True)

    class Meta:
        db_table = '"app"."subscription"'

    def __str__(self):
        return f'{self.user.email} — {self.plan.name} ({self.status})'


class Order(TimeStampedModel):
    """Each 'intent to pay'. Maps 1:1 to a gateway order id."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders'
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='orders')
    gateway = models.CharField(
        max_length=20, choices=PaymentGateway.CHOICES, default=PaymentGateway.RAZORPAY
    )
    gateway_order_id = models.CharField(max_length=255, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=OrderStatus.CHOICES, default=OrderStatus.CREATED)
    notes = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = '"app"."order"'
        ordering = ['-created_at']

    def __str__(self):
        return f'Order {self.gateway_order_id} ({self.user.email}, {self.status})'


class Payment(TimeStampedModel):
    """Concrete payment event (success or failure) attached to an Order."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments'
    )
    gateway_payment_id = models.CharField(max_length=255, unique=True, db_index=True)
    gateway_signature = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=PaymentStatus.CHOICES)
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = '"app"."payment"'
        ordering = ['-created_at']

    def __str__(self):
        return f'Payment {self.gateway_payment_id} ({self.status})'
