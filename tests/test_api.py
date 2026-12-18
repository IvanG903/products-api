from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_products():
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_product():
    response = client.get("/api/v1/products/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Laptop"


def test_get_missing_product_returns_404():
    response = client.get("/api/v1/products/999")
    assert response.status_code == 404

def test_filter_by_max_price():
    response = client.get("/api/v1/products?max_price=100")
    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert names == ["Mouse", "Keyboard"]