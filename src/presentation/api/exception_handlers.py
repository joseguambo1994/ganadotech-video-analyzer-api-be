import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    DomainError,
    InvalidVideoError,
    UnsupportedVideoFormatError,
    VideoProcessingError,
)


logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(UnsupportedVideoFormatError)
    async def unsupported_video_format_handler(
        request: Request,
        exc: UnsupportedVideoFormatError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(InvalidVideoError)
    async def invalid_video_handler(
        request: Request,
        exc: InvalidVideoError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(VideoProcessingError)
    async def processing_error_handler(
        request: Request,
        exc: VideoProcessingError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DomainError)
    async def domain_error_handler(
        request: Request,
        exc: DomainError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unhandled error during request processing")
        return JSONResponse(
            status_code=500,
            content={"detail": "Unexpected internal server error."},
        )
