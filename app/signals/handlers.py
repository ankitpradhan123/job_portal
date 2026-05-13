"""Custom Django signals + receivers for cross-cutting events.

Use signals so that ingestion / payment code stays decoupled from notifications,
analytics, etc. Listeners can run synchronously here, or hand off to Celery for
heavy async work.
"""
import logging

from django.dispatch import Signal, receiver

logger = logging.getLogger(__name__)


# --- Custom signals ---

# Sent by JobIngestionService after each successful ingestion run.
jobs_ingested = Signal()

# Sent by PaymentService after a payment is verified (or webhook captures).
payment_succeeded = Signal()


# --- Listeners ---

@receiver(payment_succeeded)
def on_payment_succeeded(sender, user, order, payment, subscription, **kwargs):
    """Log + queue a confirmation email task. Stays light; heavy work in Celery."""
    logger.info(
        'Payment success: user=%s order=%s payment=%s sub_end=%s',
        user.email, order.gateway_order_id, payment.gateway_payment_id, subscription.end_date,
    )
    # Defer email to Celery so the HTTP request returns fast.
    try:
        from app.tasks.subscriptions import send_payment_confirmation_email
        send_payment_confirmation_email.delay(payment.id)
    except Exception as exc:  # Celery may be down in dev — don't fail the webhook
        logger.warning('Could not queue confirmation email: %s', exc)


@receiver(jobs_ingested)
def on_jobs_ingested(sender, run, **kwargs):
    logger.info(
        'Ingestion run finished: source=%s fetched=%s created=%s updated=%s',
        run.source, run.jobs_fetched, run.jobs_created, run.jobs_updated,
    )
