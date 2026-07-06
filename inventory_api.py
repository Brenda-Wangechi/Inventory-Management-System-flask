# Flask imports for building the web API.
from flask import Flask, jsonify, request, abort
from flask_cors import CORS

# Import the in-memory inventory dataset and helper functions.
from data_store import inventory_items, find_item, get_next_id
import external_api

# Create the Flask application instance and enable CORS for the React frontend.
app = Flask(__name__)
CORS(app)


@app.route("/inventory", methods=["GET"])
def get_inventory():
    """Return the full inventory list as JSON."""
    return jsonify({"inventory": inventory_items})


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_inventory_item(item_id):
    """Return a single inventory item by its numeric ID."""
    item = find_item(item_id)
    if item is None:
        # Return HTTP 404 if the requested item does not exist.
        abort(404, description="Item not found")
    return jsonify(item)


@app.route("/inventory", methods=["POST"])
def create_inventory_item():
    """Create a new inventory item from a JSON request payload."""
    payload = request.get_json(silent=True)
    if not payload:
        abort(400, description="JSON body is required")

    product_name = payload.get("product_name")
    barcode = payload.get("barcode")
    quantity = payload.get("quantity")
    price = payload.get("price")

    # Validate required fields for a new inventory item.
    if quantity is None or price is None:
        abort(400, description="quantity and price are required")

    next_id = get_next_id()
    new_item = {
        "id": next_id,
        "sku": payload.get("sku", f"SKU{next_id:06d}"),
        "product_name": product_name,
        "brand": payload.get("brand"),
        "barcode": barcode,
        "quantity": quantity,
        "price": price,
        "ingredients": payload.get("ingredients"),
        "nutriments": payload.get("nutriments", {}),
        "status": payload.get("status", 1),
    }

    # If we have a barcode or product name, enrich the item with external product data.
    if barcode or product_name:
        api_data = external_api.fetch_product_details(barcode=barcode, product_name=product_name)
        if api_data:
            new_item.update({k: v for k, v in api_data.items() if v is not None})

    inventory_items.append(new_item)
    return jsonify(new_item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_inventory_item(item_id):
    """Update fields on an existing inventory item."""
    item = find_item(item_id)
    if item is None:
        abort(404, description="Item not found")

    payload = request.get_json(silent=True)
    if not payload:
        abort(400, description="JSON body is required")

    # Only update allowed fields from the request payload.
    for key in ["product_name", "brand", "barcode", "quantity", "price", "ingredients", "status"]:
        if key in payload:
            item[key] = payload[key]

    # Refresh external product data if the product name or barcode changed.
    if payload.get("barcode") or payload.get("product_name"):
        api_data = external_api.fetch_product_details(barcode=item.get("barcode"), product_name=item.get("product_name"))
        if api_data:
            item.update({k: v for k, v in api_data.items() if v is not None})

    return jsonify(item)


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    """Delete an inventory item by its ID."""
    item = find_item(item_id)
    if item is None:
        abort(404, description="Item not found")
    inventory_items.remove(item)
    return jsonify({"message": "Item deleted"}), 200


@app.route("/inventory/<int:item_id>/refresh", methods=["POST"])
def refresh_inventory_item(item_id):
    """Refresh item details from OpenFoodFacts using the stored barcode or name."""
    item = find_item(item_id)
    if item is None:
        abort(404, description="Item not found")

    api_data = external_api.fetch_product_details(barcode=item.get("barcode"), product_name=item.get("product_name"))
    if not api_data:
        abort(502, description="Unable to fetch external product details")

    item.update({k: v for k, v in api_data.items() if v is not None})
    return jsonify(item)


if __name__ == "__main__":
    # Start the Flask development server when run directly.
    app.run(debug=True)
