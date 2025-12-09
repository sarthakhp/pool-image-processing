import cv2
import numpy as np
from typing import Tuple, Optional, Dict, List
from src.table_config import TableCorner
from src import ball_detection_helpers as helpers


class CueBallDetector:
    def __init__(self,
                 min_radius: int = 10,
                 max_radius: int = 100,
                 lab_lower: Tuple[int, int, int] = (120, 0, 0),
                 lab_upper: Tuple[int, int, int] = (255, 145, 145),
                 debug_mode: bool = False):
        self.min_radius = min_radius
        self.max_radius = max_radius
        self.lab_lower = np.array(lab_lower)
        self.lab_upper = np.array(lab_upper)
        self.debug_mode = debug_mode
        self.debug_images = {}
    

    
    def detect_white_regions(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        lab_mask = cv2.inRange(lab, self.lab_lower, self.lab_upper)

        closed = helpers.apply_morphological_ops(lab_mask, kernel_size=5)

        final_mask = cv2.bitwise_and(closed, closed, mask=mask)

        if self.debug_mode:
            lab_pixels = np.sum(lab_mask > 0)
            final_pixels = np.sum(final_mask > 0)

            print(f"\n🔍 CUE BALL WHITE REGION DETECTION (LAB only):")
            print(f"  LAB thresholds: {self.lab_lower} to {self.lab_upper}")
            print(f"  LAB mask pixels: {lab_pixels:,}")
            print(f"  Final pixels (after morphology + table mask): {final_pixels:,}")

            if lab_pixels == 0:
                print(f"  ⚠️  WARNING: LAB mask is completely black!")
                print(f"  → Image may be too dark or thresholds too strict")
                print(f"  → Try lowering L threshold (current: {self.lab_lower[0]})")
                print(f"  → Recommended: L≥100 or L≥80 for dark images")

            self.debug_images['lab_mask'] = lab_mask
            self.debug_images['morphological_mask'] = closed
            self.debug_images['final_mask'] = final_mask

        return final_mask
    

    
    def detect_cue_ball(self, image: np.ndarray,
                       corners: Dict[TableCorner, Tuple[float, float]]) -> Optional[Tuple[int, int]]:
        debug_dict = self.debug_images if self.debug_mode else None
        preprocessed = helpers.preprocess_image(image, debug_dict)

        mask = helpers.create_table_mask(preprocessed, corners)

        white_mask = self.detect_white_regions(preprocessed, mask)

        contour_candidates = helpers.find_circular_contours(
            white_mask, preprocessed, self.min_radius, self.max_radius, min_circularity=0.65
        )

        hough_candidates = helpers.detect_circles_hough(
            preprocessed, mask, self.min_radius, self.max_radius
        )

        all_candidates = contour_candidates + hough_candidates

        if not all_candidates:
            return None

        ranked_candidates = helpers.rank_candidates(
            all_candidates, self.min_radius, self.max_radius
        )

        if self.debug_mode:
            self.debug_images['candidates'] = ranked_candidates

        best_candidate = ranked_candidates[0]

        bottom_pixel = helpers.get_bottom_pixel(best_candidate)

        return bottom_pixel
    
    def detect_and_visualize(self, image: np.ndarray,
                            corners: Dict[TableCorner, Tuple[float, float]]) -> Tuple[Optional[Tuple[int, int]], np.ndarray]:
        bottom_pixel = self.detect_cue_ball(image, corners)

        vis_image = image.copy()

        corner_order = [TableCorner.HEAD_RIGHT, TableCorner.RIGHT_FOOT,
                       TableCorner.FOOT_LEFT, TableCorner.LEFT_HEAD]
        points = np.array([corners[corner] for corner in corner_order], dtype=np.int32)
        cv2.polylines(vis_image, [points], True, (0, 255, 0), 2)

        if self.debug_mode and 'candidates' in self.debug_images:
            candidates = self.debug_images['candidates']
            for i, cand in enumerate(candidates[:3]):
                center = cand['center']
                radius = cand['radius']
                color = (0, 255, 0) if i == 0 else (255, 0, 0)
                cv2.circle(vis_image, center, radius, color, 2)
                score = cand.get('score', 0)
                cv2.putText(vis_image, f"#{i+1}: {score:.2f}",
                           (center[0] - 30, center[1] - radius - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        if bottom_pixel is not None:
            cv2.circle(vis_image, bottom_pixel, 5, (0, 0, 255), -1)

            if self.debug_mode and 'candidates' in self.debug_images:
                best = self.debug_images['candidates'][0]
                score = best.get('score', 0)
                cv2.putText(vis_image, f"Cue Ball (Score: {score:.2f}): {bottom_pixel}",
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(vis_image, f"Cue Ball Bottom: {bottom_pixel}",
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        return bottom_pixel, vis_image

    def save_debug_images(self, output_dir: str = "debug_output"):
        helpers.save_debug_images(self.debug_images, output_dir)


def detect_cue_ball_bottom(image: np.ndarray,
                           corners: Dict[TableCorner, Tuple[float, float]],
                           min_radius: int = 10,
                           max_radius: int = 100,
                           debug_mode: bool = False) -> Optional[Tuple[int, int]]:
    detector = CueBallDetector(min_radius=min_radius, max_radius=max_radius, debug_mode=debug_mode)
    bottom_pixel, vis_image = detector.detect_and_visualize(image, corners)
    cv2.imwrite("output_cue_ball.jpg", vis_image)

    if debug_mode:
        detector.save_debug_images()

    if bottom_pixel:
        print(f"\n✅ Cue ball detected!")
        print(f"Bottom pixel coordinate: {bottom_pixel}")
        if debug_mode and 'candidates' in detector.debug_images:
            best = detector.debug_images['candidates'][0]
            print(f"Confidence score: {best.get('score', 0):.3f}")
            print(f"Detection method: {best.get('method', 'unknown')}")
            print(f"Radius: {best.get('radius', 0)} pixels")
            print(f"Circularity: {best.get('circularity', 0):.3f}")
            print(f"Brightness: {best.get('brightness', 0):.1f}")
    else:
        print("\n❌ No cue ball detected.")

    return bottom_pixel


if __name__ == "__main__":
    print("Cue Ball Detection Module")
    print("\nThis module detects the white/off-white cue ball within the table quadrilateral")
    print("and returns the bottom-most pixel coordinate.")
    print("\nUsage:")
    print("  from src.cue_ball_detection import detect_cue_ball_bottom")
    print("  from src.table_config import TableCorner")
    print("  import cv2")
    print("")
    print("  image = cv2.imread('input.jpg')")
    print("  corners = {")
    print("    TableCorner.HEAD_RIGHT: (x1, y1),")
    print("    TableCorner.RIGHT_FOOT: (x2, y2),")
    print("    TableCorner.FOOT_LEFT: (x3, y3),")
    print("    TableCorner.LEFT_HEAD: (x4, y4)")
    print("  }")
    print("  bottom_pixel = detect_cue_ball_bottom(image, corners)")

