from fastapi import FastAPI

from src.infrastructure.config import get_settings
from src.infrastructure.logging import configure_logging
from src.presentation.api.exception_handlers import register_exception_handlers
from src.presentation.api.routers import health, videos


settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

register_exception_handlers(app)
app.include_router(health.router)
app.include_router(videos.router, prefix=settings.api_prefix)
