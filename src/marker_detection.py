import json
import os
from typing import Dict, Tuple, Optional, List

import cv2
import numpy as np

from src.corner_intersections import calculate_pool_table_corners
from src.inner_corners import find_marker_inner_corners
from src.table_config import TableCorner
import src.table_config as config

# MARKER_DICT = cv2.aruco.DICT_4X4_50
MARKER_DICT = cv2.aruco.DICT_APRILTAG_16H5

class MarkerDetector:
    def __init__(self, use_robust_params: bool = True):
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(MARKER_DICT)
        self.aruco_params = cv2.aruco.DetectorParameters()

        if use_robust_params:
            self.aruco_params.adaptiveThreshWinSizeMin = 3
            self.aruco_params.adaptiveThreshWinSizeMax = 23
            self.aruco_params.adaptiveThreshWinSizeStep = 10
            self.aruco_params.adaptiveThreshConstant = 7
            self.aruco_params.minMarkerPerimeterRate = 0.03
            self.aruco_params.maxMarkerPerimeterRate = 4.0
            self.aruco_params.polygonalApproxAccuracyRate = 0.03
            self.aruco_params.minCornerDistanceRate = 0.05
            self.aruco_params.minDistanceToBorder = 3
            self.aruco_params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
            self.aruco_params.cornerRefinementWinSize = 5
            self.aruco_params.cornerRefinementMaxIterations = 30
            self.aruco_params.cornerRefinementMinAccuracy = 0.1
            self.aruco_params.detectInvertedMarker = False

        self.detector = cv2.aruco.ArucoDetector(self.aruco_dict, self.aruco_params)

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        cv2.imwrite("detection_debug/gray.jpg", gray)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        cv2.imwrite("detection_debug/enhanced.jpg", enhanced)

        return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)

    def detect_markers(self, image: np.ndarray, preprocess: bool = True) -> Tuple[Dict[int, np.ndarray], np.ndarray]:
        detection_image = self.preprocess_image(image) if preprocess else image

        corners, ids, rejected = self.detector.detectMarkers(detection_image)

        marker_dict = {}
        if ids is not None:
            for i, marker_id in enumerate(ids.flatten()):
                marker_dict[int(marker_id)] = corners[i][0]

        return marker_dict, rejected
    
    def get_marker_centers(self, marker_dict: Dict[int, np.ndarray]) -> Dict[int, Tuple[float, float]]:
        centers = {}
        for marker_id, corners in marker_dict.items():
            center_x = np.mean(corners[:, 0])
            center_y = np.mean(corners[:, 1])
            centers[marker_id] = (center_x, center_y)
        return centers

    def draw_table_boundary(self, image: np.ndarray, corners: Dict[TableCorner, Tuple[float, float]]) -> np.ndarray:
        output_image = image.copy()

        if len(corners) != 4:
            print(f"Warning: Need exactly 4 corner points. Got {len(corners)}. Cannot draw complete boundary.")
            return output_image

        corner_order = config.get_corner_order()
        corners_int = [tuple(map(int, corners[corner])) for corner in corner_order]

        for i in range(4):
            pt1 = corners_int[i]
            pt2 = corners_int[(i + 1) % 4]
            cv2.line(output_image, pt1, pt2, (0, 0, 0), 3)

        return output_image
    
    def highlight_markers(self, image: np.ndarray, marker_dict: Dict[int, np.ndarray]) -> np.ndarray:
        output_image = image.copy()
        
        for marker_id, corners in marker_dict.items():
            corners_int = corners.astype(int)
            cv2.polylines(output_image, [corners_int], True, (0, 255, 0), 2)
            
            center = tuple(map(int, self.get_marker_centers({marker_id: corners})[marker_id]))
            cv2.circle(output_image, center, 5, (0, 0, 255), -1)
            
            text_pos = (corners_int[0][0], corners_int[0][1] - 10)
            cv2.putText(output_image, f"ID:{marker_id}", text_pos, 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        return output_image
    
    def process_image(self, image: np.ndarray,
                     draw_boundary: bool = True,
                     highlight: bool = True) -> Tuple[np.ndarray, Dict[int, np.ndarray]]:
        marker_dict, rejected = self.detect_markers(image)

        output_image = image.copy()


        if draw_boundary:
            required_markers = config.get_total_markers()

            if len(marker_dict) >= required_markers:
                edge_centers_list = find_marker_inner_corners(marker_dict)
                corners = calculate_pool_table_corners(edge_centers_list)

                output_image = self.draw_table_boundary(output_image, corners)
            else:
                print(f"Warning: Only {len(marker_dict)} markers detected. Need all {required_markers} markers to draw boundary.")

        if highlight:
            output_image = self.highlight_markers(output_image, marker_dict)

        return output_image, marker_dict


def process_image(image: np.ndarray, output_path: Optional[str] = None) -> np.ndarray:

    detector = MarkerDetector()
    processed_image, marker_dict = detector.process_image(image, draw_boundary=False)

    print(f"Detected {len(marker_dict)} markers: {sorted(marker_dict.keys())}")

    required_markers = config.get_total_markers()
    if len(marker_dict) < required_markers:
        all_expected_markers = set()
        for markers in config.get_all_rails().values():
            all_expected_markers.update(markers)
        missing = all_expected_markers - set(marker_dict.keys())
        print(f"Missing markers: {sorted(missing)}")

    if output_path:
        cv2.imwrite(output_path, processed_image)
        print(f"Saved processed image to {output_path}")

    return processed_image


if __name__ == "__main__":
    output_path = "output_detected.jpg"

    image_path = "/Users/psarthak/personal/projects/pool-image-processing/input_images/input.jpg"
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")

    processed_image = process_image(image, output_path)
    
    cv2.imshow("Detected Markers and Table Boundary", processed_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

