from dataclasses import dataclass, field
from typing import List
from .order_status import OrderStatus
from .money import Money
from .order_line import OrderLine


@dataclass
class Order:
    id: str
    customer_id: str
    status: OrderStatus = OrderStatus.CREATED
    lines: List[OrderLine] = field(default_factory=list)

    def add_line(self, product_id: str, product_name: str, quantity: int, unit_price: Money):
        if self.status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять оплаченный заказ")
        line = OrderLine(
            product_id=product_id,
            product_name=product_name,
            quantity=quantity,
            unit_price=unit_price
        )
        self.lines.append(line)

    def remove_line(self, product_id: str):
        if self.status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять оплаченный заказ")

        self.lines = [line for line in self.lines if line.product_id != product_id]

    def calculate_total(self) -> Money:
        if not self.lines:
            return Money(0, "USD")

        total = Money(0, self.lines[0].unit_price.currency)
        for line in self.lines:
            total = total + line.calculate_total()
        return total

    def pay(self):
        if self.status == OrderStatus.PAID:
            raise ValueError("Заказ уже оплачен")

        if not self.lines:
            raise ValueError("Нельзя оплатить пустой заказ")
        calculated_total = self.calculate_total()
        self.status = OrderStatus.PAID

    def is_paid(self) -> bool:
        return self.status == OrderStatus.PAID