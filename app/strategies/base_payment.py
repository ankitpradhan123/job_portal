from abc import ABC, abstractmethod


class BasePaymentGateway(ABC):
    """Common interface every payment gateway must implement.

    Adding a new gateway (Cashfree, Stripe, ...) = write a new subclass + register
    it in PaymentGatewayFactory. Nothing else changes.
    """

    @abstractmethod
    def get_name(self):
        ...

    @abstractmethod
    def create_order(self, amount_paise, currency, receipt, notes=None):
        """Return a dict with at least: order_id, amount, currency, public_key."""
        ...

    @abstractmethod
    def verify_payment_signature(self, order_id, payment_id, signature):
        """Raise on invalid signature."""
        ...

    @abstractmethod
    def verify_webhook_signature(self, payload, signature):
        """Raise on invalid webhook signature."""
        ...
