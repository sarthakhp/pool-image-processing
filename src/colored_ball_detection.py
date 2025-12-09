import cv2
import numpy as np
from typing import Tuple, Optional, Dict, List
from src.table_config import TableCorner
from src import ball_detection_helpers as helpers
from src.ball_colors import get_color_ranges, get_ball_display_color


class ColoredBallDetector:
    def __init__(self,
                 min_radius: int = 10,
                 max_radius: int = 100,
                 color_ranges: Optional[Dict] = None,
                 debug_mode: bool = False):
        self.min_radius = min_radius
        self.max_radius = max_radius
        self.color_ranges = color_ranges if color_ranges else get_color_ranges()
        self.debug_mode = debug_mode
        self.debug_images = {}

    def detect_colored_regions(self, image: np.ndarray, mask: np.ndarray) -> Dict[str, np.ndarray]:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

        color_masks = {}

        for color_name, color_info in self.color_ranges.items():
            lab_mask = cv2.inRange(lab, color_info['lab_lower'], color_info['lab_upper'])

            morphed = helpers.apply_morphological_ops(lab_mask, kernel_size=5)

            final_mask = cv2.bitwise_and(morphed, morphed, mask=mask)

            color_masks[color_name] = final_mask

            if self.debug_mode:
                lab_pixels = np.sum(lab_mask > 0)
                final_pixels = np.sum(final_mask > 0)
                self.debug_images[f'{color_name}_lab_mask'] = lab_mask
                self.debug_images[f'{color_name}_final_mask'] = final_mask
                if lab_pixels > 0:
                    print(f"  {color_name:8s}: LAB={lab_pixels:,} pixels, Final={final_pixels:,} pixels")

        return color_masks

    def filter_cue_ball(self, candidates: List[dict],
                       cue_ball_position: Optional[Tuple[int, int]],
                       min_distance: int = 40) -> List[dict]:
        if cue_ball_position is None:
            return candidates

        filtered = []
        cue_ball_array = np.array(cue_ball_position)

        for cand in candidates:
            center_array = np.array(cand['center'])
            dist = np.linalg.norm(center_array - cue_ball_array)
            if dist > min_distance:
                filtered.append(cand)

        return filtered

    def detect_all_balls(self, image: np.ndarray,
                        corners: Dict[TableCorner, Tuple[float, float]],
                        cue_ball_position: Optional[Tuple[int, int]] = None) -> List[dict]:
        debug_dict = self.debug_images if self.debug_mode else None
        preprocessed = helpers.preprocess_image(image, debug_dict)

        mask = helpers.create_table_mask(preprocessed, corners)

        color_masks = self.detect_colored_regions(preprocessed, mask)

        all_candidates = []

        for color_name, color_mask in color_masks.items():
            contour_candidates = helpers.find_circular_contours(
                color_mask, preprocessed, self.min_radius, self.max_radius, min_circularity=0.60
            )

            hough_candidates = helpers.detect_circles_hough(
                preprocessed, color_mask, self.min_radius, self.max_radius, min_dist=30
            )

            color_candidates = contour_candidates + hough_candidates

            for cand in color_candidates:
                cand['color'] = color_name

            all_candidates.extend(color_candidates)

        if not all_candidates:
            return []

        ranked_candidates = helpers.rank_candidates(
            all_candidates, self.min_radius, self.max_radius
        )

        filtered_candidates = self.filter_cue_ball(ranked_candidates, cue_ball_position)

        deduplicated = self._remove_duplicates(filtered_candidates)

        results = []
        for cand in deduplicated:
            bottom_pixel = helpers.get_bottom_pixel(cand)
            results.append({
                'bottom_pixel': bottom_pixel,
                'center': cand['center'],
                'radius': cand['radius'],
                'color': cand['color'],
                'confidence': cand.get('score', 0),
                'method': cand.get('method', 'unknown')
            })

        if self.debug_mode:
            self.debug_images['all_candidates'] = results

        return results

    def _remove_duplicates(self, candidates: List[dict], distance_threshold: int = 30) -> List[dict]:
        if not candidates:
            return []

        unique = []

        for cand in candidates:
            is_duplicate = False
            cand_center = np.array(cand['center'])

            for unique_cand in unique:
                unique_center = np.array(unique_cand['center'])
                dist = np.linalg.norm(cand_center - unique_center)

                if dist < distance_threshold:
                    is_duplicate = True
                    if cand.get('score', 0) > unique_cand.get('score', 0):
                        unique.remove(unique_cand)
                        unique.append(cand)
                    break

            if not is_duplicate:
                unique.append(cand)

        return unique



    def detect_and_visualize(self, image: np.ndarray,
                            corners: Dict[TableCorner, Tuple[float, float]],
                            cue_ball_position: Optional[Tuple[int, int]] = None) -> Tuple[List[dict], np.ndarray]:
        balls = self.detect_all_balls(image, corners, cue_ball_position)

        vis_image = image.copy()

        corner_order = [TableCorner.HEAD_RIGHT, TableCorner.RIGHT_FOOT,
                       TableCorner.FOOT_LEFT, TableCorner.LEFT_HEAD]
        points = np.array([corners[corner] for corner in corner_order], dtype=np.int32)
        cv2.polylines(vis_image, [points], True, (0, 255, 0), 2)

        for ball in balls:
            center = ball['center']
            radius = ball['radius']
            color_name = ball['color']
            confidence = ball['confidence']
            bottom = ball['bottom_pixel']

            display_color = get_ball_display_color(color_name)

            cv2.circle(vis_image, center, radius, display_color, 2)
            cv2.circle(vis_image, bottom, 5, display_color, -1)

            label = f"{color_name}: {confidence:.2f}"
            cv2.putText(vis_image, label,
                       (center[0] - 40, center[1] - radius - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, display_color, 2)

        info_text = f"Colored balls detected: {len(balls)}"
        cv2.putText(vis_image, info_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        return balls, vis_image

    def save_debug_images(self, output_dir: str = "debug_output_colored"):
        helpers.save_debug_images(self.debug_images, output_dir)


def detect_colored_balls(image: np.ndarray,
                        corners: Dict[TableCorner, Tuple[float, float]],
                        cue_ball_position: Optional[Tuple[int, int]] = None,
                        min_radius: int = 10,
                        max_radius: int = 100,
                        debug_mode: bool = False) -> List[dict]:
    detector = ColoredBallDetector(min_radius=min_radius, max_radius=max_radius, debug_mode=debug_mode)
    balls, vis_image = detector.detect_and_visualize(image, corners, cue_ball_position)
    cv2.imwrite("output_colored_balls.jpg", vis_image)

    if debug_mode:
        detector.save_debug_images()

    if balls:
        print(f"\n✅ Detected {len(balls)} colored ball(s)!")
        for i, ball in enumerate(balls, 1):
            print(f"  Ball {i}: {ball['color']} at {ball['bottom_pixel']} (confidence: {ball['confidence']:.3f})")
    else:
        print("\n❌ No colored balls detected.")

    return balls
