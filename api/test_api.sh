#!/bin/bash

echo "=========================================="
echo "Pool Table Coordinate API - Test Script"
echo "=========================================="

API_URL="http://localhost:8000"
IMAGE_PATH="input_images/img.png"

echo ""
echo "1. Testing Health Check..."
echo "=========================================="
curl -X GET "$API_URL/" | jq .

echo ""
echo ""
echo "2. Testing Simple Coordinate Conversion..."
echo "=========================================="
curl -X POST "$API_URL/convert-coordinates" \
  -F "image=@$IMAGE_PATH" \
  -F "cue_ball_x=1803" \
  -F "cue_ball_y=2127" \
  -F "object_ball_x=1500" \
  -F "object_ball_y=1800" \
  -F "table_width=100" \
  -F "table_height=50" \
  -F "unit=inches" | jq .

echo ""
echo ""
echo "3. Testing Detailed Conversion..."
echo "=========================================="
curl -X POST "$API_URL/convert-coordinates-detailed" \
  -F "image=@$IMAGE_PATH" \
  -F "cue_ball_x=1803" \
  -F "cue_ball_y=2127" \
  -F "object_ball_x=1500" \
  -F "object_ball_y=1800" | jq .

echo ""
echo ""
echo "4. Testing Batch Conversion..."
echo "=========================================="
COORDS='[{"x": 1803, "y": 2127}, {"x": 1500, "y": 1800}, {"x": 2000, "y": 2000}]'
curl -X POST "$API_URL/batch-convert-coordinates" \
  -F "image=@$IMAGE_PATH" \
  -F "coordinates_json=$COORDS" | jq .

echo ""
echo ""
echo "=========================================="
echo "All tests completed!"
echo "=========================================="

