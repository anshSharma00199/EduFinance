import asyncio
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import async_engine
from app.core.error_handlers import register_exception_handlers
from app.core.limits import RequestLimits
from app.core.logging import setup_logging
from app.routers import (
    calculations,
    courses,
    health,
    loans,
    reports,
    universities,
)

setup_logging()



@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    worker = asyncio.create_task(reports.retention_worker())
    try:
        yield
    finally:
        worker.cancel()
        with suppress(asyncio.CancelledError):
            await worker
        await async_engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="EduFinance AI - International Education Financial Intelligence Platform",
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
)

app.add_middleware(RequestLimits)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=False,
    allow_methods=["GET","POST","DELETE"],
    allow_headers=["Authorization","Content-Type"], expose_headers=["X-Request-ID"],
)


@app.middleware("http")
async def add_request_id(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["Cache-Control"]="no-store"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response


register_exception_handlers(app)

app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(universities.router, prefix="/api/v1", tags=["universities"])
app.include_router(courses.router, prefix="/api/v1", tags=["courses"])
app.include_router(calculations.router, prefix="/api/v1", tags=["calculations"])
app.include_router(loans.router, prefix="/api/v1", tags=["loans"])
app.include_router(reports.router, prefix="/api/v1", tags=["reports"])


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs" if settings.DEBUG else "disabled",
    }
