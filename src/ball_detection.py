import cv2
import numpy as np
from typing import Tuple, Optional, Dict, List
from src.table_config import TableCorner
from src.cue_ball_detection import CueBallDetector
from src.colored_ball_detection import ColoredBallDetector
from src.ball_colors import get_ball_display_color


def detect_all_balls_on_table(image: np.ndarray,
                              corners: Dict[TableCorner, Tuple[float, float]],
                              include_cue_ball: bool = True,
                              min_radius: int = 10,
                              max_radius: int = 100,
                              debug_mode: bool = False) -> Dict:
    results = {
        'cue_ball': None,
        'colored_balls': [],
        'total_balls': 0
    }
    
    cue_ball_position = None
    
    if include_cue_ball:
        cue_detector = CueBallDetector(
            min_radius=min_radius,
            max_radius=max_radius,
            debug_mode=debug_mode
        )
        cue_ball_bottom = cue_detector.detect_cue_ball(image, corners)
        
        if cue_ball_bottom:
            if debug_mode and 'candidates' in cue_detector.debug_images:
                best_cand = cue_detector.debug_images['candidates'][0]
                results['cue_ball'] = {
                    'bottom_pixel': cue_ball_bottom,
                    'center': best_cand['center'],
                    'radius': best_cand['radius'],
                    'confidence': best_cand.get('score', 0),
                    'method': best_cand.get('method', 'unknown')
                }
                cue_ball_position = best_cand['center']
            else:
                results['cue_ball'] = {
                    'bottom_pixel': cue_ball_bottom,
                    'center': None,
                    'radius': None,
                    'confidence': None,
                    'method': 'unknown'
                }
                cue_ball_position = cue_ball_bottom
        
        if debug_mode:
            cue_detector.save_debug_images("debug_output_cue")
    
    colored_detector = ColoredBallDetector(
        min_radius=min_radius,
        max_radius=max_radius,
        debug_mode=debug_mode
    )
    colored_balls = colored_detector.detect_all_balls(image, corners, cue_ball_position)
    
    results['colored_balls'] = colored_balls
    results['total_balls'] = len(colored_balls) + (1 if results['cue_ball'] else 0)
    
    if debug_mode:
        colored_detector.save_debug_images("debug_output_colored")
    
    print(f"\n{'='*60}")
    print(f"BALL DETECTION SUMMARY")
    print(f"{'='*60}")
    if results['cue_ball']:
        print(f"✅ Cue ball: {results['cue_ball']['bottom_pixel']}")
    else:
        print(f"❌ Cue ball: Not detected")
    print(f"✅ Colored balls: {len(colored_balls)}")
    for i, ball in enumerate(colored_balls, 1):
        print(f"   {i}. {ball['color']:8s} at {ball['bottom_pixel']} (conf: {ball['confidence']:.3f})")
    print(f"{'='*60}")
    print(f"Total balls detected: {results['total_balls']}")
    print(f"{'='*60}\n")
    
    return results


def visualize_all_balls(image: np.ndarray,
                       corners: Dict[TableCorner, Tuple[float, float]],
                       detection_results: Dict,
                       output_path: str = "output_all_balls.jpg") -> np.ndarray:
    vis_image = image.copy()
    
    corner_order = [TableCorner.HEAD_RIGHT, TableCorner.RIGHT_FOOT,
                   TableCorner.FOOT_LEFT, TableCorner.LEFT_HEAD]
    points = np.array([corners[corner] for corner in corner_order], dtype=np.int32)
    cv2.polylines(vis_image, [points], True, (0, 255, 0), 3)
    
    if detection_results['cue_ball']:
        cue_ball = detection_results['cue_ball']
        bottom = cue_ball['bottom_pixel']
        
        cv2.circle(vis_image, bottom, 8, (255, 255, 255), -1)
        cv2.circle(vis_image, bottom, 10, (0, 0, 0), 2)
        
        if cue_ball['center']:
            center = cue_ball['center']
            radius = cue_ball['radius']
            cv2.circle(vis_image, center, radius, (255, 255, 255), 2)
            cv2.putText(vis_image, "CUE",
                       (center[0] - 20, center[1] - radius - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    for i, ball in enumerate(detection_results['colored_balls'], 1):
        center = ball['center']
        radius = ball['radius']
        bottom = ball['bottom_pixel']
        color_name = ball['color']
        
        display_color = get_ball_display_color(color_name)
        
        cv2.circle(vis_image, center, radius, display_color, 2)
        cv2.circle(vis_image, bottom, 5, display_color, -1)
        
        label = f"{i}:{color_name}"
        cv2.putText(vis_image, label,
                   (center[0] - 30, center[1] - radius - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, display_color, 2)
    
    total = detection_results['total_balls']
    info_text = f"Total balls: {total}"
    cv2.putText(vis_image, info_text, (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    
    cv2.imwrite(output_path, vis_image)
    print(f"Visualization saved to: {output_path}")
    
    return vis_image

