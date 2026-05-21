import pytest

from src.models.models import Dish
from src.repositories.order_repository import OrderRepository
from src.services.restaurant_service import RestaurantService


@pytest.fixture
def service():
    repo = OrderRepository()
    svc = RestaurantService(repo)
    svc.add_dish_to_menu(Dish("Pizza", 200))
    return svc


# Positive service scenarios.
def test_register_user_success(service):
    user = service.register_customer("Olesia")
    assert user.name == "Olesia"
    assert user.customer_id == 1


def test_place_order_success(service):
    user = service.register_customer("Olesia")
    order = service.place_order(user, ["Pizza"])
    assert order.status == "Pending"
    assert order.dishes[0].name == "Pizza"


def test_find_dish_success(service):
    dish = service.find_dish("Pizza")
    assert dish.price == 200


def test_cancel_order_success(service):
    user = service.register_customer("Olesia")
    order = service.place_order(user, ["Pizza"])
    cancelled = service.cancel_order(order.order_id)
    assert cancelled.status == "Cancelled"


# Negative service scenarios.
def test_place_order_non_existent_dish(service):
    user = service.register_customer("Olesia")
    with pytest.raises(ValueError, match="not in menu"):
        service.place_order(user, ["Sushi"])


def test_place_order_without_customer(service):
    with pytest.raises(ValueError, match="Customer not found"):
        service.place_order(None, ["Pizza"])


def test_cancel_non_existent_order(service):
    with pytest.raises(ValueError, match="Order not found"):
        service.cancel_order(999)


def test_find_non_existent_dish(service):
    dish = service.find_dish("Beer")
    assert dish is None