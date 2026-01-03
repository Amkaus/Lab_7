from domain.money import Money
from application.interfaces.payment_gateway import PaymentGateway


class FakePaymentGateway(PaymentGateway):
    def __init__(self, always_succeed: bool = True):
        self.always_succeed = always_succeed
        self.charges_log = []

    def charge(self, order_id: str, amount: Money) -> bool:
        self.charges_log.append({
            'order_id': order_id,
            'amount': amount,
            'currency': amount.currency
        })

        if self.always_succeed:
            return True
        return amount.amount <= 1000