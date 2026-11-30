from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models import CartItem, Product
from ..schemas.cart import CartLineOut, CartOut

from .catalog import get_product


def build_cart(db: Session, user) -> CartOut:
    rows = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    lines = []
    for row in rows:
        product = db.get(Product, row.product_id)
        if not product:
            continue
        lines.append(
            CartLineOut(
                product_id=product.id,
                name=product.name,
                image_url=product.image_url,
                unit_price_cents=product.price_cents,
                quantity=row.quantity,
                line_total_cents=product.price_cents * row.quantity,
                stock=product.stock,
            )
        )
    return CartOut(
        items=lines,
        total_cents=sum(line.line_total_cents for line in lines),
        count=sum(line.quantity for line in lines),
    )


def add_item(db: Session, user, product_id: str, quantity: int) -> CartOut:
    product = get_product(db, product_id)
    if not product or not product.active:
        raise HTTPException(404, "Product not found")
    if quantity > product.stock:
        raise HTTPException(400, "Not enough stock")

    row = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.product_id == product_id)
        .first()
    )
    if row:
        if row.quantity + quantity > product.stock:
            raise HTTPException(400, "Not enough stock")
        row.quantity += quantity
    else:
        db.add(CartItem(user_id=user.id, product_id=product_id, quantity=quantity))
    db.commit()
    return build_cart(db, user)


def set_quantity(db: Session, user, product_id: str, quantity: int) -> CartOut:
    row = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.product_id == product_id)
        .first()
    )
    if not row:
        raise HTTPException(404, "Cart item not found")
    product = get_product(db, product_id)
    if quantity > product.stock:
        raise HTTPException(400, "Not enough stock")
    row.quantity = quantity
    db.commit()
    return build_cart(db, user)


def remove_item(db: Session, user, product_id: str) -> CartOut:
    row = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.product_id == product_id)
        .first()
    )
    if row:
        db.delete(row)
        db.commit()
    return build_cart(db, user)


def clear(db: Session, user) -> None:
    db.query(CartItem).filter(CartItem.user_id == user.id).delete()
    db.commit()
