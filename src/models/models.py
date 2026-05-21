from dataclasses import dataclass
from typing import List


@dataclass
class Dish:
    name: str
    price: float


@dataclass
class Customer:
    customer_id: int
    name: str


@dataclass
class Order:
    order_id: int
    customer: Customer
    dishes: List[Dish]
    status: str = "Pending"