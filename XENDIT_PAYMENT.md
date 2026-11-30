# Xendit Payment Gateway Implementation Guide — Verdant Shop

## Dependencies to install first

### Backend — required

When using Docker, these are installed automatically from `backend/requirements.txt` during:

```powershell
docker compose up -d --build backend frontend
```

When running the backend outside Docker:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

Xendit/payment-relevant packages already in `backend/requirements.txt`:

```txt
fastapi==0.115.6
httpx==0.28.1
SQLAlchemy==2.0.36
psycopg[binary]==3.2.3
pydantic==2.10.4
pydantic-settings==2.7.0
PyJWT==2.10.1
```

Why:

- `httpx` makes server-side calls to `https://api.xendit.co/sessions`.
- SQLAlchemy creates and updates `orders`, `payments`, and `payment_transactions`.
- FastAPI exposes `/api/checkout`, `/api/payments/*`, and `/api/webhooks/xendit`.
- `PyJWT` protects checkout and payment endpoints with the Verdant JWT.
- No official Xendit SDK is used; the integration calls Xendit's REST API directly.

### Frontend — no extra Xendit package needed

No Xendit JavaScript SDK is required. The backend returns a hosted `payment_link_url`, and the browser redirects to that URL.

If running the frontend outside Docker, install the existing project dependencies:

```powershell
cd frontend
npm install
```

---

This document is a class-friendly roadmap for how the Xendit sandbox payment gateway was applied to the project. It explains the complete flow, the files that were changed, the code that performs each step, and every endpoint used by the frontend, backend, and Xendit.

The app uses **Xendit Payment Sessions** in `PAYMENT_LINK` mode. The backend creates a hosted Xendit checkout session, redirects the customer to Xendit, and marks the order as paid only after a verified webhook plus a server-side status check.

> Important: the Xendit secret key and webhook verification token must stay in `.env` and on the backend. They must never be sent to the browser or committed to a repository.

---

## 0. One-slide summary

| Item | Value |
| --- | --- |
| Payment provider | Xendit sandbox |
| Integration type | Payment Session / hosted payment link |
| Provider base URL | `https://api.xendit.co` |
| Create session | `POST https://api.xendit.co/sessions` |
| Get session | `GET https://api.xendit.co/sessions/{session_id}` |
| Cancel session | `POST https://api.xendit.co/sessions/{session_id}/cancel` |
| App create-checkout endpoint | `POST /api/checkout` |
| App payment status endpoint | `GET /api/payments/{order_id}` |
| App manual sync endpoint | `POST /api/payments/{order_id}/sync` |
| App cancel endpoint | `POST /api/payments/{order_id}/cancel` |
| Webhook receiver | `POST /api/webhooks/xendit` |
| Webhook header | `x-callback-token` |
| Supported events | `payment_session.completed`, `payment_session.expired` |
| Currency | PHP |
| Amount storage | Integer centavos, e.g. `10000 = ₱100.00` |
| Secret key location | Backend only, from `XENDIT_SECRET_KEY` |
| Webhook token location | Backend only, from `XENDIT_CALLBACK_TOKEN` |

Main idea:

> The frontend starts checkout, but the backend owns the truth. Xendit confirms payment through a signed webhook, the backend re-checks the session with Xendit, and only then does the order become `PAID`.

---

## 1. Architecture roadmap

### 1.1 End-to-end flow diagram

```mermaid
sequenceDiagram
    participant U as User / Browser
    participant F as Nuxt Frontend
    participant B as FastAPI Backend
    participant DB as Postgres Database
    participant X as Xendit Sandbox

    U->>F: Click "Pay" on /checkout
    F->>B: POST /api/checkout with cart items
    B->>DB: Load products and compute total from DB prices
    B->>DB: Create PENDING Order, OrderItems, and Payment
    B->>X: POST /sessions with amount and customer details
    X-->>B: payment_session_id + payment_link_url
    B->>DB: Save session ID and checkout URL
    B-->>F: checkout_url + order
    F->>X: Redirect browser to hosted Xendit checkout
    U->>X: Pay using sandbox payment method
    X->>B: POST /api/webhooks/xendit with x-callback-token
    B->>B: Verify callback token
    B->>X: GET /sessions/{session_id} to re-check truth
    X-->>B: status, amount, reference_id
    B->>DB: Mark Payment COMPLETED and Order PAID
    F->>B: Poll GET /api/payments/{order_id}
    B-->>F: PAID / COMPLETED
    F->>U: Show success page
```

### 1.2 Why this design is used

