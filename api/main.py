from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from typing import Optional
import json

from api.models import (
    ConvertCoordinatesRequest,
    ConvertCoordinatesResponse,
    DetailedConvertResponse,
    HealthResponse,
    BatchCoordinateRequest,
    BatchCoordinateResponse,
    ImageCoordinate
)
from api.services import PoolTableCoordinateService

app = FastAPI(
    title="Pool Table Coordinate Conversion API",
    description="Convert pixel coordinates to real-world pool table coordinates using ArUco markers",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = PoolTableCoordinateService()


@app.get("/", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        opencv_version=cv2.__version__
    )


@app.post("/convert-coordinates", response_model=ConvertCoordinatesResponse)
async def convert_coordinates(
    image: UploadFile = File(..., description="Pool table image with ArUco markers"),
    cue_ball_x: float = Form(..., description="Cue ball X coordinate in pixels"),
    cue_ball_y: float = Form(..., description="Cue ball Y coordinate in pixels"),
    object_ball_x: float = Form(..., description="Object ball X coordinate in pixels"),
    object_ball_y: float = Form(..., description="Object ball Y coordinate in pixels"),
    table_width: Optional[float] = Form(100.0, description="Table width (default: 100 inches)"),
    table_height: Optional[float] = Form(50.0, description="Table height (default: 50 inches)"),
    unit: Optional[str] = Form("inches", description="Unit of measurement")
):
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        cue_ball_pixel = ImageCoordinate(x=cue_ball_x, y=cue_ball_y)
        object_ball_pixel = ImageCoordinate(x=object_ball_x, y=object_ball_y)
        
        result = service.process_image_and_convert_coordinates(
            image=img,
            cue_ball_pixel=cue_ball_pixel,
            object_ball_pixel=object_ball_pixel,
            table_width=table_width,
            table_height=table_height,
            unit=unit,
            include_metadata=False
        )
        
        return ConvertCoordinatesResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/convert-coordinates-detailed", response_model=DetailedConvertResponse)
async def convert_coordinates_detailed(
    image: UploadFile = File(...),
    cue_ball_x: float = Form(...),
    cue_ball_y: float = Form(...),
    object_ball_x: float = Form(...),
    object_ball_y: float = Form(...),
    table_width: Optional[float] = Form(100.0),
    table_height: Optional[float] = Form(50.0),
    unit: Optional[str] = Form("inches")
):
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        cue_ball_pixel = ImageCoordinate(x=cue_ball_x, y=cue_ball_y)
        object_ball_pixel = ImageCoordinate(x=object_ball_x, y=object_ball_y)
        
        result = service.process_image_and_convert_coordinates(
            image=img,
            cue_ball_pixel=cue_ball_pixel,
            object_ball_pixel=object_ball_pixel,
            table_width=table_width,
            table_height=table_height,
            unit=unit,
            include_metadata=True
        )
        
        return DetailedConvertResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batch-convert-coordinates", response_model=BatchCoordinateResponse)
async def batch_convert_coordinates(
    image: UploadFile = File(...),
    coordinates_json: str = Form(..., description="JSON array of coordinates [{x, y}, ...]"),
    table_width: Optional[float] = Form(100.0),
    table_height: Optional[float] = Form(50.0),
    unit: Optional[str] = Form("inches")
):
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        coordinates_data = json.loads(coordinates_json)
        coordinates = [ImageCoordinate(**coord) for coord in coordinates_data]
        
        result = service.batch_convert_coordinates(
            image=img,
            coordinates=coordinates,
            table_width=table_width,
            table_height=table_height,
            unit=unit
        )
        
        return BatchCoordinateResponse(**result)
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in coordinates_json")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

