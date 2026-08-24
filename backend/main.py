from fastapi import FastAPI
from dotenv import load_dotenv

from backend.agent.intent import extract_intent
from backend.services.catalog import search_products
from backend.agent.core import run_agent_loop

load_dotenv()

app = FastAPI(title="Agentic Commerce API")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Agentic Commerce Backend Active"}

# Milestone 2: Intent extraction & direct search
@app.post("/api/agent/search")
def process_search_query(user_query: str):
    intent = extract_intent(user_query)
    matching_products = search_products(
        category=intent.category,
        color=intent.color,
        brand=intent.brand,
        max_price=intent.max_price
    )
    return {
        "user_query": user_query,
        "extracted_intent": intent.model_dump(),
        "total_results": len(matching_products),
        "products": matching_products
    }

# Milestone 3 / Phase 4: Full Agent Tool Loop
@app.post("/api/agent/chat")
def chat_with_agent(user_query: str):
    response_text = run_agent_loop(user_query)
    return {
        "user_query": user_query,
        "agent_response": response_text
    }