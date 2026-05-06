import logging

import razorpay
from django.conf import settings

logger = logging.getLogger(__name__)


def get_razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_SECRET))


def create_razorpay_order(amount_paise, currency, receipt, notes=None):
    client = get_razorpay_client()
    order_data = {
        'amount': amount_paise,
        'currency': currency,
        'receipt': receipt,
    }
    if notes:
        order_data['notes'] = notes
    return client.order.create(data=order_data)


def verify_webhook_signature(payload, signature):
    client = get_razorpay_client()
    client.utility.verify_webhook_signature(payload, signature, settings.RAZORPAY_WEBHOOK_SECRET)
