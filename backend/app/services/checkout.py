from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models import Order, OrderItem, Payment, Product
from ..schemas.cart import CartItemIn
from . import xendit


def _load_products(db: Session, items: list[CartItemIn]) -> tuple[list[Product], dict]:
    ids = [item.product_id for item in items]
    if not ids or len(set(ids)) != len(ids):
        raise HTTPException(400, "Cart contains duplicate or missing products")

    found = {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()}
    if len(found) != len(ids):
        raise HTTPException(404, "One or more products no longer exist")

    for item in items:
        product = found[item.product_id]
        if not product.active or product.stock < item.quantity:
            raise HTTPException(400, f"{product.name} is unavailable")
    return [found[i] for i in ids], {i: next(x.quantity for x in items if x.product_id == i) for i in ids}


def create_pending_order(db: Session, user, items: list[CartItemIn]) -> tuple[Order, Payment]:
    products, quantities = _load_products(db, items)
    total = sum(product.price_cents * quantities[product.id] for product in products)

    order = Order(user_id=user.id, status="PENDING", total_cents=total)
    for product in products:
        order.items.append(
            OrderItem(
                product_id=product.id,
                name_snapshot=product.name,
                unit_price_cents=product.price_cents,
                quantity=quantities[product.id],
            )
        )
    payment = Payment(amount_cents=total, status="PENDING")
    order.payment = payment
    db.add(order)
    db.flush()

    item_views = [
        {
            "product_id": product.id,
            "name": product.name,
            "unit_price_cents": product.price_cents,
            "quantity": quantities[product.id],
        }
        for product in products
    ]

    try:
        session = xendit.create_session(order, user, item_views)
    except xendit.XenditError as exc:
        db.rollback()
        raise HTTPException(502, str(exc)) from exc

    payment.xendit_session_id = session.get("payment_session_id")
    payment.checkout_url = session.get("payment_link_url")
    if session.get("expires_at"):
        payment.expires_at = datetime.fromisoformat(session["expires_at"].replace("Z", "+00:00"))
    db.commit()
    db.refresh(order)
    return order, payment
