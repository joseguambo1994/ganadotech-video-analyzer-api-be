# Ganadotech Video Analyzer API

Backend API for the first phase of the sheep monitoring platform. This version only performs object detection for sheep in uploaded videos. It does not implement tracking, classification, newborn detection, heat detection, sickness detection, or counting logic yet.

## Stack

- Python 3.11
- FastAPI
- OpenCV
- Ultralytics YOLOv8 running on CPU
- Docker

## Architecture

The codebase follows a simple clean-architecture split:

- `src/domain`: pure entities and business exceptions
- `src/application`: use cases and service ports
- `src/infrastructure`: configuration, logging, and YOLO/OpenCV implementation
- `src/presentation`: FastAPI routes, schemas, and HTTP exception mapping

This keeps the detection model isolated so later phases can add counting, classification, event detection, and Angular integration without mixing concerns.

## Shared indicator palette

The backend exports the frontend-aligned sheep indicator palette in [src/infrastructure/video/palette.py](C:/Users/Jose/Documents/Ganadotech/ganadotech-video-analyzer-api-be/src/infrastructure/video/palette.py).

Available mappings:

```json
{
  "male": "#59A7FF",
  "female": "#FF63D8",
  "newborn": "#FF3B30",
  "inHeat": "#34D84E",
  "sick": "#00CFC0",
  "forSale": "#FF9C33"
}
```

Use `get_bounding_box_color(counter_type)` for the hex value and `get_bounding_box_color_bgr(counter_type)` when drawing with OpenCV.

## Practical model note

This project uses `yolov8n.pt` as the default baseline detector. It is a general COCO-pretrained model, not a sheep-farm-specific model. It can detect the COCO `sheep` class, which is practical for phase 1, but accuracy may need domain-specific fine-tuning later for ranch footage, distance, lighting, and occlusion.

## Local setup

1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy environment defaults if needed:

```bash
copy .env.example .env
```

4. Run the API:

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`.

On the first real detection request, Ultralytics may download the default `yolov8n.pt` weights if they are not already cached locally.

## Environment variables

Main settings are defined in `.env.example`.

- `API_PREFIX`: defaults to `/api/v1`
- `DEFAULT_FRAME_INTERVAL`: default frame skip interval
- `MAX_UPLOAD_SIZE_MB`: upload size limit
- `MODEL_WEIGHTS`: YOLO weights path or model name
- `CONFIDENCE_THRESHOLD`: detection confidence threshold
- `IOU_THRESHOLD`: NMS IoU threshold
- `DEVICE`: keep this as `cpu` for the requested CPU-only mode
- `SUPPORTED_VIDEO_EXTENSIONS_CSV`: allowed video extensions

## API

### Health check

`GET /health`

Response:

```json
{
  "status": "ok"
}
```

### Detect sheep in video

`POST /api/v1/videos/detect`

Multipart form fields:

- `file`: required video file
- `frame_interval`: optional positive integer. If omitted, the API uses `DEFAULT_FRAME_INTERVAL`.

Example using `curl`:

```bash
curl -X POST "http://localhost:8000/api/v1/videos/detect" \
  -F "file=@sample.mp4" \
  -F "frame_interval=10"
```

Example response:

```json
{
  "video_name": "sample.mp4",
  "duration_seconds": 12.4,
  "frame_interval": 10,
  "metadata": {
    "fps": 30.0,
    "frame_count": 372,
    "width": 1280,
    "height": 720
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
            "y2": 240
          }
        }
      ]
    }
  ],
  "summary": {
    "frames_processed": 32,
    "total_detections": 57
  }
}
```

## Error handling

The API returns structured errors for:

- unsupported file extensions
- missing filenames
- oversized uploads
- invalid videos that OpenCV cannot open
- internal processing failures

## Temporary file handling

Uploaded videos are written into a temporary directory for processing and automatically deleted after the request finishes, whether processing succeeds or fails.

## Tests

Run the basic test suite with:

```bash
pytest
```

The included tests cover:

- health endpoint
- detect endpoint response shape
- unsupported file handling
- use-case delegation

## Local annotated-video processing

To process the bundled sample video and render bounding boxes into a new video:

```bash
python scripts/process_local_video.py
```

Default outputs:

- annotated video: `artifacts/ganadotech_annotated.mp4`
- JSON report: `artifacts/ganadotech_detections.json`

You can override the inputs or sampling interval:

```bash
python scripts/process_local_video.py \
  --input src/infrastructure/video/ganadotech.mp4 \
  --output-video artifacts/custom_annotated.mp4 \
  --output-json artifacts/custom_detections.json \
  --frame-interval 1
```

## Docker

Build the image:

```bash
docker build -t ganadotech-video-analyzer-api-be .
```

Run the container:

```bash
docker run --rm -p 8000:8000 ganadotech-video-analyzer-api-be
```
