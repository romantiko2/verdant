from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...services import xendit
from ...services.payment import PaymentMismatch, apply_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/xendit")
async def xendit_webhook(request: Request, db: Session = Depends(get_db)):
    if not xendit.verify_callback_token(request.headers.get("x-callback-token")):
        raise HTTPException(401, "Invalid webhook token")

    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON") from exc

    event = payload.get("event")
    if event == "ping":
        return {"received": True}
    if event not in ("payment_session.completed", "payment_session.expired"):
        return {"received": True, "ignored": event}

    try:
        applied = apply_webhook(db, payload)
    except PaymentMismatch as exc:
        raise HTTPException(400, str(exc)) from exc
    except xendit.XenditError as exc:
        raise HTTPException(502, str(exc)) from exc

    return {"received": True, "applied": applied}
