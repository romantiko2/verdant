from pydantic import BaseModel, ConfigDict, field_validator

from .auth import UserOut


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    slug: str


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str
    price_cents: int
    image_url: str
    stock: int
    is_active: bool
    category: CategoryOut | None = None

    @field_validator("is_active", mode="before")
    @classmethod
    def normalize_active(cls, value):
        if isinstance(value, str):
            return value.lower() in ("1", "t", "true")
        return bool(value)


class ProductListOut(BaseModel):
    items: list[ProductOut]
    total: int


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user: UserOut
    total_orders: int = 0
