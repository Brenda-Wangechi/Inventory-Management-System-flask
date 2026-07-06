import pytest
from inventory_api import app
from data_store import inventory_items, get_next_id


@pytest.fixture(autouse=True)
def client():
    app.testing = True
    with app.test_client() as client:
        yield client


def test_get_inventory(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    data = response.get_json()
    assert "inventory" in data
    assert isinstance(data["inventory"], list)


def test_get_inventory_item(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    item = response.get_json()
    assert item["id"] == 1
    assert item["product_name"] == "Organic Almond Milk"


def test_create_inventory_item(monkeypatch, client):
    created = {
        "product_name": "Test Cereal",
        "brand": "TestBrand",
        "barcode": "0123456789012",
        "quantity": 10,
        "price": 5.99,
    }

    monkeypatch.setattr("inventory_api.external_api.fetch_product_details", lambda barcode, product_name=None: {
        "product_name": "Test Cereal",
        "brand": "TestBrand",
        "ingredients": "Wheat, sugar, salt",
        "nutriments": {"energy_kcal": 110},
        "barcode": barcode,
    })

    response = client.post("/inventory", json=created)
    assert response.status_code == 201
    item = response.get_json()
    assert item["product_name"] == "Test Cereal"
    assert item["barcode"] == "0123456789012"
    assert item["ingredients"] == "Wheat, sugar, salt"


def test_update_inventory_item(monkeypatch, client):
    monkeypatch.setattr("inventory_api.external_api.fetch_product_details", lambda barcode, product_name=None: {
        "product_name": "Organic Almond Milk",
        "brand": "Silk",
        "ingredients": "Filtered water, almonds, cane sugar, sea salt, gellan gum",
        "nutriments": {"energy_kcal": 30},
        "barcode": barcode,
    })

    response = client.patch("/inventory/1", json={"price": 3.75, "quantity": 40})
    assert response.status_code == 200
    item = response.get_json()
    assert item["price"] == 3.75
    assert item["quantity"] == 40


def test_delete_inventory_item(client):
    next_id = get_next_id()
    new_item = {
        "id": next_id,
        "sku": "TEST001",
        "product_name": "Temporary",
        "brand": "Temp",
        "barcode": "0000000000000",
        "quantity": 1,
        "price": 1.0,
        "ingredients": "None",
        "nutriments": {},
        "status": 1,
    }
    inventory_items.append(new_item)
    response = client.delete(f"/inventory/{next_id}")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Item deleted"


def test_refresh_inventory_item(monkeypatch, client):
    monkeypatch.setattr("inventory_api.external_api.fetch_product_details", lambda barcode, product_name=None: {
        "product_name": "Organic Almond Milk",
        "brand": "Silk",
        "ingredients": "Updated ingredients",
        "nutriments": {"energy_kcal": 30},
        "barcode": barcode,
    })

    response = client.post("/inventory/1/refresh")
    assert response.status_code == 200
    item = response.get_json()
    assert item["ingredients"] == "Updated ingredients"
