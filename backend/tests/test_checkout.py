from conftest import PRODUCT_ID, client, seed_product


def test_checkout_creates_pending_order(monkeypatch):
    from app.services import checkout as checkout_service

    monkeypatch.setattr(
        checkout_service.xendit,
        "create_session",
        lambda order, user, items: {
            "payment_session_id": "ps-test-checkout-000000000000001",
            "payment_link_url": "https://dev.xen.to/test",
            "expires_at": "2030-01-01T00:00:00Z",
        },
    )
    seed_product()
    token = client.post(
        "/api/auth/register",
        json={"email": "buyer@example.com", "password": "secret123", "full_name": "Ana Reyes"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    added = client.post(
        "/api/cart/items",
        json={"product_id": PRODUCT_ID, "quantity": 2},
        headers=headers,
    )
    assert added.status_code == 200, added.text
    assert added.json()["total_cents"] == 20000

    checkout = client.post(
        "/api/checkout",
        json={"items": [{"product_id": PRODUCT_ID, "quantity": 2}]},
        headers=headers,
    )
    assert checkout.status_code == 200, checkout.text
    order = checkout.json()["order"]
    assert order["status"] == "PENDING"
    assert order["total_cents"] == 20000
    assert checkout.json()["checkout_url"] == "https://dev.xen.to/test"
