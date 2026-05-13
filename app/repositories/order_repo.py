from app.models import Order
from core.constants import OrderStatus, PaymentGateway


class OrderRepository:

    def create(self, *, user, plan, gateway_order_id, amount, currency='INR', gateway=PaymentGateway.RAZORPAY, notes=None):
        return Order.objects.create(
            user=user,
            plan=plan,
            gateway=gateway,
            gateway_order_id=gateway_order_id,
            amount=amount,
            currency=currency,
            status=OrderStatus.CREATED,
            notes=notes or {},
        )

    def get_by_gateway_order_id(self, gateway_order_id):
        return Order.objects.select_related('user', 'plan').get(gateway_order_id=gateway_order_id)

    def mark_paid(self, order):
        order.status = OrderStatus.PAID
        order.save(update_fields=['status', 'updated_at'])
        return order

    def mark_failed(self, order):
        order.status = OrderStatus.FAILED
        order.save(update_fields=['status', 'updated_at'])
        return order
