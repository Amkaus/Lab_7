from typing import Dict, Optional
from domain.order import Order
from application.interfaces.order_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._storage: Dict[str, Order] = {}

    def get_by_id(self, order_id: str) -> Order:
        order = self._storage.get(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")
        return order

    def save(self, order: Order) -> None:
        self._storage[order.id] = order

    def clear(self):
        self._storage.clear()