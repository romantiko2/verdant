from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import current_user
from ...models import User
from ...repositories.orders import get_order, list_orders
from ...schemas.order import OrderListOut, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=OrderListOut)
def orders(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = list_orders(db, user.id)
    return OrderListOut(items=[OrderOut.model_validate(row) for row in rows], total=len(rows))


@router.get("/{order_id}", response_model=OrderOut)
def order(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = get_order(db, user.id, order_id)
    if not row:
        raise HTTPException(404, "Order not found")
    return OrderOut.model_validate(row)
