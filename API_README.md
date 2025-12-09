# Pool Table Coordinate Conversion API

Convert pixel coordinates from pool table images to real-world table coordinates using ArUco markers and homography transformation.

## 🚀 Quick Start

### Option 1: Run Locally

```bash
# Install dependencies
pip install -r requirements-api.txt

# Start server
python run_api.py
```

Server runs at: `http://localhost:8000`

### Option 2: Run with Docker

```bash
# Build and run
docker-compose up --build

# Or using Docker directly
docker build -t pool-api .
docker run -p 8000:8000 pool-api
```

### Option 3: Production Deployment

```bash
# Using Gunicorn
gunicorn api.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

---

## 📖 API Documentation

### Interactive Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Endpoints

#### 1. Convert Coordinates (Simple)
```bash
POST /convert-coordinates
```

**Example:**
```bash
curl -X POST "http://localhost:8000/convert-coordinates" \
  -F "image=@pool_table.jpg" \
  -F "cue_ball_x=1803" \
  -F "cue_ball_y=2127" \
  -F "object_ball_x=1500" \
  -F "object_ball_y=1800"
```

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

#### 2. Convert Coordinates (Detailed)
```bash
POST /convert-coordinates-detailed
```

Includes processing metadata (markers detected, processing time, table corners).

#### 3. Batch Convert
```bash
POST /batch-convert-coordinates
```

Convert multiple coordinates in one request.

---

## 🐍 Python Client Example

```python
import requests

url = "http://localhost:8000/convert-coordinates"

with open("pool_table.jpg", 'rb') as f:
    files = {'image': f}
    data = {
        'cue_ball_x': 1803,
        'cue_ball_y': 2127,
        'object_ball_x': 1500,
        'object_ball_y': 1800,
        'table_width': 100,
        'table_height': 50,
        'unit': 'inches'
    }
    
    response = requests.post(url, files=files, data=data)
    result = response.json()
    
    if result['success']:
        print(f"Cue ball: {result['cue_ball_table']}")
        print(f"Object ball: {result['object_ball_table']}")
    else:
        print(f"Error: {result['error']}")
```

See `api/example_client.py` for more examples.

---

## 🧪 Testing

### Run Test Script
```bash
# Make executable
chmod +x api/test_api.sh

# Run tests
./api/test_api.sh
```

### Manual Testing
```bash
# Health check
curl http://localhost:8000/

# Convert coordinates
curl -X POST "http://localhost:8000/convert-coordinates" \
  -F "image=@input_images/img.png" \
  -F "cue_ball_x=1803" \
  -F "cue_ball_y=2127" \
  -F "object_ball_x=1500" \
  -F "object_ball_y=1800"
```

---

## 📋 Requirements

- Python 3.11+
- OpenCV 4.9+
- FastAPI 0.109+
- ArUco markers on pool table (8 markers, IDs 0-7)

---

## 🏗️ Architecture

```
Client → FastAPI → Service Layer → Core Processing
                                    ├─ Marker Detection
                                    ├─ Corner Calculation
                                    ├─ Homography Computation
                                    └─ Coordinate Transformation
```

See `API_DESIGN.md` for detailed architecture documentation.

---

## 🔧 Configuration

### Table Dimensions
Default: 9-foot table (100" × 50")

Override per request:
```bash
-F "table_width=112" \
-F "table_height=56" \
-F "unit=inches"
```

### Supported Units
- `inches` (default)
- `centimeters`
- `millimeters`

---

## ⚠️ Error Handling

### Common Errors

**Insufficient Markers**
```json
{
  "success": false,
  "error": "Insufficient markers detected. Found 3, need at least 4."
}
```

**Invalid Image**
```json
{
  "detail": "Invalid image file"
}
```

---

## 📊 Performance

- **Marker Detection**: ~50-100ms
- **Coordinate Transformation**: <1ms per point
- **Total Processing**: ~60-120ms per request

---

## 🔒 Security

### Production Recommendations

1. **Configure CORS**
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

2. **Add Rate Limiting**
   ```bash
   pip install slowapi
   ```

3. **Set File Size Limits**
   ```python
   max_upload_size = 10 * 1024 * 1024  # 10MB
   ```

4. **Use HTTPS**
   ```bash
   uvicorn api.main:app --ssl-keyfile=key.pem --ssl-certfile=cert.pem
   ```

---

## 📚 Documentation Files

- `API_DOCUMENTATION.md` - Complete API reference
- `API_DESIGN.md` - Architecture and design decisions
- `api/example_client.py` - Python client examples
- `api/test_api.sh` - Test script

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests
4. Submit pull request

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🆘 Support

For issues or questions:
1. Check `API_DOCUMENTATION.md`
2. Review `API_DESIGN.md`
3. Run test script: `./api/test_api.sh`
4. Open an issue on GitHub

