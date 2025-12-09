from typing import List, Tuple, Optional, Dict

import numpy as np
from src.table_config import RailEdge, TableCorner
import src.table_config as config


class CornerIntersectionCalculator:
    def __init__(self):
        pass
    
    @staticmethod
    def line_intersection(p1: Tuple[float, float], p2: Tuple[float, float],
                          p3: Tuple[float, float], p4: Tuple[float, float]) -> Optional[Tuple[float, float]]:
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        x4, y4 = p4
        
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        
        if abs(denom) < 1e-10:
            return None
        
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)
        
        return x, y
    
    @staticmethod
    def get_edge_midpoint(edge: List[Tuple[float, float]]) -> Tuple[float, float]:
        p1, p2 = edge
        mid_x = (p1[0] + p2[0]) / 2
        mid_y = (p1[1] + p2[1]) / 2
        return mid_x, mid_y

    @staticmethod
    def distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

    def calculate_corners(self, edges: Dict[RailEdge, List[Tuple[float, float]]]) -> Dict[TableCorner, Tuple[float, float]]:
        if len(edges) != 4:
            raise ValueError(f"Need exactly 4 edges. Got {len(edges)}")

        for rail_edge, edge in edges.items():
            if len(edge) < 2:
                raise ValueError(f"{rail_edge.value} must have at least 2 points. Got {len(edge)}")

        corner_pairs = config.get_corner_pairs()

        corners = {}

        for rail1, rail2, corner_name in corner_pairs:
            edge1 = edges[rail1]
            edge2 = edges[rail2]

            edge1_p1, edge1_p2 = edge1[0], edge1[-1]
            edge2_p1, edge2_p2 = edge2[0], edge2[-1]

            intersection = self.line_intersection(edge1_p1, edge1_p2, edge2_p1, edge2_p2)

            if intersection is None:
                raise ValueError(f"Could not find intersection between {rail1.value} and {rail2.value}")

            corners[corner_name] = intersection

        return corners
    
    @staticmethod
    def print_corners(corners: Dict[TableCorner, Tuple[float, float]]) -> None:
        print("\n" + "="*50)
        print("POOL TABLE CORNER INTERSECTIONS")
        print("="*50)

        for corner_name, corner in corners.items():
            x, y = corner
            print(f"{corner_name.value}: ({x:.2f}, {y:.2f})")

        print("\n" + "="*50 + "\n")



def calculate_pool_table_corners(edges: Dict[RailEdge, List[Tuple[float, float]]]) -> Dict[TableCorner, Tuple[float, float]]:
    calculator = CornerIntersectionCalculator()
    corners = calculator.calculate_corners(edges)
    calculator.print_corners(corners)
    return corners


if __name__ == "__main__":
    print("Corner Intersection Calculator")
    print("This module calculates the four corner points of the pool table")
    print("\nUsage:")
    print("  from src.corner_intersections import calculate_pool_table_corners")
    print("  from src.table_config import RailEdge, TableCorner")
    print("  edge_centers = {")
    print("    RailEdge.HEAD_RAIL: [(x1, y1), (x2, y2)],")
    print("    RailEdge.RIGHT_RAIL: [(x3, y3), (x4, y4)],")
    print("    RailEdge.FOOT_RAIL: [(x5, y5), (x6, y6)],")
    print("    RailEdge.LEFT_RAIL: [(x7, y7), (x8, y8)]")
    print("  }")
    print("  corners = calculate_pool_table_corners(edge_centers)")
    print("\nReturns:")
    print("  {")
    print("    TableCorner.HEAD_RIGHT: (x1, y1),")
    print("    TableCorner.RIGHT_FOOT: (x2, y2),")
    print("    TableCorner.FOOT_LEFT: (x3, y3),")
    print("    TableCorner.LEFT_HEAD: (x4, y4)")
    print("  }")

