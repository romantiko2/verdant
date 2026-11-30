from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import current_user
from ...models import User
from ...repositories.orders import list_orders
from ...schemas.auth import UserOut
from ...schemas.auth import ProfileUpdate
from ...schemas.catalog import AccountOut

router = APIRouter(prefix="/account", tags=["account"])


@router.get("", response_model=AccountOut)
def account(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return AccountOut(user=UserOut.model_validate(user), total_orders=len(list_orders(db, user.id)))


@router.patch("", response_model=UserOut)
def update(payload: ProfileUpdate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    user.full_name = payload.full_name
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)
