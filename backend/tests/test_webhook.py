from conftest import client, seed_product

from app.core.database import SessionLocal
from app.models import Order, OrderItem, Payment, Product, User
from app.core.security import hash_password


def _make_order(email: str) -> tuple[str, str]:
    seed_product()
    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(email=email, full_name="Test Buyer", password_hash=hash_password("secret123"))
        db.add(user)
        db.flush()
    product = db.get(Product, "11111111-1111-4111-8111-111111111111")
    order = Order(user_id=user.id, status="PENDING", total_cents=10000)
    order.items.append(
        OrderItem(
            product_id=product.id,
            name_snapshot=product.name,
            unit_price_cents=product.price_cents,
            quantity=1,
        )
    )
    payment = Payment(
        amount_cents=10000,
        status="PENDING",
        xendit_session_id=f"ps-webhook-{email.replace('@', '-')}-{len(email):013d}",
    )
    order.payment = payment
    db.add(order)
    db.commit()
    result = (order.id, payment.xendit_session_id)
    db.close()
    return result


def _webhook(session_id: str):
    return {
        "event": "payment_session.completed",
        "created": "2026-11-30T00:00:00Z",
        "data": {
            "payment_session_id": session_id,
            "status": "COMPLETED",
            "amount": 10000,
            "reference_id": "ignored-in-test",
        },
    }


def test_webhook_verifies_token_and_marks_paid_once(monkeypatch):
    from app.services import payment as payment_service

    order_id, session_id = _make_order("webhook@example.com")

    unauthorized = client.post("/api/webhooks/xendit", json=_webhook(session_id))
    assert unauthorized.status_code == 401

    monkeypatch.setattr(
        payment_service.xendit,
        "get_session",
        lambda sid: {
            "status": "COMPLETED",
            "amount": 10000,
            "reference_id": order_id,
            "payment_id": "py-test-0000000000000000000001",
        },
    )
    headers = {"x-callback-token": "test-callback-token"}
    first = client.post("/api/webhooks/xendit", json=_webhook(session_id), headers=headers)
    assert first.status_code == 200, first.text
    assert first.json()["applied"] is True

    duplicate = client.post("/api/webhooks/xendit", json=_webhook(session_id), headers=headers)
    assert duplicate.status_code == 200
    assert duplicate.json()["applied"] is False

    db = SessionLocal()
    order = db.get(Order, order_id)
    assert order.status == "PAID"
    assert order.payment.status == "COMPLETED"
    assert order.payment.xendit_payment_id.startswith("py-")
    db.close()
