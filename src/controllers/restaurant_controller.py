class RestaurantController:
    """Точка входу. Тільки передає виклики сервісу."""

    def __init__(self, service):
        self.service = service

    def handle_make_order(self, customer_name, dishes):
        try:
            # Спрощений пошук клієнта для демонстрації контролера
            cust = next(
                (
                    customer
                    for customer in self.service.customers
                    if customer.name == customer_name
                ),
                None,
            )
            order = self.service.place_order(cust, dishes)
            return f"Order {order.order_id} placed for {customer_name}"
        except Exception as e:
            return f"Error: {str(e)}"