# Pool Table Coordinate Conversion API

## Overview

This FastAPI-based service converts pixel coordinates from pool table images to real-world table coordinates using ArUco marker detection and homography transformation.

## Architecture

```
Client Upload Image + Coordinates
         ↓
    FastAPI Server
         ↓
    ┌─────────────────────────────────┐
    │ 1. Detect ArUco Markers         │
    │ 2. Find Marker Inner Corners    │
    │ 3. Calculate Table Corners      │
    │ 4. Compute Homography Matrix    │
    │ 5. Transform Pixel → Table      │
    └─────────────────────────────────┘
         ↓
    Return Table Coordinates
```

## API Endpoints

### 1. Health Check
**GET** `/`

Check API health and version.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "opencv_version": "4.9.0"
}
```

---

### 2. Convert Coordinates (Simple)
**POST** `/convert-coordinates`

Convert two pixel coordinates to table coordinates.

**Request (multipart/form-data):**
- `image` (file): Pool table image with ArUco markers
- `cue_ball_x` (float): Cue ball X coordinate in pixels
- `cue_ball_y` (float): Cue ball Y coordinate in pixels
- `object_ball_x` (float): Object ball X coordinate in pixels
- `object_ball_y` (float): Object ball Y coordinate in pixels
- `table_width` (float, optional): Table width (default: 100.0)
- `table_height` (float, optional): Table height (default: 50.0)
- `unit` (string, optional): Unit of measurement (default: "inches")

**Response:**
```json
{
  "success": true,
  "cue_ball_table": {
    "x": 45.23,
    "y": 23.87,
    "unit": "inches"
  },
  "object_ball_table": {
    "x": 32.15,
    "y": 18.42,
    "unit": "inches"
  },
  "error": null
}
```

**Error Response:**
```json
{
  "success": false,
  "cue_ball_table": null,
  "object_ball_table": null,
  "error": "Insufficient markers detected. Found 3, need at least 4."
}
```

---

### 3. Convert Coordinates (Detailed)
**POST** `/convert-coordinates-detailed`

Same as above but includes processing metadata.

**Additional Response Fields:**
```json
{
  "success": true,
  "cue_ball_table": {...},
  "object_ball_table": {...},
  "metadata": {
    "image_width": 3024,
    "image_height": 4032,
    "markers_info": {
      "markers_detected": 8,
      "markers_required": 8,
      "marker_ids": [0, 1, 2, 3, 4, 5, 6, 7]
    },
    "table_corners_pixel": {
      "HEAD_RIGHT": {"x": 1234.5, "y": 567.8},
      "RIGHT_FOOT": {"x": 2345.6, "y": 678.9},
      "FOOT_LEFT": {"x": 3456.7, "y": 1789.0},
      "LEFT_HEAD": {"x": 4567.8, "y": 2890.1}
    },
    "processing_time_ms": 123.45
  },
  "error": null
}
```

---

### 4. Batch Convert Coordinates
**POST** `/batch-convert-coordinates`

Convert multiple pixel coordinates in a single request.

**Request (multipart/form-data):**
- `image` (file): Pool table image
- `coordinates_json` (string): JSON array of coordinates
- `table_width` (float, optional)
- `table_height` (float, optional)
- `unit` (string, optional)

**Example coordinates_json:**
```json
[
  {"x": 1803, "y": 2127},
  {"x": 1500, "y": 1800},
  {"x": 2000, "y": 2000}
]
```

**Response:**
```json
{
  "success": true,
  "table_coordinates": [
    {"x": 45.23, "y": 23.87, "unit": "inches"},
    {"x": 32.15, "y": 18.42, "unit": "inches"},
    {"x": 55.67, "y": 28.91, "unit": "inches"}
  ],
  "error": null
}
```

---

## Running the Server

### Installation
```bash
pip install -r requirements-api.txt
```

### Start Server
```bash
python run_api.py
```

Server will start at: `http://localhost:8000`

### Interactive API Docs
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Client Examples

See `api/example_client.py` for complete examples.

### Python Example
```python
import requests

url = "http://localhost:8000/convert-coordinates"

with open("pool_table.jpg", 'rb') as f:
    files = {'image': f}
    data = {
        'cue_ball_x': 1803,
        'cue_ball_y': 2127,
        'object_ball_x': 1500,
        'object_ball_y': 1800
    }
    response = requests.post(url, files=files, data=data)

result = response.json()
print(f"Cue ball: {result['cue_ball_table']}")
print(f"Object ball: {result['object_ball_table']}")
```