1. The frontend never decides that payment succeeded.
2. The order total is recomputed on the backend from database prices.
3. The secret key is only used by the backend when calling Xendit.
4. The webhook is protected by a shared verification token.
5. A duplicate webhook cannot apply the payment twice because each event is recorded in `payment_transactions`.
6. Even if Xendit sends a completed webhook, the backend still calls Xendit to confirm status, amount, and reference.

### 1.3 File map

| Layer | File | Purpose |
| --- | --- | --- |
| Config | `.env` | Stores `XENDIT_SECRET_KEY`, `XENDIT_CALLBACK_TOKEN`, `XENDIT_API_URL`, `FRONTEND_URL` |
| Backend settings | `backend/app/core/config.py` | Loads Xendit env values |
| Backend Xendit client | `backend/app/services/xendit.py` | Calls Xendit Sessions API and verifies callback token |
| Backend checkout service | `backend/app/services/checkout.py` | Creates pending order and Xendit session |
| Backend payment service | `backend/app/services/payment.py` | Applies webhook, syncs, cancels, prevents duplicates |
| Backend checkout route | `backend/app/api/routes/checkout.py` | `POST /api/checkout` |
| Backend payment routes | `backend/app/api/routes/payments.py` | Status, sync, cancel endpoints |
| Backend webhook route | `backend/app/api/routes/webhooks.py` | `POST /api/webhooks/xendit` |
| Backend schemas | `backend/app/schemas/payment.py`, `order.py` | Request/response shapes |
| Backend models | `backend/app/models/__init__.py` | `Order`, `OrderItem`, `Payment`, `PaymentTransaction` |
| Backend router | `backend/app/main.py` | Mounts routes under `/api` |
| Frontend checkout page | `frontend/pages/checkout.vue` | Auth-protected checkout page |
| Frontend checkout form | `frontend/components/checkout/CheckoutForm.vue` | Calls checkout endpoint and redirects |
| Frontend payment service | `frontend/services/payments.ts` | Wrapper for checkout/status/sync/cancel |
| Frontend processing page | `frontend/pages/payment/processing.vue` | Redirects to Xendit and polls payment status |
| Frontend success page | `frontend/pages/payment/success.vue` | Shows confirmed payment |
| Frontend failed page | `frontend/pages/payment/failed.vue` | Shows failed/cancelled payment |
| Frontend order detail | `frontend/pages/orders/[id].vue` | Manual sync/cancel buttons |
| Tests | `backend/tests/test_checkout.py`, `backend/tests/test_webhook.py` | Tests checkout and webhook behavior |
| Documentation | `README.md`, `XENDIT_PAYMENT.md` | Setup and class explanation |

---

## 2. Phase 1 — Xendit dashboard setup

1. Open the Xendit dashboard.
2. Switch to **Sandbox / Test mode**.
3. Copy the **secret key** that starts with `xnd_development_`.
   - This is the backend key.
   - The public/publishable key is not used by this integration.
4. Create or copy a **webhook verification token**.
   - Xendit does not require this to be a key issued by Xendit; it is a shared secret you choose.
   - Generate one locally with:
     ```powershell
     python -c "import secrets; print('whsec_local_verdant_' + secrets.token_hex(16))"
     ```
   - Paste the generated value into `.env` as `XENDIT_CALLBACK_TOKEN`.
   - Paste the same value into the Xendit dashboard webhook verification token field.
   - Never commit the actual token; `.env` is gitignored and `.env.example` contains only a placeholder.
5. Register the webhook URL.

For production/public hosting:

```text
https://your-public-host/api/webhooks/xendit
```

For local development, Xendit cannot reach `localhost`. Use a tunnel such as ngrok or Cloudflared:

```text
https://your-tunnel-domain/api/webhooks/xendit
```

The tunnel must forward to:

```text
http://localhost:8000/api/webhooks/xendit
```

### Events used

Enable or expect these events:

```text
payment_session.completed
payment_session.expired
```

The app also accepts a `ping` event for webhook testing.

### Keys and tokens

| Value | Used? | Where it goes |
| --- | --- | --- |
| `xnd_public_development_...` | No | Not used; this app has no browser-side Xendit SDK |
| `xnd_development_...` | Yes | `XENDIT_SECRET_KEY` in backend `.env` |
| Webhook verification token | Yes | `XENDIT_CALLBACK_TOKEN` in backend `.env` |
| Backup / 2FA recovery code | No | Never used as an API credential |

---

## 3. Phase 2 — Environment configuration

File: `.env`

