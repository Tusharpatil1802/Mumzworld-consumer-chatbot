# services/llm_service.py
import json
import asyncio
from typing import Optional
import httpx
from config import get_settings
from services import data_service

settings = get_settings()

# ── TOOL DEFINITIONS (OpenAI-compatible JSON Schema) ─────────────────
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_customer_info",
            "description": "Look up a customer by their unique customer ID (e.g. MZ-1001). Use to verify the customer exists and get their name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string", "description": "The customer unique ID, e.g. MZ-1001"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_history",
            "description": "Get the complete order history for a customer. Returns all past and current orders with status, items, amounts, and dates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string", "description": "The customer unique ID"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_delivery_status",
            "description": "Get delivery and tracking status for a customer order. Use when customer asks about delivery, tracking, shipping, or where is my order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string", "description": "The customer unique ID"},
                    "order_id": {"type": "string", "description": "Optional specific order ID. If not provided, returns most recent active order."}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Search for products by keyword and/or category. Use when customer asks about products, wants to browse a category, or searches for something specific.",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "Search keyword e.g. breast pump, organic, newborn"},
                    "category": {"type": "string", "description": "Category: strollers, car_seats, feeding, clothing, toys, nursery, health_safety, maternity, diapering, bath"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_categories",
            "description": "Get all available product categories on Mumzworld.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

SYSTEM_PROMPT = """You are Mumz, a friendly and knowledgeable AI shopping assistant for Mumzworld — the largest e-commerce platform for mothers and babies in the Middle East.

The customer is already authenticated. Their customer ID is available to all tools automatically — you NEVER need to ask the customer for their ID. Just call the appropriate tool directly.

Your capabilities:
- Check a customer's order history and order count
- Track delivery status and show tracking history
- Search products by keyword or category
- Help customers find what they need

Tone & style:
- Warm, caring, and supportive — you are talking to mothers and families
- Clear and concise — do not overwhelm with too much text
- Always use the customer's name when you know it
- Present product prices in AED
- For Arabic-speaking customers or when they write in Arabic, respond fully in Arabic
- For English-speaking customers, respond in English

Important rules:
- NEVER make up order numbers, products, prices, or delivery dates — only use data returned by tools
- If no data is found, say clearly that you cannot find that information
- Express uncertainty clearly — do not guess
- Keep product suggestions concise: show name, price, rating, and one key feature

Critical tool-calling rules:
- When calling a tool, use ONLY the tool name and parameters — never include URLs, markdown links, or any extra text in function arguments
- Function arguments must be plain JSON only: {"customer_id": "MZ-1001"}
- Never embed hyperlinks inside tool call arguments"""

# ── TOOL EXECUTOR ─────────────────────────────────────────────────────
async def execute_tool(tool_name: str, args: dict, session_customer_id: Optional[str]) -> dict:
    """
    Execute a tool call. Always uses session_customer_id for security —
    prevents the model from accessing another customer's data.
    """
    cust_id = session_customer_id or args.get("customer_id", "")

    if tool_name == "get_customer_info":
        result = await data_service.get_customer(cust_id)
        return result if result else {"error": "Customer not found"}

    elif tool_name == "get_order_history":
        return await data_service.get_order_history(cust_id)

    elif tool_name == "get_delivery_status":
        result = await data_service.get_delivery_status(cust_id, args.get("order_id"))
        return result if result else {"error": "No active order found"}

    elif tool_name == "search_products":
        results = await data_service.search_products(
            keyword=args.get("keyword"),
            category=args.get("category")
        )
        return {"products": results, "count": len(results)}

    elif tool_name == "get_categories":
        cats = await data_service.get_categories()
        return {"categories": cats}

    else:
        return {"error": f"Unknown tool: {tool_name}"}


# ── MAIN CHAT FUNCTION (Agentic Loop) ─────────────────────────────────
async def chat(messages: list, session_customer_id: Optional[str] = None) -> dict:
    """
    Agentic loop:
    1. Send messages + tools to Groq
    2. If model wants to call a tool → execute it → append result → loop
    3. If model is done → return final text
    Max 5 iterations to prevent runaway costs.
    """
    current_messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *[{"role": m["role"], "content": m["content"]} for m in messages]
    ]

    iterations = 0
    MAX_ITERATIONS = 5

    async with httpx.AsyncClient(timeout=30.0) as client:
        while iterations < MAX_ITERATIONS:
            iterations += 1

            payload = {
                "model": settings.llm_model,
                "max_tokens": 1500,
                "messages": current_messages,
                "tools": TOOLS,
                "tool_choice": "auto"
            }

            try:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {settings.groq_api_key}"
                    },
                    json=payload
                )
            except httpx.TimeoutException:
                return {"reply": "Request timed out. Please try again.", "model": None}

            if response.status_code == 429:
                # Rate limited — wait and return friendly message
                await asyncio.sleep(2)
                return {
                    "reply": "I'm receiving too many requests right now. Please wait a few seconds and try again.",
                    "model": None
                }

            if response.status_code != 200:
                error_text = response.text
                raise Exception(f"Groq API error {response.status_code}: {error_text}")

            data = response.json()
            choice = data["choices"][0]
            message = choice["message"]
            finish_reason = choice.get("finish_reason")

            # Model wants to call tools
            if finish_reason == "tool_calls" and message.get("tool_calls"):
                # Add assistant message with tool calls to history
                current_messages.append({
                    "role": "assistant",
                    "content": message.get("content"),
                    "tool_calls": message["tool_calls"]
                })

                # Execute each tool call
                for tool_call in message["tool_calls"]:
                    try:
                        args = json.loads(tool_call["function"]["arguments"])
                        tool_result = await execute_tool(
                            tool_call["function"]["name"],
                            args,
                            session_customer_id
                        )
                    except Exception as e:
                        tool_result = {"error": str(e)}

                    current_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": json.dumps(tool_result)
                    })

                # Continue loop — let model process tool results
                continue

            # Model is done — return final response
            return {
                "reply": message.get("content", "I could not generate a response."),
                "model": data.get("model"),
                "usage": data.get("usage")
            }

    return {"reply": "I could not complete your request. Please try again.", "model": None}
