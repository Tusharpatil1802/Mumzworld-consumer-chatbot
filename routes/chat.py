# routes/chat.py
from fastapi import APIRouter, HTTPException
from models.schemas import (
    ChatRequest, ChatResponse,
    IdentifyRequest, IdentifyResponse, CustomerInfo,
    CategoriesResponse, CategoryItem
)
from services import data_service, llm_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


# ── POST /api/chat ────────────────────────────────────────────────────
@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    - messages: full conversation history from frontend
    - customer_id: sent as request body field from frontend
      Backend uses it to authenticate and fetch customer-specific data.
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages array is required")

    last_msg = request.messages[-1]
    if last_msg.role != "user":
        raise HTTPException(status_code=400, detail="Last message must be from user")

    try:
        # Convert Pydantic models to dicts for llm_service
        messages = [{"role": m.role, "content": m.content} for m in request.messages]

        result = await llm_service.chat(
            messages=messages,
            session_customer_id=request.customer_id  # ← customer_id from request body
        )

        return ChatResponse(
            reply=result.get("reply", "Sorry, I could not process that."),
            model=result.get("model")
        )

    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Something went wrong. Please try again.")


# ── POST /api/chat/identify ───────────────────────────────────────────
@router.post("/identify", response_model=IdentifyResponse)
async def identify(request: IdentifyRequest):
    """
    Verify a customer ID and return their info.
    Called by frontend when user enters their Customer ID.
    """
    customer = await data_service.get_customer(request.customer_id)

    if not customer:
        return IdentifyResponse(found=False, customer=None)

    return IdentifyResponse(
        found=True,
        customer=CustomerInfo(
            customer_id=customer["customer_id"],
            name=customer["name"],
            name_ar=customer.get("name_ar"),
            email=customer["email"],
            phone=customer.get("phone")
        )
    )


# ── GET /api/chat/categories ──────────────────────────────────────────
@router.get("/categories", response_model=CategoriesResponse)
async def categories():
    """Return all product categories in English and Arabic."""
    cats = await data_service.get_categories()
    return CategoriesResponse(
        categories=[CategoryItem(id=c["id"], en=c["en"], ar=c["ar"]) for c in cats]
    )
