import uuid
from typing import Dict, Any
from backend.services.cart import SESSION_CART, view_cart

ORDERS: Dict[str, Any] = {}

def clear_cart() -> Dict[str, Any]:
    """Empties all items from the current cart."""
    SESSION_CART.clear()
    return {"success": True, "message": "Cart cleared."}

def create_checkout_summary() -> Dict[str, Any]:
    """Calculates final order summary and asks for explicit human confirmation."""
    cart = view_cart()
    if not cart["items"]:
        return {"success": False, "message": "Your cart is empty. Cannot checkout."}
    
    return {
        "success": True,
        "requires_confirmation": True,
        "total_amount": cart["total_price"],
        "items": cart["items"],
        "message": f"Order subtotal is INR {cart['total_price']}. Please explicitly reply 'CONFIRM ORDER' to complete your payment."
    }

def confirm_order_and_pay(user_confirmation: str) -> Dict[str, Any]:
    """Executes final payment and places order ONLY if user explicitly confirmed."""
    if user_confirmation.strip().upper() != "CONFIRM ORDER":
        return {
            "success": False, 
            "message": "Payment failed: Explicit text 'CONFIRM ORDER' was not provided."
        }
    
    cart = view_cart()
    if not cart["items"]:
        return {"success": False, "message": "Cart is empty."}
    
    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    ORDERS[order_id] = {
        "order_id": order_id,
        "items": cart["items"],
        "total_paid": cart["total_price"],
        "status": "CONFIRMED"
    }
    
    SESSION_CART.clear()
    return {
        "success": True,
        "order_id": order_id,
        "total_paid": cart["total_price"],
        "message": f"Payment successful! Order {order_id} has been placed."
    }