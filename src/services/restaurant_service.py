from src.models.models import Customer, Order


class RestaurantService:
    """Business logic for menu management and customer orders."""

    def __init__(self, repository):
        self.repository = repository
        self.menu = []
        self.customers = []
        self._next_customer_id = 1
        self._next_order_id = 1

    def add_dish_to_menu(self, dish):
        if self.find_dish(dish.name) is not None:
            raise ValueError(f"Dish '{dish.name}' already exists in menu")

        self.menu.append(dish)
        return dish

    def find_dish(self, dish_name):
        return next(
            (dish for dish in self.menu if dish.name == dish_name),
            None,
        )

    def register_customer(self, name):
        if not name:
            raise ValueError("Customer name is required")

        customer = Customer(self._next_customer_id, name)
        self._next_customer_id += 1
        self.customers.append(customer)
        return customer

    def place_order(self, customer, dish_names):
        if customer is None or customer not in self.customers:
            raise ValueError("Customer not found")

        dishes = []
        for dish_name in dish_names:
            dish = self.find_dish(dish_name)
            if dish is None:
                raise ValueError(f"Dish '{dish_name}' not in menu")
            dishes.append(dish)

        order = Order(self._next_order_id, customer, dishes)
        self._next_order_id += 1
        self.repository.save(order)
        return order

    def get_order(self, order_id):
        return self.repository.get_by_id(order_id)

    def cancel_order(self, order_id):
        order = self.repository.get_by_id(order_id)
        if order is None:
            raise ValueError("Order not found")

        order.status = "Cancelled"
        self.repository.save(order)
        return order

    def list_orders(self):
        return list(self.repository.all())
