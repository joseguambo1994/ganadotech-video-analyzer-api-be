from functools import lru_cache

from src.application.use_cases import DetectSheepInVideoUseCase
from src.infrastructure.config import Settings, get_settings
from src.infrastructure.detection.yolo_sheep_detector import YoloSheepVideoDetectionService


@lru_cache
def get_detection_service() -> YoloSheepVideoDetectionService:
    settings = get_settings()
    return YoloSheepVideoDetectionService(settings)


def get_detect_sheep_use_case() -> DetectSheepInVideoUseCase:
    return DetectSheepInVideoUseCase(get_detection_service())


def get_app_settings() -> Settings:
    return get_settings()
