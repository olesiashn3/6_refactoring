from fastapi.testclient import TestClient

from src.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_customer_and_order():
    customer_response = client.post(
        "/customers",
        json={"name": "Olesia"},
    )
    order_response = client.post(
        "/orders",
        json={"customer_name": "Olesia", "dishes": ["Pizza"]},
    )

    assert customer_response.status_code == 201
    assert order_response.status_code == 201
    assert order_response.json()["status"] == "Pending"


def test_create_order_with_unknown_dish():
    client.post("/customers", json={"name": "Ivan"})

    response = client.post(
        "/orders",
        json={"customer_name": "Ivan", "dishes": ["Sushi"]},
    )

    assert response.status_code == 400
    assert "not in menu" in response.json()["detail"]
