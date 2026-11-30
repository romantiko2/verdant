from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import auth, cart, checkout, orders, payments, products, users, webhooks
from .core.database import Base, engine
from . import models  # noqa: F401 - registers tables
from .middleware.security_headers import SecurityHeadersMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Verdant API", version="1.0.0", lifespan=lifespan)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (auth, products, cart, checkout, orders, payments, users, webhooks):
    app.include_router(router.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}
