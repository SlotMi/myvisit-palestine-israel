"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import accounts, catalog, cookies, monitors, proxies
from app.core.config import settings
from app.db.session import AsyncSessionLocal, init_db
from app.services.ip_manager import ensure_default_israeli_pool
from app.workers.monitor_engine import monitor_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with AsyncSessionLocal() as db:
        await ensure_default_israeli_pool(db)
    yield
    await monitor_engine.stop_all()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog.router, prefix=settings.API_V1_PREFIX)
app.include_router(accounts.router, prefix=settings.API_V1_PREFIX)
app.include_router(cookies.router, prefix=settings.API_V1_PREFIX)
app.include_router(proxies.router, prefix=settings.API_V1_PREFIX)
app.include_router(monitors.router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.APP_NAME}
