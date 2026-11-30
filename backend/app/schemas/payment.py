from pydantic import BaseModel

from .cart import CartItemIn
from .order import OrderOut


class CheckoutIn(BaseModel):
    items: list[CartItemIn]


class CheckoutOut(BaseModel):
    order: OrderOut
    checkout_url: str | None = None
    message: str | None = None
