from abc import ABC, abstractmethod
from domain.money import Money


class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, order_id: str, amount: Money) -> bool:
        pass