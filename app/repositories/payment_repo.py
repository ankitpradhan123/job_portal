from app.models import Payment
from core.constants import PaymentStatus


class PaymentRepository:

    def record_success(self, *, order, gateway_payment_id, signature='', amount, currency='INR', raw_payload=None):
        return Payment.objects.create(
            order=order,
            user=order.user,
            gateway_payment_id=gateway_payment_id,
            gateway_signature=signature,
            amount=amount,
            currency=currency,
            status=PaymentStatus.SUCCESS,
            raw_payload=raw_payload or {},
        )

    def record_failure(self, *, order, gateway_payment_id, amount, currency='INR', raw_payload=None):
        return Payment.objects.create(
            order=order,
            user=order.user,
            gateway_payment_id=gateway_payment_id,
            gateway_signature='',
            amount=amount,
            currency=currency,
            status=PaymentStatus.FAILED,
            raw_payload=raw_payload or {},
        )

    def exists_for_payment_id(self, gateway_payment_id):
        return Payment.objects.filter(gateway_payment_id=gateway_payment_id).exists()
