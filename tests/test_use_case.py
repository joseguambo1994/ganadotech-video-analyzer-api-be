from pathlib import Path

from src.application.use_cases import DetectSheepInVideoUseCase
from src.domain.entities import DetectionSummary, VideoDetectionResult, VideoMetadata


class StubDetectionService:
    def __init__(self) -> None:
        self.received_args = None

    def detect(
        self,
        video_path: Path,
        video_name: str,
        frame_interval: int,
        annotated_output_path: Path | None = None,
    ):
        self.received_args = (
            video_path,
            video_name,
            frame_interval,
            annotated_output_path,
        )
        return VideoDetectionResult(
            video_name=video_name,
            duration_seconds=1.0,
            frame_interval=frame_interval,
            metadata=VideoMetadata(fps=25.0, frame_count=25, width=640, height=360),
            frames=[],
            summary=DetectionSummary(frames_processed=1, total_detections=0),
        )


def test_detect_sheep_use_case_delegates_to_detection_service(tmp_path):
    video_path = tmp_path / "sample.mp4"
    video_path.write_bytes(b"video")
    detection_service = StubDetectionService()
    use_case = DetectSheepInVideoUseCase(detection_service)

    result = use_case.execute(video_path=video_path, video_name="sample.mp4", frame_interval=5)

    assert result.video_name == "sample.mp4"
    assert detection_service.received_args == (video_path, "sample.mp4", 5, None)
