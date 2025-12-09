# Pool Table Image Processor - Context

## Goal
Detect cue ball position (X,Y coordinates) from mobile phone photos of an 8-ball pool table taken at normal angles (not top-down).

## Approach
Use **ArUco markers** (not QR codes) placed around table edges for:
- Perspective correction via homography
- Coordinate mapping from image space to real table coordinates

## Pipeline
1. **Capture Image** (angled view)
2. **Detect ArUco Markers** (8 markers around table)
3. **Compute Homography** (perspective transform)
4. **Detect Cue Ball** (white circle detection)
5. **Map to Table Coordinates** (return X,Y)

## Marker Configuration
- Dictionary: `DICT_4X4_50`
- 8 markers (IDs 0-7) placed around table edges
- Layout:
```
Place markers around the pool table edges:
       [0]           [1]
     []──────────────────[]
  [7]│                   │[2]
     │    POOL TABLE     │
     │                   │
     []                  []
     │                   │
     │                   │
  [6]│                   │[3]
     []──────────────────[]
       [5]           [4]
2 Markers at each edge of the table
```

## Project Structure
```
server/
├── markers/
│   └── generate_markers.py  (TODO)
├── src/
│   ├── marker_detection.py  (TODO)
│   ├── perspective.py       (TODO)
│   ├── ball_detection.py    (TODO)
│   └── config.py            (TODO)
├── requirements.txt         ✅ Complete
└── image_processor.py       (TODO - main orchestrator)
```

## Dependencies
- opencv-python >= 4.8.0
- opencv-contrib-python >= 4.8.0 (for ArUco)
- numpy >= 1.24.0

