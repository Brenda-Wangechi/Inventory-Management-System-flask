# Inventory Management System

A Flask-based inventory management system with a CLI interface and OpenFoodFacts integration.

## Project Structure

- `inventory_api.py` - Flask REST API exposing CRUD inventory operations
- `data_store.py` - In-memory mock database array with sample products
- `external_api.py` - OpenFoodFacts integration for barcode / product lookup
- `cli.py` - CLI tool for interacting with the Flask API
- `tests/` - Unit tests for API and CLI behaviors
- `requirements.txt` - Python dependencies

## API Route Plan

### GET /inventory
- Input: none
- Output: JSON object with all inventory items
- Changes: none
- Triggered by: CLI `list`

### GET /inventory/<id>
- Input: path parameter `id`
- Output: JSON for a single item or 404
- Changes: none
- Triggered by: CLI `view <id>`

### POST /inventory
- Input: JSON body with `product_name`, `brand`, `barcode`, `quantity`, `price`
- Output: newly created item JSON with enriched OpenFoodFacts data when available
- Changes: adds a new item to the mock array
- Triggered by: CLI `add`

### PATCH /inventory/<id>
- Input: JSON body containing fields to update
- Output: updated item JSON
- Changes: updates existing item fields and refreshes external details if barcode/name changed
- Triggered by: CLI `update <id>`

### DELETE /inventory/<id>
- Input: path parameter `id`
- Output: success message JSON
- Changes: removes item from the mock array
- Triggered by: CLI `delete <id>`

### POST /inventory/<id>/refresh
- Input: path parameter `id`
- Output: updated item JSON after fetching OpenFoodFacts data
- Changes: updates item fields using external API details
- Triggered by: CLI `refresh <id>`

## Mock Data Model

Inventory items are stored in-memory in `data_store.py` as a Python list. Each item includes:

- `id`
- `sku`
- `product_name`
- `brand`
- `barcode`
- `quantity`
- `price`
- `ingredients`
- `nutriments`
- `status`

Sample OpenFoodFacts-style product details may look like:

```json
{
  "status": 1,
  "product": {
    "product_name": "Organic Almond Milk",
    "brands": "Silk",
    "ingredients_text": "Filtered water, almonds, cane sugar, ..."
  }
}
```

## Installation

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the API

```bash
python inventory_api.py
```

## CLI Usage

Start the Flask API first, then from another terminal run:

```bash
python cli.py list
python cli.py view 1
python cli.py add --name "New Item" --brand "Brand" --barcode "0123456789012" --quantity 5 --price 2.99
python cli.py update 1 --price 3.49 --quantity 10
python cli.py delete 1
python cli.py refresh 1
```

## Testing

Run tests with:

```bash
pytest
```

## Notes

- The data store is in-memory and resets each time the server restarts.
- The API refresh endpoint allows the CLI to look up external product data after adding an item.
- Unit tests use mock responses for external API and CLI calls.
