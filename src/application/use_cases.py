from pathlib import Path

from src.application.ports import VideoDetectionService
from src.domain.entities import VideoDetectionResult
from src.domain.exceptions import InvalidVideoError


class DetectSheepInVideoUseCase:
    def __init__(self, detection_service: VideoDetectionService) -> None:
        self._detection_service = detection_service

    def execute(
        self,
        video_path: Path,
        video_name: str,
        frame_interval: int,
        annotated_output_path: Path | None = None,
    ) -> VideoDetectionResult:
        if frame_interval <= 0:
            raise InvalidVideoError("Frame interval must be greater than zero.")

        if not video_path.exists() or not video_path.is_file():
            raise InvalidVideoError("Temporary video file was not created correctly.")

        return self._detection_service.detect(
            video_path=video_path,
            video_name=video_name,
            frame_interval=frame_interval,
            annotated_output_path=annotated_output_path,
        )
