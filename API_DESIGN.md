# Pool Table Coordinate Conversion API - Design Document

## 1. Design Philosophy

### Core Principles
1. **Simplicity First**: Primary endpoint should be dead simple for clients
2. **Flexibility**: Advanced endpoints for power users
3. **Performance**: Efficient processing with minimal overhead
4. **Robustness**: Comprehensive error handling and validation
5. **Observability**: Detailed metadata for debugging

---

## 2. Architecture Design

### 2.1 Layered Architecture

```
┌─────────────────────────────────────────────────────┐
│                  API Layer (FastAPI)                │
│  - Request validation (Pydantic)                    │
│  - File upload handling                             │
│  - Response formatting                              │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│              Service Layer (Business Logic)         │
│  - Coordinate conversion orchestration              │
│  - Error handling and recovery                      │
│  - Metadata collection                              │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│           Core Processing Layer (Existing)          │
│  - MarkerDetector: ArUco marker detection           │
│  - InnerCornerFinder: Marker corner extraction      │
│  - CornerIntersectionCalculator: Table corners      │
│  - PoolTableHomography: Coordinate transformation   │
└─────────────────────────────────────────────────────┘
```

### 2.2 Data Flow

```
Client Request
    ↓
[1] Image Upload (multipart/form-data)
    ↓
[2] Image Decoding (cv2.imdecode)
    ↓
[3] Marker Detection (MarkerDetector)
    ↓
[4] Corner Calculation (find_marker_inner_corners)
    ↓
[5] Homography Computation (PoolTableHomography)
    ↓
[6] Coordinate Transformation (image_to_table_coordinates)
    ↓
[7] Response Formatting (Pydantic models)
    ↓
JSON Response
```

---

## 3. API Endpoint Design

### 3.1 Endpoint Strategy

**Three-Tier Approach:**

1. **Simple Endpoint** (`/convert-coordinates`)
   - For 90% of use cases
   - Minimal response
   - Fast and efficient

2. **Detailed Endpoint** (`/convert-coordinates-detailed`)
   - For debugging and monitoring
   - Includes processing metadata
   - Performance metrics

3. **Batch Endpoint** (`/batch-convert-coordinates`)
   - For multiple coordinates
   - Single homography computation
   - Optimized for throughput

### 3.2 Why Form Data Instead of JSON?

**Decision: Use `multipart/form-data`**

**Pros:**
- ✅ Native file upload support
- ✅ Works with standard HTML forms
- ✅ Easy to test with curl/Postman
- ✅ Widely supported by HTTP clients

**Cons:**
- ❌ Slightly more verbose than JSON
- ❌ Requires form parsing

**Alternative Considered: JSON with Base64**
- ❌ Large payload size (33% overhead)
- ❌ Memory inefficient
- ❌ Slower encoding/decoding

---

## 4. Data Models

### 4.1 Request Models

```python
class ImageCoordinate(BaseModel):
    x: float  # Pixel X coordinate
    y: float  # Pixel Y coordinate

class ConvertCoordinatesRequest(BaseModel):
    cue_ball_pixel: ImageCoordinate
    object_ball_pixel: ImageCoordinate
    table_width: Optional[float] = 100.0
    table_height: Optional[float] = 50.0
    unit: Optional[CoordinateUnit] = "inches"
```

### 4.2 Response Models

```python
class TableCoordinate(BaseModel):
    x: float  # Table X coordinate
    y: float  # Table Y coordinate
    unit: str  # Unit of measurement

class ConvertCoordinatesResponse(BaseModel):
    success: bool
    cue_ball_table: Optional[TableCoordinate]
    object_ball_table: Optional[TableCoordinate]
    error: Optional[str]
```

---

## 5. Error Handling Strategy

### 5.1 Error Categories

1. **Client Errors (4xx)**
   - Invalid image format
   - Missing required fields
   - Invalid JSON

2. **Processing Errors (200 with success=false)**
   - Insufficient markers detected
   - Homography computation failed
   - Invalid coordinates

3. **Server Errors (5xx)**
   - Unexpected exceptions
   - System failures

### 5.2 Error Response Format

```json
{
  "success": false,
  "cue_ball_table": null,
  "object_ball_table": null,
  "error": "Insufficient markers detected. Found 3, need at least 4."
}
```

---

## 6. Performance Considerations

### 6.1 Optimization Strategies

1. **Single Homography Computation**
   - Compute once, use for both coordinates
   - Batch endpoint reuses homography

2. **Efficient Image Handling**
   - Direct numpy array from upload
   - No intermediate file writes

3. **Lazy Metadata Collection**
   - Only compute metadata when requested
   - Reduces overhead for simple endpoint

### 6.2 Expected Performance

- **Marker Detection**: ~50-100ms
- **Homography Computation**: ~5-10ms
- **Coordinate Transformation**: <1ms per point
- **Total**: ~60-120ms per request

---

## 7. Security Considerations

### 7.1 Input Validation

1. **Image Validation**
   - File size limits (configurable)
   - Image format validation
   - Dimension limits

2. **Coordinate Validation**
   - Range checks (within image bounds)
   - Type validation (Pydantic)

### 7.2 CORS Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Production Recommendation:**
- Restrict `allow_origins` to specific domains
- Use environment variables for configuration

---

## 8. Deployment Considerations

### 8.1 Production Deployment

```bash
# Using Gunicorn with Uvicorn workers
gunicorn api.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

### 8.2 Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install -r requirements-api.txt
COPY . .
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 8.3 Environment Variables

```bash
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
MAX_IMAGE_SIZE_MB=10
CORS_ORIGINS=https://example.com,https://app.example.com
```

---

## 9. Testing Strategy

### 9.1 Unit Tests
- Test each service method independently
- Mock image processing components
- Validate error handling

### 9.2 Integration Tests
- Test full API endpoints
- Use real test images
- Validate response formats

### 9.3 Load Tests
- Concurrent request handling
- Memory usage under load
- Response time percentiles

---

## 10. Future Enhancements

### 10.1 Potential Features

1. **WebSocket Support**
   - Real-time coordinate streaming
   - Live video processing

2. **Caching Layer**
   - Cache homography for same image
   - Redis-based session storage

3. **Async Processing**
   - Background job queue
   - Webhook callbacks

4. **Advanced Analytics**
   - Shot trajectory calculation
   - Ball collision prediction

5. **Multi-Table Support**
   - Different table sizes
   - Custom marker configurations

---

## 11. Design Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Framework** | FastAPI | Modern, fast, auto-docs, type hints |
| **Upload Format** | multipart/form-data | Native file support, widely compatible |
| **Response Format** | JSON | Standard, easy to parse |
| **Error Strategy** | Graceful degradation | Return success=false instead of 500 |
| **Endpoint Design** | Three-tier | Simple, detailed, batch for flexibility |
| **Validation** | Pydantic | Type safety, auto-validation |
| **Architecture** | Layered | Separation of concerns, testability |


