import pytest
from domain.order import Order
from domain.money import Money
from domain.order_status import OrderStatus
from infrastructure.repositories.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.payment_gateways.fake_payment_gateway import FakePaymentGateway
from application.use_cases.pay_order_use_case import PayOrderUseCase


class TestPayOrderUseCase:

    @pytest.fixture
    def setup(self):
        self.repository = InMemoryOrderRepository()
        self.payment_gateway = FakePaymentGateway()
        self.use_case = PayOrderUseCase(self.repository, self.payment_gateway)

    def test_successful_payment(self, setup):
        order = Order(id="order1", customer_id="customer1")
        order.add_line("prod1", "Товар 1", 2, Money(100))
        order.add_line("prod2", "Товар 2", 1, Money(200))
        self.repository.save(order)

        success, message = self.use_case.execute("order1")

        assert success == True
        assert message == "Оплата прошла успешно"

        paid_order = self.repository.get_by_id("order1")
        assert paid_order.is_paid() == True
        assert paid_order.status == OrderStatus.PAID

        assert len(self.payment_gateway.charges_log) == 1
        charge = self.payment_gateway.charges_log[0]
        assert charge['order_id'] == "order1"
        assert charge['amount'] == Money(400)  # 2*100 + 200

    def test_payment_empty_order(self, setup):
        order = Order(id="order2", customer_id="customer2")
        self.repository.save(order)

        success, message = self.use_case.execute("order2")

        assert success == False
        assert "Нельзя оплатить пустой заказ" in message

        unchanged_order = self.repository.get_by_id("order2")
        assert unchanged_order.is_paid() == False

    def test_double_payment(self, setup):
        order = Order(id="order3", customer_id="customer3")
        order.add_line("prod1", "Товар 1", 1, Money(100))
        order.pay()  # Оплачиваем напрямую
        self.repository.save(order)

        success, message = self.use_case.execute("order3")

        assert success == False
        assert "Заказ уже оплачен" in message

    def test_cannot_modify_after_payment(self, setup):
        order = Order(id="order4", customer_id="customer4")
        order.add_line("prod1", "Товар 1", 1, Money(100))

        success, message = self.use_case.execute("order4")
        assert success == True

        paid_order = self.repository.get_by_id("order4")

        with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
            paid_order.add_line("prod2", "Товар 2", 1, Money(200))

        with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
            paid_order.remove_line("prod1")

    def test_correct_total_calculation(self, setup):
        order = Order(id="order5", customer_id="customer5")
        order.add_line("prod1", "Товар 1", 3, Money(150))  # 450
        order.add_line("prod2", "Товар 2", 2, Money(75))  # 150
        order.add_line("prod3", "Товар 3", 1, Money(400))  # 400
        self.repository.save(order)

        success, message = self.use_case.execute("order5")
        assert success == True

        charge = self.payment_gateway.charges_log[0]
        assert charge['amount'] == Money(1000)  # 450 + 150 + 400
        paid_order = self.repository.get_by_id("order5")
        calculated_total = paid_order.calculate_total()
        assert calculated_total == Money(1000)

    def test_order_not_found(self, setup):
        success, message = self.use_case.execute("non_existent")
        assert success == False
        assert "не найден" in message