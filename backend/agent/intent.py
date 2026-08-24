import os
from typing import Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

class ShoppingIntent(BaseModel):
    category: Optional[str] = Field(default=None, description="Product category like running shoes, headphones")
    color: Optional[str] = Field(default=None, description="Color requested by user")
    brand: Optional[str] = Field(default=None, description="Brand name if specified")
    max_price: Optional[float] = Field(default=None, description="Maximum budget limit in INR")

def extract_intent(user_query: str) -> ShoppingIntent:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_query,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ShoppingIntent,
            system_instruction="Extract shopping intent criteria accurately from customer messages."
        ),
    )
    
    return ShoppingIntent.model_validate_json(response.text)