```dotenv
# Xendit sandbox secret key. Backend only.
XENDIT_SECRET_KEY=replace-with-xnd-development-secret-key

# Webhook verification token. Must match the token in Xendit dashboard.
XENDIT_CALLBACK_TOKEN=replace-with-webhook-verification-token

# Xendit API base URL.
XENDIT_API_URL=https://api.xendit.co

# Used when deciding whether to send return URLs to Xendit.
FRONTEND_URL=http://localhost:3000
```

Important detail:

```python
site = settings.frontend_url.rstrip("/")
if site.startswith("https://"):
    payload["success_return_url"] = f"{site}/payment/success?order_id={order.id}"
    payload["cancel_return_url"] = f"{site}/payment/failed?order_id={order.id}"
```

Because local `FRONTEND_URL` is HTTP, return URLs are **not** sent to Xendit. Instead, the browser polls payment status while the processing page stays open.

After changing `.env`:

```powershell
docker compose up -d --build backend frontend
```

---

## 4. Phase 3 — Backend implementation

### 4.1 Settings

File: `backend/app/core/config.py`

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Backend URL and frontend URL are used when building checkout payloads.
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"

    # Xendit secret key and webhook token are loaded from .env.
    xendit_secret_key: str = ""
    xendit_callback_token: str = ""
    xendit_api_url: str = "https://api.xendit.co"
```

### 4.2 Xendit HTTP client

File: `backend/app/services/xendit.py`

```python
import hmac
import re

import httpx

from ..core.config import settings


class XenditError(Exception):
    pass


def _headers() -> dict:
    # All requests in this integration use JSON bodies.
    return {"Content-Type": "application/json"}


def _auth() -> tuple[str, str]:
    # Xendit uses HTTP Basic Auth:
    # username = secret key, password = empty string.
    return settings.xendit_secret_key, ""


def _request(method: str, path: str, payload: dict | None = None) -> dict:
    # Fail early if the secret key was never configured.
    if not settings.xendit_secret_key:
        raise XenditError("XENDIT_SECRET_KEY is not configured")

    try:
        response = httpx.request(
            method,
            f"{settings.xendit_api_url}{path}",
            auth=_auth(),
            headers=_headers(),
            json=payload,
            timeout=25,
        )
    except httpx.HTTPError as exc:
        raise XenditError(f"Xendit request failed: {exc}") from exc

    # Convert any Xendit error into an application-level error.
    if response.status_code >= 400:
        message = response.json().get("message", response.text[:200])
        raise XenditError(f"Xendit {response.status_code}: {message}")
    return response.json()


def verify_callback_token(header_value: str | None) -> bool:
    # Missing header or missing config means reject the webhook.
    if not header_value or not settings.xendit_callback_token:
        return False

    # compare_digest avoids timing attacks on the shared token.
    return hmac.compare_digest(header_value, settings.xendit_callback_token)
```

### 4.3 Create a payment session

File: `backend/app/services/xendit.py`

```python
def create_session(order, user, items: list[dict]) -> dict:
    # Xendit requires alphanumeric customer names in this payload.
    names = _alnum(user.full_name).split()

    payload = {
        # Our local order ID is sent as Xendit's reference_id.
        # We check this again in the webhook.
        "reference_id": order.id,

        "session_type": "PAY",
        "mode": "PAYMENT_LINK",

        # Amount is an integer in centavos, not float pesos.
        "amount": order.total_cents,
        "currency": "PHP",
        "country": "PH",
        "locale": "en",
        "description": f"Order {order.id}",

        "customer": {
            # Must be unique per checkout session.
            # Using only user.id causes 409 on the second checkout by the same user.
            "reference_id": f"cust{_alnum(order.id)}",
            "type": "INDIVIDUAL",
            "email": user.email,
            "individual_detail": {
                "given_names": names[0] if names else "Shopper",
                "surname": " ".join(names[1:]) or "Shopper",
            },
        },

        # Send snapshot data from our local order, not live product data.
        "items": [
            {
                "reference_id": item["product_id"],
                "name": item["name"],
                "type": "PHYSICAL_PRODUCT",
                "category": "GENERAL",
                "net_unit_amount": item["unit_price_cents"],
                "quantity": item["quantity"],
            }
            for item in items
        ],
    }

    site = settings.frontend_url.rstrip("/")
    if site.startswith("https://"):
        # Return URLs are only useful over HTTPS.
        # Locally we rely on polling instead of redirects from Xendit.
        payload["success_return_url"] = f"{site}/payment/success?order_id={order.id}"
        payload["cancel_return_url"] = f"{site}/payment/failed?order_id={order.id}"

    return _request("POST", "/sessions", payload)


