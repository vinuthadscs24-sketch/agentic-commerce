from typing import Dict, Optional
from backend.services.catalog import load_products

SESSION_CART: Dict[str, int] = {}

def get_product_by_id(product_id: str) -> Optional[dict]:
    products = load_products()
    for item in products:
        if item["id"].upper() == product_id.upper():
            return item
    return None

def add_to_cart(product_id: str, quantity: int = 1) -> dict:
    product = get_product_by_id(product_id)
    if not product:
        return {"success": False, "message": f"Product '{product_id}' not found."}
    
    current_in_cart = SESSION_CART.get(product_id.upper(), 0)
    requested_total = current_in_cart + quantity

    if product["stock"] < requested_total:
        return {
            "success": False, 
            "message": f"Cannot add {quantity} units. Only {product['stock']} units available."
        }
    
    SESSION_CART[product_id.upper()] = requested_total
    return {
        "success": True, 
        "message": f"Added {quantity} unit(s) of '{product['name']}' to cart.",
        "cart_total_items": sum(SESSION_CART.values())
    }

def view_cart() -> dict:
    items = []
    total_price = 0.0

    for pid, qty in SESSION_CART.items():
        product = get_product_by_id(pid)
        if product:
            subtotal = product["price"] * qty
            total_price += subtotal
            items.append({
                "product_id": pid,
                "name": product["name"],
                "price": product["price"],
                "quantity": qty,
                "subtotal": subtotal
            })
            
    return {
        "items": items,
        "total_items": sum(SESSION_CART.values()),
        "total_price": total_price
    }