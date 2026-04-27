from pydantic import BaseModel, ConfigDict, Field


class BoundingBoxResponse(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int


class DetectionResponse(BaseModel):
    label: str
    confidence: float
    bbox: BoundingBoxResponse


class FrameDetectionsResponse(BaseModel):
    frame_index: int
    timestamp_seconds: float
    detections: list[DetectionResponse]


class VideoMetadataResponse(BaseModel):
    fps: float
    frame_count: int
    width: int
    height: int


class DetectionSummaryResponse(BaseModel):
    frames_processed: int
    total_detections: int


class VideoDetectionResponse(BaseModel):
    video_name: str
    duration_seconds: float
    frame_interval: int
    metadata: VideoMetadataResponse
    frames: list[FrameDetectionsResponse]
    summary: DetectionSummaryResponse

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "video_name": "sample.mp4",
                "duration_seconds": 12.4,
                "frame_interval": 10,
                "metadata": {
                    "fps": 30.0,
                    "frame_count": 372,
                    "width": 1280,
                    "height": 720,
                },
                "frames": [
                    {
                        "frame_index": 0,
                        "timestamp_seconds": 0.0,
                        "detections": [
                            {
                                "label": "sheep",
                                "confidence": 0.91,
                                "bbox": {
                                    "x1": 120,
                                    "y1": 80,
                                    "x2": 300,
                                    "y2": 240,
                                },
                            }
                        ],
                    }
                ],
                "summary": {
                    "frames_processed": 32,
                    "total_detections": 57,
                },
            }
        }
    )


class HealthResponse(BaseModel):
    status: str = Field(examples=["ok"])
