from src.domain.entities import BoundingBox, Detection
from src.infrastructure.config import Settings
from src.infrastructure.detection.yolo_sheep_detector import YoloSheepVideoDetectionService


class FakeCv2:
    FONT_HERSHEY_SIMPLEX = 0
    LINE_AA = 0

    def __init__(self) -> None:
        self.rectangle_calls: list[tuple[tuple[int, int, int], int]] = []
        self.text_calls: list[tuple[tuple[int, int, int], int]] = []

    def rectangle(self, image, start, end, color, thickness):
        self.rectangle_calls.append((color, thickness))

    def putText(
        self,
        image,
        text,
        org,
        font_face,
        font_scale,
        color,
        thickness,
        line_type,
    ):
        self.text_calls.append((color, thickness))


class FakeFrame:
    def copy(self):
        return self


def test_draw_detections_uses_palette_backed_annotation_color():
    settings = Settings(default_annotation_counter_type="female")
    service = YoloSheepVideoDetectionService(settings)
    service._choose_annotation_counter_type = lambda: "female"
    cv2 = FakeCv2()
    frame = FakeFrame()

    service._draw_detections(
        cv2=cv2,
        frame=frame,
        detections=[
            Detection(
                label="sheep",
                confidence=0.9,
                bbox=BoundingBox(x1=1, y1=2, x2=3, y2=4),
            )
        ],
    )

    assert cv2.rectangle_calls == [((216, 99, 255), 2)]
    assert cv2.text_calls == [((216, 99, 255), 2)]


def test_draw_detections_uses_seeded_random_palette_sequence():
    service = YoloSheepVideoDetectionService(Settings())
    cv2 = FakeCv2()
    frame = FakeFrame()

    service._draw_detections(
        cv2=cv2,
        frame=frame,
        detections=[
            Detection(
                label="sheep",
                confidence=0.9,
                bbox=BoundingBox(x1=1, y1=2, x2=3, y2=4),
            ),
            Detection(
                label="sheep",
                confidence=0.8,
                bbox=BoundingBox(x1=5, y1=6, x2=7, y2=8),
            ),
        ],
    )

    assert cv2.rectangle_calls == [((51, 156, 255), 2), ((255, 167, 89), 2)]
    assert cv2.text_calls == [((51, 156, 255), 2), ((255, 167, 89), 2)]
