# In-memory list of inventory items used as a mock database.
# Each item has an ID, SKU, product details, quantity, price, and optional nutrition details.
inventory_items = [
    {
        "id": 1,
        "sku": "100001",
        "product_name": "Organic Almond Milk",
        "brand": "Silk",
        "barcode": "0001234567890",
        "quantity": 35,
        "price": 3.49,
        "ingredients": "Filtered water, almonds, cane sugar, sea salt, gellan gum",
        "nutriments": {"energy_kcal": 30, "fat": 2.5, "carbohydrates": 1.0},
        "status": 1,
    },
    {
        "id": 2,
        "sku": "100002",
        "product_name": "Organic Whole Wheat Bread",
        "brand": "Local Bakery",
        "barcode": "0009876543210",
        "quantity": 20,
        "price": 4.25,
        "ingredients": "Whole wheat flour, water, yeast, salt, honey",
        "nutriments": {"energy_kcal": 110, "fat": 1.5, "carbohydrates": 22.0},
        "status": 1,
    },
    {
        "id": 3,
        "sku": "100003",
        "product_name": "Extra Virgin Olive Oil",
        "brand": "Mediterraneo",
        "barcode": "0001122334455",
        "quantity": 12,
        "price": 12.99,
        "ingredients": "Extra virgin olive oil",
        "nutriments": {"energy_kcal": 120, "fat": 14.0, "carbohydrates": 0.0},
        "status": 1,
    },
]


def find_item(item_id):
    """Return the first item matching the requested ID, or None if missing."""
    return next((item for item in inventory_items if item["id"] == item_id), None)


def get_next_id():
    """Return a new sequential ID based on the current items in inventory."""
    if not inventory_items:
        return 1
    return max(item["id"] for item in inventory_items) + 1
