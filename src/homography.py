import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
from src.table_config import TableCorner
import src.table_config as config

class PoolTableHomography:
    def __init__(self, table_width: float = 100.0, table_height: float = 50.0, units: str = "inches"):
        self.table_width = table_width
        self.table_height = table_height
        self.units = units
        self.homography_matrix = None
        self.inverse_homography_matrix = None
        
        self.real_world_corners = np.array([
            [0, 0],
            [table_width, 0],
            [table_width, table_height],
            [0, table_height]
        ], dtype=np.float32)
    
    def compute_homography(self, image_corners: Dict[TableCorner, Tuple[float, float]]) -> np.ndarray:
        if len(image_corners) != 4:
            raise ValueError(f"Need exactly 4 corners. Got {len(image_corners)}")

        print(f"Table width: {self.table_width} {self.units}")
        print(f"Table height: {self.table_height} {self.units}")

        corner_order = config.get_corner_order()
        sorted_image_corners = np.array([image_corners[corner] for corner in corner_order], dtype=np.float32)
        self._original_image_corners = sorted_image_corners

        self.homography_matrix = cv2.getPerspectiveTransform(
            sorted_image_corners,
            self.real_world_corners
        )

        self.inverse_homography_matrix = cv2.getPerspectiveTransform(
            self.real_world_corners,
            sorted_image_corners
        )

        return self.homography_matrix
    
    def image_to_table_coordinates(self, image_point: Tuple[float, float]) -> Tuple[float, float]:
        if self.homography_matrix is None:
            raise ValueError("Homography matrix not computed. Call compute_homography() first.")
        
        point = np.array([[image_point]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(point, self.homography_matrix)
        
        return (float(transformed[0][0][0]), float(transformed[0][0][1]))
    
    def table_to_image_coordinates(self, table_point: Tuple[float, float]) -> Tuple[float, float]:
        if self.inverse_homography_matrix is None:
            raise ValueError("Inverse homography matrix not computed. Call compute_homography() first.")
        
        point = np.array([[table_point]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(point, self.inverse_homography_matrix)
        
        return (float(transformed[0][0][0]), float(transformed[0][0][1]))
    
    def warp_image_to_top_down(self, image: np.ndarray, output_width: Optional[int] = None,
                                output_height: Optional[int] = None) -> np.ndarray:
        if not hasattr(self, '_original_image_corners'):
            raise ValueError("Homography matrix not computed. Call compute_homography() first.")

        if output_width is None:
            output_width = int(self.table_width * 10)
        if output_height is None:
            output_height = int(self.table_height * 10)

        scale_x = output_width / self.table_width
        scale_y = output_height / self.table_height

        scaled_corners = np.array([
            [0, 0],
            [output_width, 0],
            [output_width, output_height],
            [0, output_height]
        ], dtype=np.float32)

        transform_matrix = cv2.getPerspectiveTransform(
            self._original_image_corners,
            scaled_corners
        )

        warped = cv2.warpPerspective(
            image,
            transform_matrix,
            (output_width, output_height)
        )

        return warped
    
    def batch_image_to_table(self, image_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        if self.homography_matrix is None:
            raise ValueError("Homography matrix not computed. Call compute_homography() first.")
        
        points = np.array([image_points], dtype=np.float32)
        transformed = cv2.perspectiveTransform(points, self.homography_matrix)
        
        return [(float(p[0]), float(p[1])) for p in transformed[0]]
    
    def batch_table_to_image(self, table_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        if self.inverse_homography_matrix is None:
            raise ValueError("Inverse homography matrix not computed. Call compute_homography() first.")
        
        points = np.array([table_points], dtype=np.float32)
        transformed = cv2.perspectiveTransform(points, self.inverse_homography_matrix)
        
        return [(float(p[0]), float(p[1])) for p in transformed[0]]
    
    def get_table_dimensions(self) -> Tuple[float, float, str]:
        return (self.table_width, self.table_height, self.units)
    
    def print_homography_info(self) -> None:
        print("\n" + "="*50)
        print("POOL TABLE HOMOGRAPHY")
        print("="*50)
        print(f"Table Dimensions: {self.table_width} × {self.table_height} {self.units}")
        print(f"\nReal-world corners:")
        for i, corner in enumerate(self.real_world_corners):
            print(f"  Corner {i+1}: ({corner[0]:.2f}, {corner[1]:.2f})")
        
        if self.homography_matrix is not None:
            print(f"\nHomography Matrix:")
            print(self.homography_matrix)
        else:
            print(f"\nHomography Matrix: Not computed yet")
        
        print("="*50 + "\n")


def create_homography(image_corners: List[Tuple[float, float]], 
                     table_width: float = 100.0, 
                     table_height: float = 50.0,
                     units: str = "inches") -> PoolTableHomography:
    homography = PoolTableHomography(table_width, table_height, units)
    homography.compute_homography(image_corners)
    return homography


if __name__ == "__main__":
    print("Pool Table Homography")
    print("This module computes homography for perspective transformation")
    print("\nUsage:")
    print("  from src.homography import PoolTableHomography")
    print("  homography = PoolTableHomography(table_width=100, table_height=50)")
    print("  homography.compute_homography(image_corners)")
    print("  table_coords = homography.image_to_table_coordinates((x, y))")

