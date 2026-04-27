from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.infrastructure.video.palette import CounterType


class Settings(BaseSettings):
    app_name: str = "Ganadotech Video Analyzer API"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    log_level: str = "INFO"
    temp_dir: Path | None = None
    default_frame_interval: int = 10
    max_upload_size_mb: int = 200
    model_weights: str = "yolov8n.pt"
    sheep_label: str = "sheep"
    default_annotation_counter_type: CounterType = "male"
    annotation_color_seed: int = 42
    confidence_threshold: float = Field(default=0.25, ge=0.0, le=1.0)
    iou_threshold: float = Field(default=0.45, ge=0.0, le=1.0)
    device: str = "cpu"
    supported_video_extensions_csv: str = ".mp4,.mov,.avi,.mkv,.mpeg,.mpg,.webm"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def supported_video_extensions(self) -> tuple[str, ...]:
        return tuple(
            extension.strip().lower()
            for extension in self.supported_video_extensions_csv.split(",")
            if extension.strip()
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
