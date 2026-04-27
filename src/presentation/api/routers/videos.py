import logging
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import APIRouter, Depends, File, Form, UploadFile
from starlette.concurrency import run_in_threadpool

from src.application.use_cases import DetectSheepInVideoUseCase
from src.domain.exceptions import InvalidVideoError, UnsupportedVideoFormatError
from src.infrastructure.config import Settings
from src.infrastructure.dependencies import get_app_settings, get_detect_sheep_use_case
from src.presentation.api.schemas import VideoDetectionResponse


logger = logging.getLogger(__name__)

router = APIRouter(tags=["videos"])

UPLOAD_CHUNK_SIZE = 1024 * 1024


@router.post("/videos/detect", response_model=VideoDetectionResponse)
async def detect_sheep_in_video(
    file: UploadFile = File(...),
    frame_interval: int | None = Form(default=None, gt=0),
    use_case: DetectSheepInVideoUseCase = Depends(get_detect_sheep_use_case),
    settings: Settings = Depends(get_app_settings),
) -> VideoDetectionResponse:
    original_filename = file.filename or ""
    extension = Path(original_filename).suffix.lower()

    if not original_filename:
        raise InvalidVideoError("A video filename is required.")

    if extension not in settings.supported_video_extensions:
        raise UnsupportedVideoFormatError(
            "Unsupported video format. "
            f"Allowed formats: {', '.join(settings.supported_video_extensions)}."
        )

    applied_frame_interval = frame_interval or settings.default_frame_interval

    with TemporaryDirectory(dir=settings.temp_dir) as temp_dir:
        temp_path = Path(temp_dir) / f"upload{extension}"
        await _save_upload_to_disk(
            upload=file,
            destination=temp_path,
            max_upload_size_mb=settings.max_upload_size_mb,
        )

        logger.info(
            "Saved upload to temporary storage",
            extra={"video_name": original_filename, "temp_path": str(temp_path)},
        )

        result = await run_in_threadpool(
            use_case.execute,
            temp_path,
            original_filename,
            applied_frame_interval,
        )

    return VideoDetectionResponse.model_validate(asdict(result))


async def _save_upload_to_disk(
    upload: UploadFile,
    destination: Path,
    max_upload_size_mb: int,
) -> None:
    bytes_written = 0
    max_bytes = max_upload_size_mb * 1024 * 1024

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await upload.read(UPLOAD_CHUNK_SIZE)
                if not chunk:
                    break

                bytes_written += len(chunk)
                if bytes_written > max_bytes:
                    raise InvalidVideoError(
                        f"Uploaded file exceeds the {max_upload_size_mb} MB limit."
                    )

                output.write(chunk)
    finally:
        await upload.close()
