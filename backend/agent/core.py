import os
from google import genai
from google.genai import types

from backend.services.catalog import search_products
from backend.services.cart import add_to_cart, view_cart
from backend.services.checkout import create_checkout_summary, confirm_order_and_pay

search_tool_decl = {
    "name": "search_products",
    "description": "Search product catalog.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "category": {"type": "STRING"},
            "color": {"type": "STRING"},
            "brand": {"type": "STRING"},
            "max_price": {"type": "NUMBER"}
        }
    }
}

add_to_cart_decl = {
    "name": "add_to_cart",
    "description": "Add product to cart by ID.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "product_id": {"type": "STRING"},
            "quantity": {"type": "INTEGER"}
        },
        "required": ["product_id"]
    }
}

view_cart_decl = {
    "name": "view_cart",
    "description": "View current cart details.",
    "parameters": {"type": "OBJECT", "properties": {}}
}

create_checkout_decl = {
    "name": "create_checkout_summary",
    "description": "Prepare order summary and request user payment confirmation.",
    "parameters": {"type": "OBJECT", "properties": {}}
}

confirm_order_decl = {
    "name": "confirm_order_and_pay",
    "description": "Process payment after exact confirmation text from user.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "user_confirmation": {"type": "STRING"}
        },
        "required": ["user_confirmation"]
    }
}

def run_agent_loop(user_query: str) -> str:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    available_tools = {
        "search_products": search_products,
        "add_to_cart": add_to_cart,
        "view_cart": view_cart,
        "create_checkout_summary": create_checkout_summary,
        "confirm_order_and_pay": confirm_order_and_pay
    }

    config = types.GenerateContentConfig(
        tools=[{
            "function_declarations": [
                search_tool_decl, 
                add_to_cart_decl, 
                view_cart_decl, 
                create_checkout_decl, 
                confirm_order_decl
            ]
        }],
        system_instruction=(
            "You are an AI Commerce Assistant. "
            "If the user asks to checkout or pay, first run create_checkout_summary. "
            "Only run confirm_order_and_pay if the user explicitly provided text to confirm payment."
        )
    )

    chat = client.chats.create(model="gemini-2.5-flash", config=config)
    response = chat.send_message(user_query)

    if response.function_calls:
        call = response.function_calls[0]
        tool_name = call.name
        tool_args = call.args or {}

        # Safely auto-populate confirmation text if present in user message
        if tool_name == "confirm_order_and_pay" and "user_confirmation" not in tool_args:
            tool_args["user_confirmation"] = user_query

        if tool_name in available_tools:
            try:
                tool_output = available_tools[tool_name](**tool_args)
            except Exception as e:
                tool_output = {"error": str(e)}
        else:
            tool_output = {"error": f"Tool '{tool_name}' not implemented"}

        final_response = chat.send_message(
            types.Part.from_function_response(
                name=tool_name,
                response={"result": tool_output}
            )
        )
        return final_response.text

    return response.text