from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    amount_cents: int
    xendit_session_id: str | None = None
    xendit_payment_id: str | None = None
    checkout_url: str | None = None
    expires_at: datetime | None = None
    paid_at: datetime | None = None


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    product_id: str | None = None
    name_snapshot: str
    unit_price_cents: int
    quantity: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    total_cents: int
    created_at: datetime
    paid_at: datetime | None = None
    items: list[OrderItemOut] = []
    payment: PaymentOut | None = None


class OrderListOut(BaseModel):
    items: list[OrderOut]
    total: int