def get_session(session_id: str) -> dict:
    # Used by webhook verification, manual sync, and frontend status refresh.
    return _request("GET", f"/sessions/{session_id}")


def cancel_session(session_id: str) -> dict:
    # Used by the order detail page's Cancel payment button.
    return _request("POST", f"/sessions/{session_id}/cancel")
```

### 4.4 Create pending order before calling Xendit

File: `backend/app/services/checkout.py`

```python
def create_pending_order(db: Session, user, items: list[CartItemIn]) -> tuple[Order, Payment]:
    products, quantities = _load_products(db, items)

    # Never trust frontend total. Recompute from database prices.
    total = sum(product.price_cents * quantities[product.id] for product in products)

    # Create local order first.
    order = Order(user_id=user.id, status="PENDING", total_cents=total)

    # Snapshot product name and price, so later product edits do not change history.
    for product in products:
        order.items.append(
            OrderItem(
                product_id=product.id,
                name_snapshot=product.name,
                unit_price_cents=product.price_cents,
                quantity=quantities[product.id],
            )
        )

    # One local payment row belongs to one order.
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
        # Ask Xendit for a hosted checkout session.
        session = xendit.create_session(order, user, item_views)
    except xendit.XenditError as exc:
        # Do not leave a half-created order if Xendit rejects the request.
        db.rollback()
        raise HTTPException(502, str(exc)) from exc

    # Save Xendit identifiers for later verification.
    payment.xendit_session_id = session.get("payment_session_id")
    payment.checkout_url = session.get("payment_link_url")
    if session.get("expires_at"):
        payment.expires_at = datetime.fromisoformat(
            session["expires_at"].replace("Z", "+00:00")
        )

    db.commit()
    db.refresh(order)
    return order, payment
