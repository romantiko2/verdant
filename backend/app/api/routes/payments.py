from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import current_user
from ...models import User
from ...repositories.orders import get_order
from ...schemas.order import PaymentOut
from ...services import xendit
from ...services.payment import PaymentMismatch, cancel, sync_from_xendit

router = APIRouter(prefix="/payments", tags=["payments"])


def _owned_payment(db: Session, user: User, order_id: str):
    order = get_order(db, user.id, order_id)
    if not order or not order.payment:
        raise HTTPException(404, "Payment not found")
    return order.payment


@router.get("/{order_id}", response_model=PaymentOut)
def status(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return PaymentOut.model_validate(_owned_payment(db, user, order_id))


@router.post("/{order_id}/sync", response_model=PaymentOut)
def sync(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    payment = _owned_payment(db, user, order_id)
    try:
        sync_from_xendit(db, payment)
    except PaymentMismatch as exc:
        raise HTTPException(400, str(exc)) from exc
    except xendit.XenditError as exc:
        raise HTTPException(502, str(exc)) from exc
    db.refresh(payment)
    return PaymentOut.model_validate(payment)


@router.post("/{order_id}/cancel", response_model=PaymentOut)
def cancel_payment(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    payment = _owned_payment(db, user, order_id)
    try:
        cancel(db, payment)
    except xendit.XenditError as exc:
        raise HTTPException(502, str(exc)) from exc
    db.refresh(payment)
    return PaymentOut.model_validate(payment)
