class OrderRepository:
    """Stores and retrieves restaurant orders."""

    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        return self._orders.get(order_id)

    def delete(self, order_id):
        if order_id in self._orders:
            del self._orders[order_id]

    def all(self):
        return self._orders.values()