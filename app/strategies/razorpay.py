import razorpay
from django.conf import settings

from .base_payment import BasePaymentGateway


class RazorpayGateway(BasePaymentGateway):

    def __init__(self, key_id=None, key_secret=None, webhook_secret=None):
        self.key_id = key_id or settings.RAZORPAY_KEY_ID
        self.key_secret = key_secret or settings.RAZORPAY_KEY_SECRET
        self.webhook_secret = webhook_secret or settings.RAZORPAY_WEBHOOK_SECRET
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = razorpay.Client(auth=(self.key_id, self.key_secret))
        return self._client

    def get_name(self):
        return 'razorpay'

    def create_order(self, amount_paise, currency, receipt, notes=None):
        order = self.client.order.create(data={
            'amount': amount_paise,
            'currency': currency,
            'receipt': receipt,
            'notes': notes or {},
        })
        return {
            'order_id': order['id'],
            'amount': order['amount'],
            'currency': order['currency'],
            'public_key': self.key_id,
        }

    def verify_payment_signature(self, order_id, payment_id, signature):
        self.client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature,
        })

    def verify_webhook_signature(self, payload, signature):
        self.client.utility.verify_webhook_signature(payload, signature, self.webhook_secret)
