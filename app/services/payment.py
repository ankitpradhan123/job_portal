import logging

from django.db import transaction

from app.factories.payment_factory import PaymentGatewayFactory
from app.repositories.order_repo import OrderRepository
from app.repositories.payment_repo import PaymentRepository
from app.repositories.plan_repo import PlanRepository
from app.services.subscription import SubscriptionService
from core.constants import OrderStatus, PaymentGateway

logger = logging.getLogger(__name__)


class PaymentService:
    """Orchestrates the create-order / verify / webhook flow.

    Both the `/verify/` endpoint (called by the frontend after Razorpay Checkout)
    and the Razorpay webhook route end up calling `activate_from_payment()`. That
    method is idempotent: if the order is already PAID, it returns the existing
    subscription without re-charging anything.
    """

    def __init__(self, gateway_name=PaymentGateway.RAZORPAY):
        self.gateway = PaymentGatewayFactory.create(gateway_name)
        self.orders = OrderRepository()
        self.payments = PaymentRepository()
        self.plans = PlanRepository()
        self.subscriptions = SubscriptionService()

    # --- Create order ---

    def create_order(self, *, user, plan):
        amount_paise = int(plan.price * 100)
        receipt = f'order_{user.id}_{plan.slug}'

        gateway_resp = self.gateway.create_order(
            amount_paise=amount_paise,
            currency=plan.currency,
            receipt=receipt,
            notes={'user_id': str(user.id), 'plan_slug': plan.slug, 'email': user.email},
        )
        order = self.orders.create(
            user=user,
            plan=plan,
            gateway_order_id=gateway_resp['order_id'],
            amount=plan.price,
            currency=plan.currency,
            gateway=self.gateway.get_name(),
            notes={'receipt': receipt},
        )
        return {
            'order': order,
            'gateway_order_id': gateway_resp['order_id'],
            'amount_paise': gateway_resp['amount'],
            'currency': gateway_resp['currency'],
            'public_key': gateway_resp['public_key'],
        }

    # --- Verify (called from the user's browser) ---

    @transaction.atomic
    def verify_and_activate(self, *, gateway_order_id, gateway_payment_id, signature):
        order = self.orders.get_by_gateway_order_id(gateway_order_id)
        if order.status == OrderStatus.PAID:
            return self._already_paid_response(order)

        self.gateway.verify_payment_signature(gateway_order_id, gateway_payment_id, signature)
        return self._finalize(
            order=order,
            gateway_payment_id=gateway_payment_id,
            signature=signature,
            raw_payload={},
        )

    # --- Webhook (called server-to-server by Razorpay) ---

    @transaction.atomic
    def handle_webhook(self, *, payload_bytes, signature, event_payload):
        self.gateway.verify_webhook_signature(payload_bytes.decode('utf-8'), signature)

        event = event_payload.get('event')
        if event == 'payment.captured':
            payment_entity = event_payload['payload']['payment']['entity']
            order = self.orders.get_by_gateway_order_id(payment_entity['order_id'])
            if order.status == OrderStatus.PAID:
                return self._already_paid_response(order)
            return self._finalize(
                order=order,
                gateway_payment_id=payment_entity['id'],
                signature=signature,
                raw_payload=payment_entity,
            )

        if event == 'payment.failed':
            payment_entity = event_payload['payload']['payment']['entity']
            try:
                order = self.orders.get_by_gateway_order_id(payment_entity.get('order_id'))
            except Exception:
                logger.warning('payment.failed for unknown order: %s', payment_entity.get('order_id'))
                return {'status': 'ignored'}
            if order.status not in (OrderStatus.PAID,):
                self.orders.mark_failed(order)
                self.payments.record_failure(
                    order=order,
                    gateway_payment_id=payment_entity.get('id', ''),
                    amount=order.amount,
                    currency=order.currency,
                    raw_payload=payment_entity,
                )
            return {'status': 'recorded_failure'}

        logger.info('Unhandled Razorpay webhook event: %s', event)
        return {'status': 'ignored'}

    # --- Internals ---

    def _finalize(self, *, order, gateway_payment_id, signature, raw_payload):
        # Defensive: if we somehow already recorded this exact payment, do nothing.
        if self.payments.exists_for_payment_id(gateway_payment_id):
            return self._already_paid_response(order)

        self.orders.mark_paid(order)
        payment = self.payments.record_success(
            order=order,
            gateway_payment_id=gateway_payment_id,
            signature=signature,
            amount=order.amount,
            currency=order.currency,
            raw_payload=raw_payload or {},
        )
        subscription = self.subscriptions.activate_or_extend(order.user, order.plan)

        # Fire signal so listeners (email, analytics) run async
        from app.signals.handlers import payment_succeeded
        payment_succeeded.send(
            sender=self.__class__,
            user=order.user,
            order=order,
            payment=payment,
            subscription=subscription,
        )
        return {
            'order': order,
            'payment': payment,
            'subscription': subscription,
        }

    @staticmethod
    def _already_paid_response(order):
        return {'order': order, 'idempotent': True}
