import os

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-with-at-least-32-chars")
os.environ.setdefault("XENDIT_SECRET_KEY", "xnd_development_test_key")
os.environ.setdefault("XENDIT_CALLBACK_TOKEN", "test-callback-token")

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.core.database as database  # noqa: E402
from app.models import Product  # noqa: E402

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
database.engine = engine
database.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = database.Base
Base.metadata.create_all(engine)

from app.core.database import get_db  # noqa: E402
from app.main import app  # noqa: E402


def override_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)
PRODUCT_ID = "11111111-1111-4111-8111-111111111111"


def seed_product():
    db = database.SessionLocal()
    if not db.get(Product, PRODUCT_ID):
        db.add(
            Product(
                id=PRODUCT_ID,
                name="Test Lamp",
                description="A lamp",
                price_cents=10000,
                image_url="/products/lamp.svg",
                stock=10,
                is_active="1",
            )
        )
        db.commit()
    db.close()
