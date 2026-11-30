from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import current_user
from ...models import User
from ...schemas.payment import CheckoutIn, CheckoutOut
from ...services.checkout import create_pending_order

router = APIRouter(prefix="/checkout", tags=["checkout"])


@router.post("", response_model=CheckoutOut)
def checkout(payload: CheckoutIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    order, payment = create_pending_order(db, user, payload.items)
    return CheckoutOut(
        order=order,
        checkout_url=payment.checkout_url,
        message=(
            "Redirect the customer to Xendit. The order becomes PAID only after a verified webhook."
        ),
    )
