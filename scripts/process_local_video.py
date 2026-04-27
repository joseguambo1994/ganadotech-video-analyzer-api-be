import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.application.use_cases import DetectSheepInVideoUseCase
from src.infrastructure.config import get_settings
from src.infrastructure.detection.yolo_sheep_detector import YoloSheepVideoDetectionService
from src.infrastructure.logging import configure_logging


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Process a local video and render sheep detections into an annotated video."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("src/infrastructure/video/ganadotech.mp4"),
        help="Path to the input video file.",
    )
    parser.add_argument(
        "--output-video",
        type=Path,
        default=Path("artifacts/ganadotech_annotated.mp4"),
        help="Path to the annotated output video.",
    )
    parser.add_argument(
        "--output-json",
        type=Path,
        default=Path("artifacts/ganadotech_detections.json"),
        help="Path to the JSON detection report.",
    )
    parser.add_argument(
        "--frame-interval",
        type=int,
        default=1,
        help="Analyze every Nth frame. Defaults to 1 for full annotation.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)

    detection_service = YoloSheepVideoDetectionService(settings)
    use_case = DetectSheepInVideoUseCase(detection_service)
    result = use_case.execute(
        video_path=args.input,
        video_name=args.input.name,
        frame_interval=args.frame_interval,
        annotated_output_path=args.output_video,
    )

    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(asdict(result), indent=2), encoding="utf-8")

    print(
        json.dumps(
            {
                "output_video": str(args.output_video),
                "output_json": str(args.output_json),
                "frames_processed": result.summary.frames_processed,
                "total_detections": result.summary.total_detections,
            }
        )
    )


if __name__ == "__main__":
    main()
