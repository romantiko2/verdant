from pydantic import BaseModel, Field


class CartItemIn(BaseModel):
    product_id: str
    quantity: int = Field(ge=1, le=99)


class CartLineOut(BaseModel):
    product_id: str
    name: str
    image_url: str
    unit_price_cents: int
    quantity: int
    line_total_cents: int
    stock: int


class CartOut(BaseModel):
    items: list[CartLineOut]
    total_cents: int
    count: int
