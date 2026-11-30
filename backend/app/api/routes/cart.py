from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import current_user
from ...models import User
from ...repositories import cart as repo
from ...schemas.cart import CartItemIn, CartOut

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartOut)
def get_cart(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return repo.build_cart(db, user)


@router.post("/items", response_model=CartOut)
def add(payload: CartItemIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return repo.add_item(db, user, payload.product_id, payload.quantity)


@router.patch("/items/{product_id}", response_model=CartOut)
def update(product_id: str, payload: CartItemIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return repo.set_quantity(db, user, product_id, payload.quantity)


@router.delete("/items/{product_id}", response_model=CartOut)
def remove(product_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return repo.remove_item(db, user, product_id)


@router.delete("", response_model=CartOut)
def clear(db: Session = Depends(get_db), user: User = Depends(current_user)):
    repo.clear(db, user)
    return repo.build_cart(db, user)
