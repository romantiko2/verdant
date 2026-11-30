import hmac
import re

import httpx

from ..core.config import settings


class XenditError(Exception):
    pass


def _headers() -> dict:
    return {"Content-Type": "application/json"}


def _auth() -> tuple[str, str]:
    return settings.xendit_secret_key, ""


def _request(method: str, path: str, payload: dict | None = None) -> dict:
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

    if response.status_code >= 400:
        message = response.json().get("message", response.text[:200])
        raise XenditError(f"Xendit {response.status_code}: {message}")
    return response.json()


def _alnum(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", value) or "Shopper"


def verify_callback_token(header_value: str | None) -> bool:
    if not header_value or not settings.xendit_callback_token:
        return False
    return hmac.compare_digest(header_value, settings.xendit_callback_token)


def create_session(order, user, items: list[dict]) -> dict:
    names = _alnum(user.full_name).split()
    payload = {
        "reference_id": order.id,
        "session_type": "PAY",
        "mode": "PAYMENT_LINK",
        "amount": order.total_cents,
        "currency": "PHP",
        "country": "PH",
        "locale": "en",
        "description": f"Order {order.id}",
        "customer": {
            "reference_id": f"cust{_alnum(order.id)}",
            "type": "INDIVIDUAL",
            "email": user.email,
            "individual_detail": {
                "given_names": names[0] if names else "Shopper",
                "surname": " ".join(names[1:]) or "Shopper",
            },
        },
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
        payload["success_return_url"] = f"{site}/payment/success?order_id={order.id}"
        payload["cancel_return_url"] = f"{site}/payment/failed?order_id={order.id}"

    return _request("POST", "/sessions", payload)


def get_session(session_id: str) -> dict:
    return _request("GET", f"/sessions/{session_id}")


def cancel_session(session_id: str) -> dict:
    return _request("POST", f"/sessions/{session_id}/cancel")
