from app.strategies.razorpay import RazorpayGateway
from core.constants import PaymentGateway


class PaymentGatewayFactory:
    """Returns a payment gateway strategy by identifier.

    Adding a new gateway: implement BasePaymentGateway in a new strategy class,
    then add a branch here.
    """

    @staticmethod
    def create(gateway_name=PaymentGateway.RAZORPAY, **kwargs):
        if gateway_name == PaymentGateway.RAZORPAY:
            return RazorpayGateway(**kwargs)
        raise ValueError(f'Unsupported payment gateway: {gateway_name}')
