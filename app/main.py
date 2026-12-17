"""Products API - учебен проект.

Стартиране локално:
    uvicorn app.main:app --reload
След това отвори http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

API_VERSION = "1.0.0"

app = FastAPI(title="Products API", version=API_VERSION)


class Product(BaseModel):
    id: int
    name: str


# Вместо база данни държим данните в паметта - за обучение е достатъчно.
PRODUCTS: list[Product] = [
    Product(id=1, name="Laptop"),
    Product(id=2, name="Mouse"),
    Product(id=3, name="Keyboard"),
]


@app.get("/health")
def health() -> dict:
    """Проверка дали услугата работи (използва се от CI/CD и хостинга)."""
    return {"status": "ok", "version": API_VERSION}


@app.get("/api/v1/products")
def list_products() -> list[Product]:
    return PRODUCTS


@app.get("/api/v1/products/{product_id}")
def get_product(product_id: int) -> Product:
    for product in PRODUCTS:
        if product.id == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")
