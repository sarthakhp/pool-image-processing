from pydantic import BaseModel, Field
from typing import Optional, List, Tuple
from enum import Enum


class CoordinateUnit(str, Enum):
    INCHES = "inches"
    CENTIMETERS = "centimeters"
    MILLIMETERS = "millimeters"


class ImageCoordinate(BaseModel):
    x: float = Field(..., description="X coordinate in image pixels")
    y: float = Field(..., description="Y coordinate in image pixels")
    
    class Config:
        json_schema_extra = {
            "example": {
                "x": 1803.5,
                "y": 2127.3
            }
        }


class TableCoordinate(BaseModel):
    x: float = Field(..., description="X coordinate on table")
    y: float = Field(..., description="Y coordinate on table")
    unit: str = Field(..., description="Unit of measurement")
    
    class Config:
        json_schema_extra = {
            "example": {
                "x": 45.2,
                "y": 23.8,
                "unit": "inches"
            }
        }


class ConvertCoordinatesRequest(BaseModel):
    cue_ball_pixel: ImageCoordinate = Field(..., description="Cue ball position in image pixels")
    object_ball_pixel: ImageCoordinate = Field(..., description="Object ball position in image pixels")
    table_width: Optional[float] = Field(100.0, description="Pool table width (default: 100 inches for 9-foot table)")
    table_height: Optional[float] = Field(50.0, description="Pool table height (default: 50 inches for 9-foot table)")
    unit: Optional[CoordinateUnit] = Field(CoordinateUnit.INCHES, description="Unit of measurement for table dimensions")


class ConvertCoordinatesResponse(BaseModel):
    success: bool
    cue_ball_table: Optional[TableCoordinate] = None
    object_ball_table: Optional[TableCoordinate] = None
    error: Optional[str] = None
    debug_info: Optional[dict] = None


class MarkerDetectionInfo(BaseModel):
    markers_detected: int
    markers_required: int
    marker_ids: List[int]


class ProcessingMetadata(BaseModel):
    image_width: int
    image_height: int
    markers_info: MarkerDetectionInfo
    table_corners_pixel: dict
    processing_time_ms: float


class DetailedConvertResponse(BaseModel):
    success: bool
    cue_ball_table: Optional[TableCoordinate] = None
    object_ball_table: Optional[TableCoordinate] = None
    metadata: Optional[ProcessingMetadata] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    opencv_version: str


class BatchCoordinateRequest(BaseModel):
    coordinates: List[ImageCoordinate] = Field(..., description="List of pixel coordinates to convert")
    table_width: Optional[float] = Field(100.0)
    table_height: Optional[float] = Field(50.0)
    unit: Optional[CoordinateUnit] = Field(CoordinateUnit.INCHES)


class BatchCoordinateResponse(BaseModel):
    success: bool
    table_coordinates: Optional[List[TableCoordinate]] = None
    error: Optional[str] = None

