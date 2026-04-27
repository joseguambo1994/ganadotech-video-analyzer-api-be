from pathlib import Path
from typing import Protocol

from src.domain.entities import VideoDetectionResult


class VideoDetectionService(Protocol):
    def detect(
        self,
        video_path: Path,
        video_name: str,
        frame_interval: int,
        annotated_output_path: Path | None = None,
    ) -> VideoDetectionResult:
        """Run sheep detection on a video file."""
