# models/schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ── ENUMS ────────────────────────────────────────────────────────────
class OrderStatus(str, Enum):
    placed = "placed"
    confirmed = "confirmed"
    processing = "processing"
    shipped = "shipped"
    in_transit = "in_transit"
    out_for_delivery = "out_for_delivery"
    delivered = "delivered"
    cancelled = "cancelled"
    returned = "returned"


class ProductCategory(str, Enum):
    strollers = "strollers"
    car_seats = "car_seats"
    feeding = "feeding"
    clothing = "clothing"
    toys = "toys"
    nursery = "nursery"
    health_safety = "health_safety"
    maternity = "maternity"
    diapering = "diapering"
    bath = "bath"


# ── REQUEST / RESPONSE MODELS ─────────────────────────────────────────
class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    customer_id: Optional[str] = None   # Sent from frontend as request field


class ChatResponse(BaseModel):
    reply: str
    model: Optional[str] = None


class IdentifyRequest(BaseModel):
    customer_id: str


class CustomerInfo(BaseModel):
    customer_id: str
    name: str
    name_ar: Optional[str] = None
    email: str
    phone: Optional[str] = None


class IdentifyResponse(BaseModel):
    found: bool
    customer: Optional[CustomerInfo] = None


class CategoryItem(BaseModel):
    id: str
    en: str
    ar: str


class CategoriesResponse(BaseModel):
    categories: List[CategoryItem]


class HealthResponse(BaseModel):
    status: str
    db: str
