# services/data_service.py
import re
from datetime import datetime
from typing import Optional
from database import get_db


# ── HELPERS ──────────────────────────────────────────────────────────
def serialize(doc: dict) -> dict:
    """Convert MongoDB document to JSON-serializable dict."""
    if doc is None:
        return None
    doc = dict(doc)
    doc.pop("_id", None)
    for k, v in doc.items():
        if isinstance(v, datetime):
            doc[k] = v.isoformat()
        elif isinstance(v, list):
            doc[k] = [serialize(i) if isinstance(i, dict) else
                      (i.isoformat() if isinstance(i, datetime) else i) for i in v]
        elif isinstance(v, dict):
            doc[k] = serialize(v)
    return doc


# ── CUSTOMER ─────────────────────────────────────────────────────────
async def get_customer(customer_id: str) -> Optional[dict]:
    db = get_db()
    doc = await db.customers.find_one(
        {"customer_id": customer_id.upper()},
        {"_id": 0}
    )
    return serialize(doc) if doc else None


# ── ORDER HISTORY ─────────────────────────────────────────────────────
async def get_order_history(customer_id: str) -> dict:
    db = get_db()
    cursor = db.orders.find(
        {"customer_id": customer_id.upper()},
        {"_id": 0}
    ).sort("placed_at", -1)

    orders = []
    async for doc in cursor:
        orders.append(serialize(doc))

    if not orders:
        return {"total_orders": 0, "orders": []}

    total_spent = sum(o.get("total_amount", 0) for o in orders)

    return {
        "total_orders": len(orders),
        "total_spent": total_spent,
        "currency": "AED",
        "orders": [
            {
                "order_id": o.get("order_id"),
                "placed_at": o.get("placed_at"),
                "status": o.get("status"),
                "status_ar": o.get("status_ar"),
                "total_amount": o.get("total_amount"),
                "currency": o.get("currency", "AED"),
                "item_count": len(o.get("items", [])),
                "items": [
                    {
                        "name": i.get("product_name"),
                        "name_ar": i.get("product_name_ar"),
                        "quantity": i.get("quantity"),
                        "price": i.get("price")
                    }
                    for i in o.get("items", [])
                ],
                "payment_method": o.get("payment_method"),
                "shipping_address": o.get("shipping_address"),
            }
            for o in orders
        ]
    }


# ── DELIVERY STATUS ───────────────────────────────────────────────────
async def get_delivery_status(customer_id: str, order_id: Optional[str] = None) -> Optional[dict]:
    db = get_db()

    if order_id:
        doc = await db.orders.find_one(
            {"customer_id": customer_id.upper(), "order_id": order_id},
            {"_id": 0}
        )
    else:
        # Most recent active order
        doc = await db.orders.find_one(
            {
                "customer_id": customer_id.upper(),
                "status": {"$in": ["placed", "confirmed", "processing", "shipped", "in_transit", "out_for_delivery"]}
            },
            {"_id": 0},
            sort=[("placed_at", -1)]
        )

    if not doc:
        return None

    doc = serialize(doc)

    # Sort tracking history newest first
    tracking = sorted(
        doc.get("tracking_history", []),
        key=lambda x: x.get("timestamp", ""),
        reverse=True
    )

    return {
        "order_id": doc.get("order_id"),
        "status": doc.get("status"),
        "status_ar": doc.get("status_ar"),
        "tracking_number": doc.get("tracking_number") or "Not yet assigned",
        "carrier": doc.get("carrier"),
        "estimated_delivery": doc.get("estimated_delivery"),
        "delivered_at": doc.get("delivered_at"),
        "shipping_address": doc.get("shipping_address"),
        "items": [
            {"name": i.get("product_name"), "name_ar": i.get("product_name_ar"), "quantity": i.get("quantity")}
            for i in doc.get("items", [])
        ],
        "tracking_history": tracking,
        "total_amount": doc.get("total_amount"),
        "currency": doc.get("currency", "AED"),
    }


# ── PRODUCT SEARCH ────────────────────────────────────────────────────
CATEGORY_MAP = {
    "stroller": "strollers", "strollers": "strollers",
    "car seat": "car_seats", "car seats": "car_seats",
    "carseat": "car_seats", "car_seat": "car_seats",
    "feeding": "feeding", "bottle": "feeding", "bottles": "feeding",
    "clothing": "clothing", "clothes": "clothing", "outfit": "clothing",
    "toys": "toys", "toy": "toys", "play": "toys",
    "nursery": "nursery", "crib": "nursery", "bassinet": "nursery",
    "health": "health_safety", "safety": "health_safety", "medical": "health_safety",
    "maternity": "maternity", "pregnancy": "maternity",
    "diaper": "diapering", "diapers": "diapering", "diapering": "diapering",
    "bath": "bath",
}


async def search_products(keyword: Optional[str] = None, category: Optional[str] = None, max_results: int = 6) -> list:
    db = get_db()
    query = {"in_stock": True}

    if category:
        normalized = CATEGORY_MAP.get(category.lower().strip())
        if normalized:
            query["category"] = normalized

    products = []

    if keyword:
        try:
            text_query = {**query, "$text": {"$search": keyword}}
            cursor = db.products.find(
                text_query,
                {"_id": 0, "score": {"$meta": "textScore"}}
            ).sort([("score", {"$meta": "textScore"})]).limit(max_results)
            async for doc in cursor:
                doc.pop("score", None)
                products.append(serialize(doc))
        except Exception:
            pass

        # Fallback to regex if text search returns nothing
        if not products:
            regex = re.compile(keyword, re.IGNORECASE)
            fallback_query = {
                **query,
                "$or": [
                    {"name": regex},
                    {"description": regex},
                    {"tags": regex},
                    {"brand": regex},
                ]
            }
            cursor = db.products.find(fallback_query, {"_id": 0}).limit(max_results)
            async for doc in cursor:
                products.append(serialize(doc))
    else:
        cursor = db.products.find(query, {"_id": 0}).limit(max_results)
        async for doc in cursor:
            products.append(serialize(doc))

    return products


# ── CATEGORIES ────────────────────────────────────────────────────────
CATEGORY_LABELS = {
    "strollers":    {"en": "Strollers",       "ar": "عربات الأطفال"},
    "car_seats":    {"en": "Car Seats",        "ar": "مقاعد السيارة"},
    "feeding":      {"en": "Feeding",          "ar": "التغذية"},
    "clothing":     {"en": "Clothing",         "ar": "ملابس الأطفال"},
    "toys":         {"en": "Toys",             "ar": "الألعاب"},
    "nursery":      {"en": "Nursery",          "ar": "غرفة الطفل"},
    "health_safety":{"en": "Health & Safety",  "ar": "الصحة والسلامة"},
    "maternity":    {"en": "Maternity",        "ar": "ملابس الأمومة"},
    "diapering":    {"en": "Diapering",        "ar": "الحفاضات"},
    "bath":         {"en": "Bath",             "ar": "الاستحمام"},
}


async def get_categories() -> list:
    db = get_db()
    cats = await db.products.distinct("category")
    result = []
    for c in cats:
        if c in CATEGORY_LABELS:
            result.append({"id": c, **CATEGORY_LABELS[c]})
    return result
