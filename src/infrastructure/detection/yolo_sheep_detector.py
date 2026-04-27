import logging
import random
from pathlib import Path
from typing import Any

from src.domain.entities import (
    BoundingBox,
    Detection,
    DetectionSummary,
    FrameDetections,
    VideoDetectionResult,
    VideoMetadata,
)
from src.domain.exceptions import InvalidVideoError, VideoProcessingError
from src.infrastructure.config import Settings
from src.infrastructure.video.palette import (
    CounterType,
    get_bounding_box_color_bgr,
    get_supported_counter_types,
)


logger = logging.getLogger(__name__)


class YoloSheepVideoDetectionService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: Any | None = None
        self._random = random.Random(settings.annotation_color_seed)
        self._counter_types = get_supported_counter_types()

    def detect(
        self,
        video_path: Path,
        video_name: str,
        frame_interval: int,
        annotated_output_path: Path | None = None,
    ) -> VideoDetectionResult:
        try:
            cv2 = self._load_cv2()
            model = self._get_model()

            logger.info(
                "Starting sheep detection",
                extra={
                    "video_name": video_name,
                    "frame_interval": frame_interval,
                    "device": self._settings.device,
                },
            )

            capture = cv2.VideoCapture(str(video_path))
            if not capture.isOpened():
                raise InvalidVideoError("Uploaded file could not be opened as a video.")

            fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
            frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            duration_seconds = round(frame_count / fps, 3) if fps > 0 else 0.0

            frames: list[FrameDetections] = []
            total_detections = 0
            current_frame_index = 0
            writer = self._create_video_writer(
                cv2=cv2,
                output_path=annotated_output_path,
                fps=fps,
                width=width,
                height=height,
            )

            try:
                while True:
                    success, frame = capture.read()
                    if not success:
                        break

                    detections: list[Detection] = []
                    if current_frame_index % frame_interval == 0:
                        detections = self._detect_sheep(model=model, frame=frame)
                        frames.append(
                            FrameDetections(
                                frame_index=current_frame_index,
                                timestamp_seconds=round(
                                    current_frame_index / fps, 3
                                )
                                if fps > 0
                                else 0.0,
                                detections=detections,
                            )
                        )
                        total_detections += len(detections)

                    if writer is not None:
                        annotated_frame = self._draw_detections(
                            cv2=cv2,
                            frame=frame,
                            detections=detections,
                        )
                        writer.write(annotated_frame)

                    current_frame_index += 1
            finally:
                capture.release()
                if writer is not None:
                    writer.release()

            result = VideoDetectionResult(
                video_name=video_name,
                duration_seconds=duration_seconds,
                frame_interval=frame_interval,
                metadata=VideoMetadata(
                    fps=round(fps, 3),
                    frame_count=frame_count,
                    width=width,
                    height=height,
                ),
                frames=frames,
                summary=DetectionSummary(
                    frames_processed=len(frames),
                    total_detections=total_detections,
                ),
            )

            logger.info(
                "Completed sheep detection",
                extra={
                    "video_name": video_name,
                    "frames_processed": result.summary.frames_processed,
                    "total_detections": result.summary.total_detections,
                },
            )

            return result
        except InvalidVideoError:
            raise
        except Exception as exc:
            logger.exception("Video processing failed for %s", video_name)
            raise VideoProcessingError("Video processing failed.") from exc

    @staticmethod
    def _create_video_writer(
        cv2: Any,
        output_path: Path | None,
        fps: float,
        width: int,
        height: int,
    ) -> Any | None:
        if output_path is None:
            return None

        output_path.parent.mkdir(parents=True, exist_ok=True)
        effective_fps = fps if fps > 0 else 30.0
        writer = cv2.VideoWriter(
            str(output_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            effective_fps,
            (width, height),
        )
        if not writer.isOpened():
            raise VideoProcessingError(
                f"Could not create output video at {output_path}."
            )
        return writer

    def _get_model(self) -> Any:
        if self._model is None:
            YOLO = self._load_yolo()
            self._model = YOLO(self._settings.model_weights)
            logger.info(
                "Loaded YOLO model",
                extra={"model_weights": self._settings.model_weights},
            )
        return self._model

    def _detect_sheep(self, model: Any, frame: Any) -> list[Detection]:
        results = model.predict(
            source=frame,
            conf=self._settings.confidence_threshold,
            iou=self._settings.iou_threshold,
            device=self._settings.device,
            verbose=False,
        )
        result = results[0]
        names = result.names
        boxes = result.boxes

        detections: list[Detection] = []
        for box in boxes:
            class_id = int(box.cls[0].item())
            label = str(names[class_id]).lower()
            if label != self._settings.sheep_label.lower():
                continue

            x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
            confidence = round(float(box.conf[0].item()), 4)
            detections.append(
                Detection(
                    label=self._settings.sheep_label,
                    confidence=confidence,
                    bbox=BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2),
                )
            )

        return detections

    def _draw_detections(
        self,
        cv2: Any,
        frame: Any,
        detections: list[Detection],
    ) -> Any:
        annotated_frame = frame.copy()
        for detection in detections:
            bounding_box_color = get_bounding_box_color_bgr(
                self._choose_annotation_counter_type()
            )
            bbox = detection.bbox
            cv2.rectangle(
                annotated_frame,
                (bbox.x1, bbox.y1),
                (bbox.x2, bbox.y2),
                bounding_box_color,
                2,
            )
            label = f"{detection.label} {detection.confidence:.2f}"
            cv2.putText(
                annotated_frame,
                label,
                (bbox.x1, max(bbox.y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                bounding_box_color,
                2,
                cv2.LINE_AA,
            )
        return annotated_frame

    def _choose_annotation_counter_type(self) -> CounterType:
        return self._random.choice(self._counter_types)

    @staticmethod
    def _load_cv2() -> Any:
        try:
            import cv2
        except ImportError as exc:
            raise VideoProcessingError(
                "OpenCV is not installed. Install project dependencies first."
            ) from exc
        return cv2

    @staticmethod
    def _load_yolo() -> Any:
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise VideoProcessingError(
                "Ultralytics is not installed. Install project dependencies first."
            ) from exc
        return YOLO
