import numpy as np
from typing import Dict, Tuple

POOL_BALL_COLORS_LAB = {
    'yellow': {
        'lab_lower': np.array([100, 0, 130]),
        'lab_upper': np.array([255, 135, 255]),
        'ball_numbers': [1, 9]
    },
    'blue': {
        'lab_lower': np.array([50, 100, 0]),
        'lab_upper': np.array([200, 255, 120]),
        'ball_numbers': [2, 10]
    },
    'red': {
        'lab_lower': np.array([70, 140, 120]),
        'lab_upper': np.array([255, 255, 255]),
        'ball_numbers': [3, 11]
    },
    'purple': {
        'lab_lower': np.array([50, 130, 0]),
        'lab_upper': np.array([180, 255, 130]),
        'ball_numbers': [4, 12]
    },
    'orange': {
        'lab_lower': np.array([90, 130, 140]),
        'lab_upper': np.array([255, 200, 255]),
        'ball_numbers': [5, 13]
    },
    'green': {
        'lab_lower': np.array([70, 0, 120]),
        'lab_upper': np.array([200, 120, 200]),
        'ball_numbers': [6, 14]
    },
    'maroon': {
        'lab_lower': np.array([30, 130, 110]),
        'lab_upper': np.array([150, 200, 180]),
        'ball_numbers': [7, 15]
    },
    'black': {
        'lab_lower': np.array([0, 0, 0]),
        'lab_upper': np.array([70, 255, 255]),
        'ball_numbers': [8]
    }
}


def get_color_ranges() -> Dict[str, Dict]:
    return POOL_BALL_COLORS_LAB


def get_color_for_ball_number(ball_number: int) -> str:
    for color_name, color_info in POOL_BALL_COLORS_LAB.items():
        if ball_number in color_info['ball_numbers']:
            return color_name
    return 'unknown'


def get_ball_display_color(color_name: str) -> Tuple[int, int, int]:
    color_map = {
        'yellow': (0, 255, 255),
        'blue': (255, 0, 0),
        'red': (0, 0, 255),
        'purple': (255, 0, 255),
        'orange': (0, 165, 255),
        'green': (0, 255, 0),
        'maroon': (0, 0, 128),
        'black': (0, 0, 0)
    }
    return color_map.get(color_name, (128, 128, 128))

