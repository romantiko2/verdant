from datetime import datetime, timezone

from sqlalchemy.orm import Session

from ..models import CartItem, Order, Payment, PaymentTransaction
from . import xendit

EXPECTED_STATUS = {
    "payment_session.completed": "COMPLETED",
    "payment_session.expired": "EXPIRED",
}


class PaymentMismatch(Exception):
    pass


def _settle(db: Session, payment: Payment, status: str, remote: dict | None = None) -> bool:
    if payment.status == status:
        return False

    payment.status = status
    payment.updated_at = datetime.now(timezone.utc)
    order = db.get(Order, payment.order_id)
    if status == "COMPLETED":
        payment.paid_at = datetime.now(timezone.utc)
        payment.xendit_payment_id = (remote or {}).get("payment_id")
        order.status = "PAID"
        order.paid_at = payment.paid_at
        product_ids = [item.product_id for item in order.items]
        if product_ids:
            db.query(CartItem).filter(
                CartItem.user_id == order.user_id,
                CartItem.product_id.in_(product_ids),
            ).delete(synchronize_session=False)
    elif status == "EXPIRED":
        order.status = "EXPIRED"
    elif status == "CANCELED":
        order.status = "CANCELED"
    db.add(payment)
    db.add(order)
    return True


def apply_webhook(db: Session, payload: dict) -> bool:
    event = payload.get("event")
    if event not in EXPECTED_STATUS:
        return False

    data = payload.get("data") or {}
    session_id = data.get("payment_session_id")
    payment = db.query(Payment).filter(Payment.xendit_session_id == session_id).first()
    if not payment:
        raise PaymentMismatch("Unknown payment session")

    event_key = f"{event}:{session_id}"
    if db.query(PaymentTransaction).filter(PaymentTransaction.event_key == event_key).first():
        return False

    remote = xendit.get_session(session_id)
    expected = EXPECTED_STATUS[event]
    if (
        remote.get("status") != expected
        or int(remote.get("amount", -1)) != payment.amount_cents
        or remote.get("reference_id") != payment.order_id
    ):
        raise PaymentMismatch("Webhook does not match the stored payment")

    db.add(
        PaymentTransaction(
            payment_id=payment.id,
            event_key=event_key,
            event_type=event,
            payload=payload,
        )
    )
    applied = _settle(db, payment, expected, remote)
    db.commit()
    return applied


def sync_from_xendit(db: Session, payment: Payment) -> bool:
    if not payment.xendit_session_id:
        return False
    remote = xendit.get_session(payment.xendit_session_id)
    if int(remote.get("amount", -1)) != payment.amount_cents:
        raise PaymentMismatch("Xendit amount mismatch")
    status = remote.get("status")
    if status not in ("COMPLETED", "EXPIRED", "CANCELED"):
        return False
    applied = _settle(db, payment, status, remote)
    db.commit()
    return applied


def cancel(db: Session, payment: Payment) -> bool:
    if payment.status not in ("PENDING",):
        return False
    xendit.cancel_session(payment.xendit_session_id)
    applied = _settle(db, payment, "CANCELED")
    db.commit()
    return applied
