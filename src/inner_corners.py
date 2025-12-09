import numpy as np
from typing import Dict, Tuple, List
import src.table_config as config
from src.table_config import RailEdge

class InnerCornerFinder:
    def __init__(self):
        self.rail_markers = config.get_all_rails()
    
    def get_main_center(self, marker_dict: Dict[int, np.ndarray]) -> Tuple[float, float]:
        all_x = []
        all_y = []
        
        for marker_id, corners in marker_dict.items():
            center_x = np.mean(corners[:, 0])
            center_y = np.mean(corners[:, 1])
            all_x.append(center_x)
            all_y.append(center_y)
        
        main_center_x = np.mean(all_x)
        main_center_y = np.mean(all_y)
        
        return (main_center_x, main_center_y)
    
    def get_closest_corner_to_center(self, corners: np.ndarray, center: Tuple[float, float]) -> Tuple[float, float]:
        center_x, center_y = center
        
        min_distance = float('inf')
        closest_corner = None
        
        for corner in corners:
            corner_x, corner_y = corner
            distance = np.sqrt((corner_x - center_x)**2 + (corner_y - center_y)**2)
            
            if distance < min_distance:
                min_distance = distance
                closest_corner = (float(corner_x), float(corner_y))
        
        return closest_corner
    
    def find_inner_corners(self, marker_dict: Dict[int, np.ndarray]) -> Dict[RailEdge, List[Tuple[float, float]]]:
        main_center = self.get_main_center(marker_dict)

        result = {}

        for rail_edge, marker_ids in self.rail_markers.items():
            current_edge = []

            for marker_id in marker_ids:
                if marker_id in marker_dict:
                    corners = marker_dict[marker_id]
                    closest_corner = self.get_closest_corner_to_center(corners, main_center)
                    current_edge.append(closest_corner)

            if len(current_edge) < 2:
                raise ValueError(f"Need at least 2 markers for {rail_edge.value}. Only {len(current_edge)} detected. Missing markers: {[m for m in marker_ids if m not in marker_dict]}")

            result[rail_edge] = current_edge

        return result
    
    def print_inner_corners(self, inner_corners: Dict[RailEdge, List[Tuple[float, float]]],
                           main_center: Tuple[float, float]) -> None:
        print("\n" + "="*50)
        print("INNER CORNERS (Closest to Main Center)")
        print("="*50)

        print(f"\nMain Center Point: ({main_center[0]:.2f}, {main_center[1]:.2f})")

        print("\nRail Inner Corners:")
        for rail_edge, corners in inner_corners.items():
            marker_ids = config.get_rail_markers(rail_edge)
            print(f"\n  {rail_edge.value} (Markers {marker_ids}):")
            for i, corner in enumerate(corners):
                print(f"    Marker {marker_ids[i]} inner corner: ({corner[0]:.2f}, {corner[1]:.2f})")

        print("\n" + "="*50 + "\n")


def find_marker_inner_corners(marker_dict: Dict[int, np.ndarray]) -> Dict[RailEdge, List[Tuple[float, float]]]:
    finder = InnerCornerFinder()
    inner_corners = finder.find_inner_corners(marker_dict)
    main_center = finder.get_main_center(marker_dict)
    finder.print_inner_corners(inner_corners, main_center)
    return inner_corners


def get_marker_main_center(marker_dict: Dict[int, np.ndarray]) -> Tuple[float, float]:
    finder = InnerCornerFinder()
    return finder.get_main_center(marker_dict)


if __name__ == "__main__":
    print("Inner Corner Finder")
    print("This module finds the corner of each marker closest to the main center point")
    print("\nUsage:")
    print("  from src.inner_corners import find_marker_inner_corners, get_marker_main_center")
    print("  from src.table_config import RailEdge")
    print("  main_center = get_marker_main_center(marker_dict)")
    print("  inner_corners = find_marker_inner_corners(marker_dict)")
    print("\nReturns:")
    print("  {")
    print("    RailEdge.HEAD_RAIL: [(x1, y1), (x2, y2)],  # Markers 0-1")
    print("    RailEdge.RIGHT_RAIL: [(x1, y1), (x2, y2)],  # Markers 2-3")
    print("    RailEdge.FOOT_RAIL: [(x1, y1), (x2, y2)],  # Markers 4-5")
    print("    RailEdge.LEFT_RAIL: [(x1, y1), (x2, y2)]   # Markers 6-7")
    print("  }")

