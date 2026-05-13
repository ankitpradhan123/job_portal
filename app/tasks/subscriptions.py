import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(name='app.send_payment_confirmation_email')
def send_payment_confirmation_email(payment_id):
    """Send a payment confirmation email after a successful payment.

    Phase 1: just logs. Wire in real email rendering when SendGrid/SES is set up.
    """
    from app.models import Payment
    try:
        payment = Payment.objects.select_related('order__plan', 'user').get(id=payment_id)
    except Payment.DoesNotExist:
        logger.warning('Payment %s not found for confirmation email', payment_id)
        return

    logger.info(
        'TODO email %s — Payment of %s %s for %s (order %s)',
        payment.user.email, payment.currency, payment.amount,
        payment.order.plan.name, payment.order.gateway_order_id,
    )


@shared_task(name='app.expire_overdue_subscriptions')
def expire_overdue_subscriptions():
    """Mark subscriptions whose end_date has passed as EXPIRED. Run daily via Celery beat."""
    from app.services.subscription import SubscriptionService
    count = SubscriptionService().expire_overdue()
    logger.info('Expired %s subscriptions', count)
    return count
