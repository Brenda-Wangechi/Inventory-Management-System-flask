# Third-party HTTP library for performing API requests.
import requests

# OpenFoodFacts endpoints for barcode lookup and search by product name.
OPENFOODFACTS_BARCODE_URL = "https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
OPENFOODFACTS_SEARCH_URL = "https://world.openfoodfacts.org/cgi/search.pl"


def fetch_product_details(barcode=None, product_name=None, timeout=5):
    """Fetch product details from OpenFoodFacts using barcode or product name."""
    if barcode:
        # Use the barcode lookup endpoint when a barcode is available.
        url = OPENFOODFACTS_BARCODE_URL.format(barcode=barcode)
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            if data.get("status") != 1:
                # Product was not found.
                return None
            return _normalize_product_data(data.get("product", {}))
        except (requests.RequestException, ValueError):
            # Any network or JSON parsing issue returns None.
            return None

    if product_name:
        # Search for the product using the product name if barcode is absent.
        params = {
            "search_terms": product_name,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1,
        }
        try:
            response = requests.get(OPENFOODFACTS_SEARCH_URL, params=params, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            products = data.get("products", [])
            if not products:
                return None
            # Use the first matching product from the search results.
            return _normalize_product_data(products[0])
        except (requests.RequestException, ValueError):
            return None

    # Return None if neither barcode nor product name was provided.
    return None


def _normalize_product_data(raw):
    """Convert raw OpenFoodFacts payload into the inventory schema."""
    return {
        "product_name": raw.get("product_name") or raw.get("product_name_en"),
        "brand": raw.get("brands"),
        "ingredients": raw.get("ingredients_text"),
        "nutriments": raw.get("nutriments", {}),
        "barcode": raw.get("code"),
        "image_url": raw.get("image_front_url"),
    }
