from typing import Tuple
from domain.order import Order
from domain.money import Money
from application.interfaces.order_repository import OrderRepository
from application.interfaces.payment_gateway import PaymentGateway


class PayOrderUseCase:
    def __init__(self, order_repository: OrderRepository, payment_gateway: PaymentGateway):
        self.order_repository = order_repository
        self.payment_gateway = payment_gateway

    def execute(self, order_id: str) -> Tuple[bool, str]:
        try:
            order = self.order_repository.get_by_id(order_id)
            order.pay()

            amount_to_pay = order.calculate_total()
            payment_result = self.payment_gateway.charge(order_id, amount_to_pay)

            if not payment_result:
                raise ValueError("Платеж не был обработан платежным шлюзом")
            self.order_repository.save(order)

            return True, f"Заказ {order_id} успешно оплачен на сумму {amount_to_pay.amount} {amount_to_pay.currency}"

        except ValueError as e:
            return False, f"Ошибка оплаты заказа: {str(e)}"
        except Exception as e:
            return False, f"Неожиданная ошибка: {str(e)}"


class PayOrderUseCaseResult:
    def __init__(self, success: bool, message: str, order_id: str = None, amount_paid: Money = None):
        self.success = success
        self.message = message
        self.order_id = order_id
        self.amount_paid = amount_paid

    def __str__(self) -> str:
        return f"PayOrderUseCaseResult(success={self.success}, message='{self.message}')"