from rest_framework import serializers

from app.models import Order, Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            'id', 'name', 'slug', 'duration_days',
            'price', 'currency', 'features', 'is_active',
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    days_remaining = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'status', 'start_date', 'end_date',
            'days_remaining', 'created_at', 'updated_at',
        ]

    def get_days_remaining(self, obj):
        from django.utils import timezone
        delta = obj.end_date - timezone.now()
        return max(0, delta.days)


class OrderSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'plan', 'gateway', 'gateway_order_id',
            'amount', 'currency', 'status', 'created_at', 'updated_at',
        ]


class CreateOrderSerializer(serializers.Serializer):
    plan_slug = serializers.SlugField()


class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature = serializers.CharField()
