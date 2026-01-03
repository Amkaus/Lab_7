from dataclasses import dataclass
from .money import Money


@dataclass
class OrderLine:
    product_id: str
    product_name: str
    quantity: int
    unit_price: Money

    def calculate_total(self) -> Money:
        """Расчет общей стоимости строки"""
        return Money(self.unit_price.amount * self.quantity, self.unit_price.currency)