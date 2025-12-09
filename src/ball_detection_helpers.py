import cv2
import numpy as np
from typing import Tuple, Dict, List, Optional
from src.table_config import TableCorner


def preprocess_image(image: np.ndarray, debug_images: Optional[Dict] = None) -> np.ndarray:
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a, b = cv2.split(lab)
    
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    l_channel_enhanced = clahe.apply(l_channel)
    
    lab_enhanced = cv2.merge([l_channel_enhanced, a, b])
    enhanced_image = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)
    
    denoised = cv2.bilateralFilter(enhanced_image, 9, 75, 75)
    
    if debug_images is not None:
        debug_images['preprocessed'] = denoised
    
    return denoised


def create_table_mask(image: np.ndarray, corners: Dict[TableCorner, Tuple[float, float]]) -> np.ndarray:
    corner_order = [TableCorner.HEAD_RIGHT, TableCorner.RIGHT_FOOT,
                   TableCorner.FOOT_LEFT, TableCorner.LEFT_HEAD]
    points = np.array([corners[corner] for corner in corner_order], dtype=np.int32)
    
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    cv2.fillPoly(mask, [points], 255)
    
    return mask


def apply_morphological_ops(mask: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)
    return closed


def calculate_brightness(image: np.ndarray, center: Tuple[int, int], radius: int) -> float:
    mask_roi = np.zeros(image.shape[:2], dtype=np.uint8)
    cv2.circle(mask_roi, center, radius, 255, -1)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    mean_brightness = cv2.mean(gray, mask=mask_roi)[0]
    return mean_brightness


def detect_circles_hough(image: np.ndarray, 
                         mask: np.ndarray,
                         min_radius: int = 10,
                         max_radius: int = 100,
                         min_dist: int = 50,
                         param1: int = 50,
                         param2: int = 30) -> List[dict]:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    masked_gray = cv2.bitwise_and(gray, gray, mask=mask)
    
    circles = cv2.HoughCircles(
        masked_gray,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=min_dist,
        param1=param1,
        param2=param2,
        minRadius=min_radius,
        maxRadius=max_radius
    )
    
    hough_candidates = []
    if circles is not None:
        circles = np.uint16(np.around(circles))
        for circle in circles[0, :]:
            x, y, radius = circle
            brightness = calculate_brightness(image, (int(x), int(y)), int(radius))
            hough_candidates.append({
                'center': (int(x), int(y)),
                'radius': int(radius),
                'brightness': brightness,
                'circularity': 1.0,
                'method': 'hough'
            })
    
    return hough_candidates


def find_circular_contours(mask: np.ndarray,
                           image: np.ndarray,
                           min_radius: int = 10,
                           max_radius: int = 100,
                           min_circularity: float = 0.65) -> List[dict]:
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    circular_contours = []
    
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 100:
            continue
        
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            continue
        
        circularity = 4 * np.pi * area / (perimeter * perimeter)
        
        if circularity > min_circularity:
            (x, y), radius = cv2.minEnclosingCircle(contour)
            if min_radius <= radius <= max_radius:
                brightness = calculate_brightness(image, (int(x), int(y)), int(radius))
                
                circular_contours.append({
                    'contour': contour,
                    'center': (int(x), int(y)),
                    'radius': int(radius),
                    'circularity': circularity,
                    'area': area,
                    'brightness': brightness,
                    'method': 'contour'
                })
    
    return circular_contours


def rank_candidates(candidates: List[dict],
                    min_radius: int = 10,
                    max_radius: int = 100,
                    circularity_weight: float = 0.4,
                    brightness_weight: float = 0.3,
                    size_weight: float = 0.3) -> List[dict]:
    if not candidates:
        return []
    
    max_brightness = max(c.get('brightness', 0) for c in candidates)
    max_circularity = max(c.get('circularity', 0) for c in candidates)
    
    ideal_radius = (min_radius + max_radius) / 2
    
    for candidate in candidates:
        circularity_score = candidate.get('circularity', 0) / max_circularity if max_circularity > 0 else 0
        brightness_score = candidate.get('brightness', 0) / max_brightness if max_brightness > 0 else 0

        radius_diff = abs(candidate['radius'] - ideal_radius)
        max_radius_diff = max(ideal_radius - min_radius, max_radius - ideal_radius)
        size_score = 1 - (radius_diff / max_radius_diff) if max_radius_diff > 0 else 0

        candidate['score'] = (
            circularity_weight * circularity_score +
            brightness_weight * brightness_score +
            size_weight * size_score
        )

    candidates.sort(key=lambda x: x['score'], reverse=True)

    return candidates


def get_bottom_pixel(candidate: dict) -> Tuple[int, int]:
    if 'contour' in candidate:
        contour = candidate['contour']
        bottom_point = tuple(contour[contour[:, :, 1].argmax()][0])
    else:
        center_x, center_y = candidate['center']
        radius = candidate['radius']
        bottom_point = (center_x, center_y + radius)

    return bottom_point


def save_debug_images(debug_images: Dict, output_dir: str = "debug_output") -> None:
    import os
    os.makedirs(output_dir, exist_ok=True)

    for name, img in debug_images.items():
        if name != 'candidates' and isinstance(img, np.ndarray):
            filepath = os.path.join(output_dir, f"{name}.jpg")
            cv2.imwrite(filepath, img)
            print(f"Saved debug image: {filepath}")

