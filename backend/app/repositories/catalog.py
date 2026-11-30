from sqlalchemy.orm import Session

from ..models import Category, Product


def list_products(db: Session):
    products = [
        product
        for product in db.query(Product).order_by(Product.name).all()
        if product.active
    ]
    categories = {c.id: c for c in db.query(Category).all()}
    for product in products:
        product.category = categories.get(product.category_id)
    return products


def get_product(db: Session, product_id: str):
    return db.get(Product, product_id)
