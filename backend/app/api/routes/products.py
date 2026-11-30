from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...repositories.catalog import get_product, list_products
from ...schemas.catalog import ProductListOut, ProductOut

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductListOut)
def products(db: Session = Depends(get_db)):
    items = list_products(db)
    return ProductListOut(items=[ProductOut.model_validate(p) for p in items], total=len(items))


@router.get("/{product_id}", response_model=ProductOut)
def product(product_id: str, db: Session = Depends(get_db)):
    item = get_product(db, product_id)
    if not item or not item.active:
        raise HTTPException(404, "Product not found")
    return ProductOut.model_validate(item)
