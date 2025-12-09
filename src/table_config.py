from typing import Dict, List, Tuple
from enum import Enum

class RailEdge(Enum):
    HEAD_RAIL = 'head_rail'
    RIGHT_RAIL = 'right_rail'
    FOOT_RAIL = 'foot_rail'
    LEFT_RAIL = 'left_rail'


class TableCorner(Enum):
    HEAD_RIGHT = 'HEAD-RIGHT'
    RIGHT_FOOT = 'RIGHT-FOOT'
    FOOT_LEFT = 'FOOT-LEFT'
    LEFT_HEAD = 'LEFT-HEAD'


RAIL_MARKERS: Dict[RailEdge, List[int]] = {
    RailEdge.HEAD_RAIL: [0, 1],
    RailEdge.RIGHT_RAIL: [2, 3],
    RailEdge.FOOT_RAIL: [4, 5],
    RailEdge.LEFT_RAIL: [6, 7]
}

CORNER_PAIRS: List[Tuple[RailEdge, RailEdge, TableCorner]] = [
    (RailEdge.HEAD_RAIL, RailEdge.RIGHT_RAIL, TableCorner.HEAD_RIGHT),
    (RailEdge.RIGHT_RAIL, RailEdge.FOOT_RAIL, TableCorner.RIGHT_FOOT),
    (RailEdge.FOOT_RAIL, RailEdge.LEFT_RAIL, TableCorner.FOOT_LEFT),
    (RailEdge.LEFT_RAIL, RailEdge.HEAD_RAIL, TableCorner.LEFT_HEAD)
]

CORNER_ORDER: List[TableCorner] = [
    TableCorner.HEAD_RIGHT,
    TableCorner.RIGHT_FOOT,
    TableCorner.FOOT_LEFT,
    TableCorner.LEFT_HEAD
]

TABLE_WIDTH: float = 100.0
TABLE_HEIGHT: float = 50.0
TABLE_UNITS: str = 'inches'


def get_rail_markers(rail_name: RailEdge) -> List[int]:
    if rail_name not in RAIL_MARKERS:
        raise ValueError(f"Unknown rail: {rail_name}. Valid rails: {list(RAIL_MARKERS.keys())}")
    return RAIL_MARKERS[rail_name]


def get_all_rails() -> Dict[RailEdge, List[int]]:
    return RAIL_MARKERS.copy()


def get_marker_rail(marker_id: int) -> RailEdge:
    for rail_name, marker_ids in RAIL_MARKERS.items():
        if marker_id in marker_ids:
            return rail_name
    raise ValueError(f"Marker ID {marker_id} not found in any rail")


def get_edge_pairs() -> List[tuple]:
    edges = []
    for rail_name in [RailEdge.HEAD_RAIL, RailEdge.RIGHT_RAIL, RailEdge.FOOT_RAIL, RailEdge.LEFT_RAIL]:
        markers = RAIL_MARKERS[rail_name]
        if len(markers) >= 2:
            edges.append(tuple(markers))
    return edges


def get_total_markers() -> int:
    all_markers = set()
    for markers in RAIL_MARKERS.values():
        all_markers.update(markers)
    return len(all_markers)


def get_table_dimensions() -> Dict[str, float]:
    return {
        'width': TABLE_WIDTH,
        'height': TABLE_HEIGHT,
        'units': TABLE_UNITS
    }


def get_corner_pairs() -> List[Tuple[RailEdge, RailEdge, TableCorner]]:
    return CORNER_PAIRS.copy()


def get_corner_order() -> List[TableCorner]:
    return CORNER_ORDER.copy()


def validate_config() -> bool:
    all_markers = []
    for markers in RAIL_MARKERS.values():
        if len(markers) < 2:
            print(f"Warning: Rail has less than 2 markers: {markers}")
            return False
        all_markers.extend(markers)

    if len(all_markers) != len(set(all_markers)):
        print("Error: Duplicate marker IDs found")
        return False

    return True


def print_config() -> None:
    print("\n" + "="*50)
    print("POOL TABLE CONFIGURATION")
    print("="*50)

    print(f"\nTable Dimensions: {TABLE_WIDTH} × {TABLE_HEIGHT} {TABLE_UNITS}")

    print("\nRail Marker Configuration:")
    for rail_name, marker_ids in RAIL_MARKERS.items():
        print(f"  {rail_name.value:12s}: {marker_ids}")

    print(f"\nTotal Markers: {get_total_markers()}")
    print(f"Configuration Valid: {validate_config()}")

    print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    print("Pool Table Configuration")
    print("\nCurrent Configuration:")

    print_config()

    print("\nUsage:")
    print("  from src.table_config import get_rail_markers, get_all_rails, RailEdge")
    print("  head_markers = get_rail_markers(RailEdge.HEAD_RAIL)")
    print("  all_rails = get_all_rails()")
    print("\nTo modify configuration:")
    print("  Edit the RAIL_MARKERS, TABLE_WIDTH, TABLE_HEIGHT, TABLE_UNITS constants in this file")

