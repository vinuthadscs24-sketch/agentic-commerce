import json
import os
from typing import List, Optional

PRODUCTS_FILE = os.path.join(os.path.dirname(__file__), "../data/products.json")

def load_products() -> List[dict]:
    with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def search_products(
    category: Optional[str] = None,
    color: Optional[str] = None,
    brand: Optional[str] = None,
    max_price: Optional[float] = None
) -> List[dict]:
    products = load_products()
    results = []
    
    for item in products:
        if category and category.lower() not in item["category"].lower():
            continue
        if color and color.lower() != item["color"].lower():
            continue
        if brand and brand.lower() != item["brand"].lower():
            continue
        if max_price is not None and item["price"] > max_price:
            continue
        results.append(item)
        
    return results