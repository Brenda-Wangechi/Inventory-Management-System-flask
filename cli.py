# Standard library imports for command parsing and JSON formatting.
import argparse
import json

# Third-party package for HTTP requests to the Flask API.
import requests

# Base URL for the local Flask inventory API.
API_BASE = "http://127.0.0.1:5000"


def format_output(data):
    """Format and print JSON output for CLI responses."""
    print(json.dumps(data, indent=2, sort_keys=True))


def list_items(args):
    """Send a GET request to list all inventory items."""
    response = requests.get(f"{API_BASE}/inventory")
    response.raise_for_status()
    format_output(response.json())


def view_item(args):
    """Send a GET request to view a specific inventory item by ID."""
    response = requests.get(f"{API_BASE}/inventory/{args.id}")
    response.raise_for_status()
    format_output(response.json())


def add_item(args):
    """Build payload from CLI arguments and create a new inventory item."""
    payload = {
        "product_name": args.name,
        "brand": args.brand,
        "barcode": args.barcode,
        "quantity": args.quantity,
        "price": args.price,
    }
    response = requests.post(f"{API_BASE}/inventory", json=payload)
    response.raise_for_status()
    format_output(response.json())


def update_item(args):
    """Update existing inventory item fields from CLI input."""
    payload = {}
    if args.name:
        payload["product_name"] = args.name
    if args.brand:
        payload["brand"] = args.brand
    if args.barcode:
        payload["barcode"] = args.barcode
    if args.quantity is not None:
        payload["quantity"] = args.quantity
    if args.price is not None:
        payload["price"] = args.price

    if not payload:
        print("No update fields specified.")
        return

    response = requests.patch(f"{API_BASE}/inventory/{args.id}", json=payload)
    response.raise_for_status()
    format_output(response.json())


def delete_item(args):
    """Delete an inventory item from the API by ID."""
    response = requests.delete(f"{API_BASE}/inventory/{args.id}")
    response.raise_for_status()
    format_output(response.json())


def refresh_item(args):
    """Trigger a refresh of external product data for an item."""
    response = requests.post(f"{API_BASE}/inventory/{args.id}/refresh")
    response.raise_for_status()
    format_output(response.json())


def main(argv=None):
    """Parse CLI commands and dispatch to the appropriate handler."""
    parser = argparse.ArgumentParser(description="Inventory management CLI for the Flask API")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Command to list all inventory items.
    subparsers.add_parser("list", help="List all inventory items")

    # Command to view a single inventory item.
    view_parser = subparsers.add_parser("view", help="View an inventory item")
    view_parser.add_argument("id", type=int, help="Item ID")

    # Command to add a new inventory item with required fields.
    add_parser = subparsers.add_parser("add", help="Add a new inventory item")
    add_parser.add_argument("--name", required=True, help="Product name")
    add_parser.add_argument("--brand", help="Brand name")
    add_parser.add_argument("--barcode", help="Product barcode")
    add_parser.add_argument("--quantity", type=int, required=True, help="Stock quantity")
    add_parser.add_argument("--price", type=float, required=True, help="Unit price")

    # Command to update fields on an existing inventory item.
    update_parser = subparsers.add_parser("update", help="Update an existing inventory item")
    update_parser.add_argument("id", type=int, help="Item ID")
    update_parser.add_argument("--name", help="New product name")
    update_parser.add_argument("--brand", help="New brand")
    update_parser.add_argument("--barcode", help="New barcode")
    update_parser.add_argument("--quantity", type=int, help="New stock quantity")
    update_parser.add_argument("--price", type=float, help="New price")

    # Command to remove an item from inventory.
    delete_parser = subparsers.add_parser("delete", help="Delete an inventory item")
    delete_parser.add_argument("id", type=int, help="Item ID")

    # Command to refresh product data from OpenFoodFacts.
    refresh_parser = subparsers.add_parser("refresh", help="Refresh item details from OpenFoodFacts")
    refresh_parser.add_argument("id", type=int, help="Item ID")

    args = parser.parse_args(argv)

    if args.command == "list":
        list_items(args)
    elif args.command == "view":
        view_item(args)
    elif args.command == "add":
        add_item(args)
    elif args.command == "update":
        update_item(args)
    elif args.command == "delete":
        delete_item(args)
    elif args.command == "refresh":
        refresh_item(args)


if __name__ == "__main__":
    # Run the CLI when the script is executed directly.
    main()
