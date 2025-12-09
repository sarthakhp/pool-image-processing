import cv2
import numpy as np
from typing import Dict, Tuple, Optional, List
import time

from src.marker_detection import MarkerDetector
from src.inner_corners import find_marker_inner_corners
from src.corner_intersections import calculate_pool_table_corners
from src.homography import PoolTableHomography
from src.table_config import TableCorner
from api.models import (
    ImageCoordinate, TableCoordinate, MarkerDetectionInfo,
    ProcessingMetadata, CoordinateUnit
)


class PoolTableCoordinateService:
    def __init__(self):
        self.marker_detector = MarkerDetector(use_robust_params=True)
    
    def process_image_and_convert_coordinates(
        self,
        image: np.ndarray,
        cue_ball_pixel: ImageCoordinate,
        object_ball_pixel: ImageCoordinate,
        table_width: float = 100.0,
        table_height: float = 50.0,
        unit: str = "inches",
        include_metadata: bool = False
    ) -> Dict:
        start_time = time.time()
        
        try:
            marker_dict, _ = self.marker_detector.detect_markers(image)
            
            if len(marker_dict) < 4:
                return {
                    "success": False,
                    "error": f"Insufficient markers detected. Found {len(marker_dict)}, need at least 4.",
                    "cue_ball_table": None,
                    "object_ball_table": None
                }
            
            edges = find_marker_inner_corners(marker_dict)
            corners = calculate_pool_table_corners(edges)
            
            homography = PoolTableHomography(
                table_width=table_width,
                table_height=table_height,
                units=unit
            )
            homography.compute_homography(corners)
            top_down_view = homography.warp_image_to_top_down(image, output_width=1000, output_height=500)
            cv2.imwrite("api_top_down_view.jpg", top_down_view)
            
            cue_ball_table = homography.image_to_table_coordinates(
                (cue_ball_pixel.x, cue_ball_pixel.y)
            )
            object_ball_table = homography.image_to_table_coordinates(
                (object_ball_pixel.x, object_ball_pixel.y)
            )
            
            result = {
                "success": True,
                "cue_ball_table": TableCoordinate(
                    x=cue_ball_table[0],
                    y=cue_ball_table[1],
                    unit=unit
                ),
                "object_ball_table": TableCoordinate(
                    x=object_ball_table[0],
                    y=object_ball_table[1],
                    unit=unit
                ),
                "error": None
            }
            
            if include_metadata:
                processing_time = (time.time() - start_time) * 1000
                
                corners_dict = {
                    corner.value: {"x": float(coord[0]), "y": float(coord[1])}
                    for corner, coord in corners.items()
                }
                
                result["metadata"] = ProcessingMetadata(
                    image_width=image.shape[1],
                    image_height=image.shape[0],
                    markers_info=MarkerDetectionInfo(
                        markers_detected=len(marker_dict),
                        markers_required=8,
                        marker_ids=sorted(list(marker_dict.keys()))
                    ),
                    table_corners_pixel=corners_dict,
                    processing_time_ms=processing_time
                )
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Processing error: {str(e)}",
                "cue_ball_table": None,
                "object_ball_table": None
            }
    
    def batch_convert_coordinates(
        self,
        image: np.ndarray,
        coordinates: List[ImageCoordinate],
        table_width: float = 100.0,
        table_height: float = 50.0,
        unit: str = "inches"
    ) -> Dict:
        try:
            marker_dict, _ = self.marker_detector.detect_markers(image)
            
            if len(marker_dict) < 4:
                return {
                    "success": False,
                    "error": f"Insufficient markers detected. Found {len(marker_dict)}, need at least 4.",
                    "table_coordinates": None
                }
            
            edges = find_marker_inner_corners(marker_dict)
            corners = calculate_pool_table_corners(edges)
            
            homography = PoolTableHomography(
                table_width=table_width,
                table_height=table_height,
                units=unit
            )
            homography.compute_homography(corners)
            
            pixel_coords = [(coord.x, coord.y) for coord in coordinates]
            table_coords = homography.batch_image_to_table(pixel_coords)
            
            table_coordinates = [
                TableCoordinate(x=coord[0], y=coord[1], unit=unit)
                for coord in table_coords
            ]
            
            return {
                "success": True,
                "table_coordinates": table_coordinates,
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Processing error: {str(e)}",
                "table_coordinates": None
            }

