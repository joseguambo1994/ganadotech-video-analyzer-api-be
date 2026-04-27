from dataclasses import dataclass, field


@dataclass(slots=True)
class BoundingBox:
    x1: int
    y1: int
    x2: int
    y2: int


@dataclass(slots=True)
class Detection:
    label: str
    confidence: float
    bbox: BoundingBox


@dataclass(slots=True)
class FrameDetections:
    frame_index: int
    timestamp_seconds: float
    detections: list[Detection] = field(default_factory=list)


@dataclass(slots=True)
class VideoMetadata:
    fps: float
    frame_count: int
    width: int
    height: int


@dataclass(slots=True)
class DetectionSummary:
    frames_processed: int
    total_detections: int


@dataclass(slots=True)
class VideoDetectionResult:
    video_name: str
    duration_seconds: float
    frame_interval: int
    metadata: VideoMetadata
    frames: list[FrameDetections] = field(default_factory=list)
    summary: DetectionSummary = field(
        default_factory=lambda: DetectionSummary(frames_processed=0, total_detections=0)
    )
