from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from ..core.database import Base


def new_id() -> str:
    return str(uuid4())


def now() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Category(Base, TimestampMixin):
    __tablename__ = "categories"
    id = Column(String(36), primary_key=True, default=new_id)
    name = Column(String(120), unique=True, nullable=False)
    slug = Column(String(120), unique=True, nullable=False)
    products = relationship("Product", back_populates="category")


class Product(Base, TimestampMixin):
    __tablename__ = "products"
    id = Column(String(36), primary_key=True, default=new_id)
    category_id = Column(String(36), ForeignKey("categories.id", ondelete="SET NULL"))
    name = Column(String(160), nullable=False)
    description = Column(String(600), default="")
    price_cents = Column(Integer, nullable=False)
    image_url = Column(String(500), default="")
    stock = Column(Integer, default=0, nullable=False)
    is_active = Column(String(1), default="1", nullable=False)  # kept as text for SQLite/Postgres parity
    category = relationship("Category", back_populates="products")

    @property
    def active(self) -> bool:
        return self.is_active is True or str(self.is_active).lower() in ("1", "t", "true")


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=new_id)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(160), nullable=False)
    password_hash = Column(String(255), nullable=False)
    orders = relationship("Order", back_populates="user")
    cart_items = relationship("CartItem", back_populates="user")


class CartItem(Base, TimestampMixin):
    __tablename__ = "cart_items"
    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    user = relationship("User", back_populates="cart_items")
    product = relationship("Product")


class Order(Base, TimestampMixin):
    __tablename__ = "orders"
    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    status = Column(String(20), default="PENDING", nullable=False)
    total_cents = Column(Integer, nullable=False)
    paid_at = Column(DateTime(timezone=True))
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")


class OrderItem(Base, TimestampMixin):
    __tablename__ = "order_items"
    id = Column(String(36), primary_key=True, default=new_id)
    order_id = Column(String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id", ondelete="SET NULL"))
    name_snapshot = Column(String(160), nullable=False)
    unit_price_cents = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)
    order = relationship("Order", back_populates="items")


class Payment(Base, TimestampMixin):
    __tablename__ = "payments"
    id = Column(String(36), primary_key=True, default=new_id)
    order_id = Column(String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, unique=True)
    xendit_session_id = Column(String(80), unique=True)
    xendit_payment_id = Column(String(80))
    status = Column(String(20), default="PENDING", nullable=False)
    amount_cents = Column(Integer, nullable=False)
    checkout_url = Column(String(500))
    expires_at = Column(DateTime(timezone=True))
    paid_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    order = relationship("Order", back_populates="payment")
    transactions = relationship("PaymentTransaction", back_populates="payment", cascade="all, delete-orphan")


class PaymentTransaction(Base, TimestampMixin):
    __tablename__ = "payment_transactions"
    id = Column(String(36), primary_key=True, default=new_id)
    payment_id = Column(String(36), ForeignKey("payments.id", ondelete="CASCADE"), nullable=False)
    event_key = Column(String(255), unique=True, nullable=False)
    event_type = Column(String(80), nullable=False)
    payload = Column(JSON, default=dict, nullable=False)
    payment = relationship("Payment", back_populates="transactions")
