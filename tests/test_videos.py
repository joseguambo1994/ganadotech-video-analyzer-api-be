from src.domain.entities import (
    BoundingBox,
    Detection,
    DetectionSummary,
    FrameDetections,
    VideoDetectionResult,
    VideoMetadata,
)


class StubUseCase:
    def execute(
        self,
        video_path,
        video_name,
        frame_interval,
        annotated_output_path=None,
    ):
        return VideoDetectionResult(
            video_name=video_name,
            duration_seconds=2.5,
            frame_interval=frame_interval,
            metadata=VideoMetadata(
                fps=30.0,
                frame_count=75,
                width=1280,
                height=720,
            ),
            frames=[
                FrameDetections(
                    frame_index=0,
                    timestamp_seconds=0.0,
                    detections=[
                        Detection(
                            label="sheep",
                            confidence=0.91,
                            bbox=BoundingBox(x1=1, y1=2, x2=3, y2=4),
                        )
                    ],
                )
            ],
            summary=DetectionSummary(frames_processed=1, total_detections=1),
        )


def test_detect_video_returns_structured_response(client, override_detection_use_case):
    override_detection_use_case(StubUseCase())

    response = client.post(
        "/api/v1/videos/detect",
        files={"file": ("sample.mp4", b"fake-video-content", "video/mp4")},
        data={"frame_interval": "5"},
    )

    payload = response.json()

    assert response.status_code == 200
    assert payload["video_name"] == "sample.mp4"
    assert payload["frame_interval"] == 5
    assert payload["summary"]["total_detections"] == 1
    assert payload["frames"][0]["detections"][0]["label"] == "sheep"


def test_detect_video_rejects_unsupported_extension(client):
    response = client.post(
        "/api/v1/videos/detect",
        files={"file": ("sample.txt", b"not-a-video", "text/plain")},
    )

    assert response.status_code == 400
    assert "Unsupported video format" in response.json()["detail"]
