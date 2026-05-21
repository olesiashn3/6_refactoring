import os
from typing import List

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.models.models import Dish, Order
from src.repositories.order_repository import OrderRepository
from src.services.restaurant_service import RestaurantService


class DishCreate(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=1)


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=1)
    dishes: List[str] = Field(..., min_length=1)


def create_service():
    service = RestaurantService(OrderRepository())
    service.add_dish_to_menu(Dish("Pizza", 200))
    service.add_dish_to_menu(Dish("Pasta", 150))
    service.add_dish_to_menu(Dish("Salad", 90))
    return service


app = FastAPI(
    title=os.getenv("APP_NAME", "Restaurant DevOps Lab"),
    version="1.0.0",
)
restaurant_service = create_service()


def serialize_order(order: Order):
    return {
        "order_id": order.order_id,
        "customer": {
            "customer_id": order.customer.customer_id,
            "name": order.customer.name,
        },
        "dishes": [
            {"name": dish.name, "price": dish.price}
            for dish in order.dishes
        ],
        "status": order.status,
    }


def get_database_status():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        return "not_configured"

    try:
        with psycopg.connect(database_url, connect_timeout=2) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        return "ok"
    except psycopg.Error:
        return "unavailable"


@app.get("/")
def root():
    return {
        "service": "Restaurant DevOps Lab",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "database": get_database_status(),
    }


@app.get("/menu")
def get_menu():
    return [
        {"name": dish.name, "price": dish.price}
        for dish in restaurant_service.menu
    ]


@app.post("/menu", status_code=201)
def add_dish(payload: DishCreate):
    try:
        dish = restaurant_service.add_dish_to_menu(
            Dish(payload.name, payload.price),
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return {"name": dish.name, "price": dish.price}


@app.post("/customers", status_code=201)
def create_customer(payload: CustomerCreate):
    try:
        customer = restaurant_service.register_customer(payload.name)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return {
        "customer_id": customer.customer_id,
        "name": customer.name,
    }


@app.post("/orders", status_code=201)
def create_order(payload: OrderCreate):
    customer = next(
        (
            item
            for item in restaurant_service.customers
            if item.name == payload.customer_name
        ),
        None,
    )

    try:
        order = restaurant_service.place_order(customer, payload.dishes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return serialize_order(order)


@app.get("/orders")
def list_orders():
    return [
        serialize_order(order)
        for order in restaurant_service.list_orders()
    ]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = restaurant_service.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    return serialize_order(order)


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int):
    try:
        order = restaurant_service.cancel_order(order_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return serialize_order(order)