```

### 4.5 Checkout endpoint

File: `backend/app/api/routes/checkout.py`

```python
@router.post("", response_model=CheckoutOut)
def checkout(payload: CheckoutIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    # Requires Bearer JWT because current_user is a dependency.
    order, payment = create_pending_order(db, user, payload.items)

    return CheckoutOut(
        order=order,
        checkout_url=payment.checkout_url,
        message=(
            "Redirect the customer to Xendit. "
            "The order becomes PAID only after a verified webhook."
        ),
    )
```

File: `backend/app/main.py`

```python
# Routes with prefix="/checkout" become /api/checkout.
# Routes with prefix="/payments" become /api/payments.
# Routes with prefix="/webhooks" become /api/webhooks.
for router in (auth, products, cart, checkout, orders, payments, users, webhooks):
    app.include_router(router.router, prefix="/api")
```

### 4.6 Webhook receiver

File: `backend/app/api/routes/webhooks.py`

```python
@router.post("/xendit")
async def xendit_webhook(request: Request, db: Session = Depends(get_db)):
    # 1. Reject webhooks without the shared verification token.
    if not xendit.verify_callback_token(request.headers.get("x-callback-token")):
        raise HTTPException(401, "Invalid webhook token")

    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON") from exc

    event = payload.get("event")

    # Xendit test ping.
    if event == "ping":
        return {"received": True}

    # Ignore events this app does not use.
    if event not in ("payment_session.completed", "payment_session.expired"):
        return {"received": True, "ignored": event}

    try:
        # 2. Apply the payment only after all verification checks pass.
        applied = apply_webhook(db, payload)
    except PaymentMismatch as exc:
        raise HTTPException(400, str(exc)) from exc
    except xendit.XenditError as exc:
        raise HTTPException(502, str(exc)) from exc

    return {"received": True, "applied": applied}
```

### 4.7 Applying the webhook safely

File: `backend/app/services/payment.py`

```python
EXPECTED_STATUS = {
    "payment_session.completed": "COMPLETED",
    "payment_session.expired": "EXPIRED",
}


def apply_webhook(db: Session, payload: dict) -> bool:
    event = payload.get("event")
    if event not in EXPECTED_STATUS:
        return False

    data = payload.get("data") or {}
    session_id = data.get("payment_session_id")

    # Find the local payment by the Xendit session ID stored at checkout.
    payment = db.query(Payment).filter(Payment.xendit_session_id == session_id).first()
    if not payment:
        raise PaymentMismatch("Unknown payment session")

    # Idempotency key prevents duplicate webhooks from applying twice.
    event_key = f"{event}:{session_id}"
    if db.query(PaymentTransaction).filter(
        PaymentTransaction.event_key == event_key
    ).first():
        return False

    # Re-check the session directly with Xendit.
    # Do not trust webhook payload alone.
    remote = xendit.get_session(session_id)
    expected = EXPECTED_STATUS[event]

    if (
        remote.get("status") != expected
        or int(remote.get("amount", -1)) != payment.amount_cents
        or remote.get("reference_id") != payment.order_id
    ):
        raise PaymentMismatch("Webhook does not match the stored payment")

    # Store the raw event and its idempotency key.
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
```

Settlement logic:

```python
def _settle(db: Session, payment: Payment, status: str, remote: dict | None = None) -> bool:
    # Already applied: no change.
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

        # Remove purchased products from the user's cart after payment.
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
```

### 4.8 Status, sync, and cancel endpoints

File: `backend/app/api/routes/payments.py`

```python
@router.get("/{order_id}", response_model=PaymentOut)
def status(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    # Read local payment status. Used by frontend polling.
    return PaymentOut.model_validate(_owned_payment(db, user, order_id))


@router.post("/{order_id}/sync", response_model=PaymentOut)
def sync(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    payment = _owned_payment(db, user, order_id)

    # Manual fallback if a webhook was missed.
    sync_from_xendit(db, payment)

    db.refresh(payment)
    return PaymentOut.model_validate(payment)


@router.post("/{order_id}/cancel", response_model=PaymentOut)
def cancel_payment(order_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    payment = _owned_payment(db, user, order_id)

    # Cancel only pending sessions.
    cancel(db, payment)

    db.refresh(payment)
    return PaymentOut.model_validate(payment)
```

Ownership check:

```python
def _owned_payment(db: Session, user: User, order_id: str):
    # A user can only read/cancel their own order.
    order = get_order(db, user.id, order_id)
    if not order or not order.payment:
        raise HTTPException(404, "Payment not found")
    return order.payment
```

### 4.9 Database models

File: `backend/app/models/__init__.py`

```python
class Order(Base, TimestampMixin):
    __tablename__ = "orders"
    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    status = Column(String(20), default="PENDING", nullable=False)
    total_cents = Column(Integer, nullable=False)
    paid_at = Column(DateTime(timezone=True))
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")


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


class PaymentTransaction(Base, TimestampMixin):
    __tablename__ = "payment_transactions"
    id = Column(String(36), primary_key=True, default=new_id)
    payment_id = Column(String(36), ForeignKey("payments.id", ondelete="CASCADE"), nullable=False)
    event_key = Column(String(255), unique=True, nullable=False)
    event_type = Column(String(80), nullable=False)
    payload = Column(JSON, default=dict, nullable=False)
```

### 4.10 Backend endpoint contract

| Endpoint | Method | Auth | Purpose | Success |
| --- | --- | --- | --- | --- |
| `/api/checkout` | POST | Bearer JWT | Create pending order and Xendit session | `200` + order + checkout URL |
| `/api/payments/{order_id}` | GET | Bearer JWT | Read local payment status | `200` + payment |
| `/api/payments/{order_id}/sync` | POST | Bearer JWT | Ask Xendit for current status and settle locally | `200` + payment |
| `/api/payments/{order_id}/cancel` | POST | Bearer JWT | Cancel pending Xendit session | `200` + payment |
| `/api/webhooks/xendit` | POST | `x-callback-token` header | Receive Xendit payment events | `200` + `{ received, applied }` |

Example checkout request:

```json
{
  "items": [
    {
      "product_id": "11111111-1111-4111-8111-111111111111",
      "quantity": 2
    }
  ]
}
```

Example checkout response:

```json
{
  "order": {
    "id": "order-uuid",
    "status": "PENDING",
    "total_cents": 20000,
    "created_at": "2026-11-30T00:00:00",
    "paid_at": null,
    "items": [
      {
        "id": "item-uuid",
        "product_id": "11111111-1111-4111-8111-111111111111",
        "name_snapshot": "Test Lamp",
        "unit_price_cents": 10000,
        "quantity": 2
      }
    ],
    "payment": {
      "id": "payment-uuid",
      "status": "PENDING",
      "amount_cents": 20000,
      "xendit_session_id": "ps-...",
      "xendit_payment_id": null,
      "checkout_url": "https://...",
      "expires_at": "2026-12-01T00:00:00",
      "paid_at": null
    }
  },
  "checkout_url": "https://...",
  "message": "Redirect the customer to Xendit. The order becomes PAID only after a verified webhook."
}
```

Example webhook payload:

```json
{
  "event": "payment_session.completed",
  "created": "2026-11-30T00:00:00Z",
  "data": {
    "payment_session_id": "ps-...",
    "status": "COMPLETED",
    "amount": 20000,
    "reference_id": "order-uuid"
  }
}
```

---

## 5. Phase 4 — Frontend implementation

### 5.1 Checkout page

File: `frontend/pages/checkout.vue`

```vue
<script setup lang="ts">
// Only signed-in users can checkout.
definePageMeta({ middleware: "auth" });

const cart = useCartStore();
const auth = useAuthStore();

onMounted(() => {
  // Empty cart should not reach checkout.
  if (!cart.count) navigateTo("/cart");
});
</script>

<template>
  <div class="mx-auto max-w-5xl px-4 py-12 sm:px-6">
    <h1 class="text-3xl font-semibold">Checkout</h1>
    <p class="mt-1 text-sm text-muted-foreground">
      Signing in as {{ auth.user?.email }}. Payment is handled by Xendit.
    </p>

    <ClientOnly class="mt-8 block">
      <CheckoutForm v-if="cart.count" :lines="cart.items" :total-cents="cart.totalCents" />
      <!-- ...fallback/loading UI... -->
    </ClientOnly>
  </div>
</template>
```

### 5.2 Frontend payment service

File: `frontend/services/payments.ts`

```ts
export function usePaymentsService() {
  // useApi() adds the Bearer JWT automatically.
  const { request } = useApi();

  return {
    // Calls backend POST /api/checkout.
    checkout: (items: CartLine[]) =>
      request<CheckoutResponse>("/checkout", {
        method: "POST",
        body: {
          // Only IDs and quantities are sent.
          // Prices are recalculated on the backend.
          items: items.map((item) => ({
            product_id: item.product_id,
            quantity: item.quantity,
          })),
        },
      }),

    // Calls backend GET /api/payments/{order_id}.
    status: (orderId: string) => request<Payment>(`/payments/${orderId}`),

    // Calls backend POST /api/payments/{order_id}/sync.
    sync: (orderId: string) =>
      request<Payment>(`/payments/${orderId}/sync`, { method: "POST" }),

    // Calls backend POST /api/payments/{order_id}/cancel.
    cancel: (orderId: string) =>
      request<Payment>(`/payments/${orderId}/cancel`, { method: "POST" }),
  };
}
```

### 5.3 Checkout form

File: `frontend/components/checkout/CheckoutForm.vue`

```vue
<script setup lang="ts">
const props = defineProps<{ lines: CartLine[]; totalCents: number }>();

const auth = useAuthStore();
const cart = useCartStore();
const payments = usePaymentsService();
const error = ref("");
const busy = ref(false);

async function pay() {
  error.value = "";
  busy.value = true;
  try {
    // 1. Ask our backend to create the order and Xendit session.
    const result = await payments.checkout(props.lines);

    // 2. Keep the hosted checkout URL temporarily for the redirect page.
    sessionStorage.setItem(
      `verdant_checkout_${result.order.id}`,
      result.checkout_url ?? "",
    );
    sessionStorage.setItem("verdant_last_order", result.order.id);

    // 3. Clear local cart now that the backend has snapshotted the order.
    cart.clear();

    // 4. Go to our processing page, which redirects to Xendit and then polls.
    await navigateTo(
      `/payment/processing?order_id=${result.order.id}&start=1`,
      { external: false },
    );
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    busy.value = false;
  }
}
</script>
```

Template button:

```vue
<Button size="lg" class="w-full" :disabled="busy || !lines.length" @click="pay">
  {{ busy ? "Creating secure checkout..." : `Pay ${formatMoney(totalCents)}` }}
</Button>

<p class="text-center text-xs text-muted-foreground">
  Order status changes to PAID only after Xendit confirms the payment.
</p>
```

### 5.4 Processing page and polling

File: `frontend/pages/payment/processing.vue`

```ts
async function check() {
  if (!orderId.value) return;
  try {
    // Ask our backend for the local payment status.
    const payment = await payments.status(orderId.value);
    status.value = payment.status;

    const upper = payment.status.toUpperCase();

    // Navigate only after backend confirms payment is settled.
    if (upper === "PAID" || upper === "COMPLETED") {
      await navigateTo(`/payment/success?order_id=${orderId.value}`);
    } else if (["FAILED", "EXPIRED", "CANCELED", "CANCELLED"].includes(upper)) {
      await navigateTo(`/payment/failed?order_id=${orderId.value}`);
    }
  } catch (err) {
    error.value = apiMessage(err);
  }
}

onMounted(() => {
  checkoutUrl.value =
    sessionStorage.getItem(`verdant_checkout_${orderId.value}`) ?? "";

  if (route.query.start === "1" && checkoutUrl.value.startsWith("https://")) {
    // First visit: send the browser to the Xendit hosted checkout page.
    window.location.assign(checkoutUrl.value);
    return;
  }

  // Return visit or fallback: poll backend status every 4 seconds.
  check();
  timer = setInterval(check, 4000);
});
```

Why polling is used locally:

- Local `FRONTEND_URL` is HTTP.
- The app only sends `success_return_url` and `cancel_return_url` when the site URL is HTTPS.
- Xendit webhooks also need a public HTTPS URL, which is not available by default locally.
- Polling `GET /api/payments/{order_id}` lets the browser update after the backend webhook handler settles the payment.

### 5.5 Success and failed pages

File: `frontend/pages/payment/success.vue`

```ts
const paid = computed(() => {
  const status = (order.value?.payment?.status ?? order.value?.status ?? "").toUpperCase();
  return status === "PAID" || status === "COMPLETED";
});

onMounted(() => {
  cart.clear();

  // Keep refreshing until the webhook has been applied.
  timer = setInterval(async () => {
    if (paid.value) {
      if (timer) clearInterval(timer);
      return;
    }
    await refresh();
  }, 4000);
});
```

File: `frontend/pages/payment/failed.vue`

```vue
<PaymentStatus
  :status="order?.status ?? 'FAILED'"
  title="Payment was not completed"
  message="No charge was confirmed for this order. You can try again or browse the shop."
/>
```

### 5.6 Order detail manual controls

File: `frontend/pages/orders/[id].vue`

```ts
async function run(action: "sync" | "cancel") {
  busy.value = true;
  actionError.value = "";
  try {
    // Manual fallback when webhook delivery is delayed or missing.
    if (action === "sync") await payments.sync(orderId.value);
    else await payments.cancel(orderId.value);

    await refresh();
  } catch (err) {
    actionError.value = apiMessage(err);
  } finally {
    busy.value = false;
  }
}
```

```vue
<Button variant="outline" :disabled="busy" @click="run('sync')">
  Check status
</Button>

<Button variant="ghost" :disabled="busy" @click="run('cancel')">
  Cancel payment
</Button>
```

---

## 6. Phase 5 — Frontend-to-backend call summary

| Frontend action | Frontend code | Backend endpoint | Result |
| --- | --- | --- | --- |
| Click Pay | `payments.checkout(lines)` | `POST /api/checkout` | Creates order + Xendit session |
| Redirect to Xendit | `window.location.assign(checkoutUrl)` | Xendit hosted page | Customer pays |
| Poll status | `payments.status(orderId)` | `GET /api/payments/{order_id}` | Shows PAID/PENDING/EXPIRED |
| Check manually | `payments.sync(orderId)` | `POST /api/payments/{order_id}/sync` | Re-checks Xendit server-side |
| Cancel manually | `payments.cancel(orderId)` | `POST /api/payments/{order_id}/cancel` | Cancels pending session |

All app endpoints except the webhook require the Verdant JWT:

```http
Authorization: Bearer <verdant-jwt>
```

The webhook is different. It is called by Xendit and uses:

```http
x-callback-token: <webhook-verification-token>
```

---

## 7. Phase 6 — Run and verify

### 7.1 Backend tests

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

Expected:

```text
4 passed
```

Tests include:

- `test_checkout_creates_pending_order` — mock Xendit session creation and verify a pending order is created.
- `test_webhook_verifies_token_and_marks_paid_once` — reject missing token, apply valid webhook once, ignore duplicate.

### 7.2 Frontend checks

```powershell
cd frontend
npm run typecheck
npm run build
```

### 7.3 Manual checkout smoke test

1. Open `http://localhost:3000`.
2. Sign in.
3. Add a product to the cart.
4. Open `/checkout`.
5. Click **Pay**.
6. Confirm the browser redirects to Xendit hosted checkout.

Previously verified result:

```text
checkout=OK url=True
```

### 7.4 Webhook token smoke test

Correct token should be accepted:

```text
webhook_correct_token=OK received=True
```

Wrong/missing token should be rejected:

```text
webhook_wrong_token=401
```

You can send a ping event to the local webhook with the token from `.env`:

```powershell
$token = (Get-Content .env | Where-Object { $_ -like "XENDIT_CALLBACK_TOKEN=*" }).Split("=", 2)[1]

Invoke-WebRequest -UseBasicParsing `
  -Method Post `
  -Uri "http://localhost:8000/api/webhooks/xendit" `
  -Headers @{ "x-callback-token" = $token } `
  -ContentType "application/json" `
  -Body '{"event":"ping"}'
```

Expected:

```json
{"received":true}
```

---

## 8. Security decisions to explain in class

### 8.1 Why recompute the total on the backend?

The browser can be modified. If the frontend sent `amount: 1`, a weak backend would create a ₱0.01 payment for an expensive cart. This app sends only `product_id` and `quantity`, then computes `price_cents * quantity` using database values.

### 8.2 Why not store the Xendit secret key in the frontend?

The secret key authenticates backend requests to Xendit. Anything in the frontend bundle is public. This app keeps the secret key in `.env` and uses it only inside `backend/app/services/xendit.py`.

### 8.3 Why verify the webhook token?

Without `x-callback-token`, anyone could post a fake `payment_session.completed` event to the app. `verify_callback_token()` rejects requests with a missing or wrong token.

### 8.4 Why call Xendit again after receiving a webhook?

The webhook payload could be stale, duplicated, or manipulated if the token were leaked. The backend calls `GET /sessions/{session_id}` and checks:

- `status` is the expected status
- `amount` equals the stored `payment.amount_cents`
- `reference_id` equals the stored `order.id`

### 8.5 Why store `payment_transactions`?

Webhook delivery can repeat. The unique `event_key` (`event:session_id`) makes webhook handling idempotent. A duplicate returns `applied: false` instead of settling twice.

### 8.6 Why not mark paid from the browser redirect?

A redirect is only a user returning to the site. It is not proof of payment. The app marks `PAID` only in `_settle()` after verified webhook or server-side sync.

### 8.7 Why integer centavos?

Floating-point money causes rounding errors. All prices and totals are stored as integers, e.g. `10000` means `₱100.00`.

---

## 9. Troubleshooting table

| Symptom | Cause | Fix |
| --- | --- | --- |
| `XENDIT_SECRET_KEY is not configured` | Env missing in backend | Set it in `.env`, recreate backend |
| Xendit returns `401/403` on session creation | Wrong secret key or wrong mode | Use sandbox `xnd_development_...` key |
| Checkout returns `502 Xendit ...` | Network error or invalid payload | Check backend logs and Xendit dashboard response |
| `Xendit 409: customer: The reference_id entered has been used before` | `customer.reference_id` was reused from the same user on another checkout | Use a unique reference per session, e.g. `cust{order.id}` |
| Webhook returns `401 Invalid webhook token` | Header missing/token mismatch | Use exact token from `.env` in Xendit webhook settings |
| Webhook returns `400 Unknown payment session` | `payment_session_id` not in DB | Checkout session was not saved or payload is from another environment |
| Webhook returns `400 Webhook does not match...` | Amount/reference/status mismatch | Ensure webhook and checkout use same Xendit account/environment |
| Order stays PENDING | Webhook not delivered or token wrong | Use tunnel, verify webhook URL/token, or click Check status |
| Success page stays "Confirming" | Webhook not applied yet | Keep page open; use manual sync on order detail |
| No Xendit return redirect locally | `FRONTEND_URL` is HTTP | Expected behavior; use polling or set HTTPS URL in production |

---

## 10. Suggested class presentation roadmap

Use this order when explaining the feature:

1. **Problem statement** — the store needs hosted, secure payment without handling card data.
2. **Provider choice** — Xendit Payment Session in `PAYMENT_LINK` mode.
3. **Account setup** — sandbox secret key, webhook token, webhook URL, events.
4. **Environment wiring** — backend-only keys, amount in centavos.
5. **Checkout creation** — backend recomputes total, creates order, calls Xendit `/sessions`.
6. **Frontend redirect** — store checkout URL, go to processing page, redirect to Xendit.
7. **Webhook verification** — token check, session lookup, idempotency, Xendit re-check.
8. **Settlement** — mark payment `COMPLETED`, order `PAID`, clear purchased cart items.
9. **Frontend polling** — poll `GET /api/payments/{order_id}` until status settles.
10. **Manual recovery** — sync and cancel buttons on order detail page.
11. **Security discussion** — secret key handling, amount validation, duplicate webhooks, no browser trust.
12. **Demo** — add to cart, checkout, pay in sandbox, observe order status change.

Closing statement:

> The gateway page is where the customer pays, but the backend is where payment truth is established. The important engineering work is the verified webhook, the server-side re-check, and idempotent settlement.
