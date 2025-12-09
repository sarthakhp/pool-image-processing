from src.ball_detection import visualize_all_balls, detect_all_balls_on_table
from src.cue_ball_detection import detect_cue_ball_bottom
from src.marker_detection import MarkerDetector
from src.inner_corners import find_marker_inner_corners
from src.corner_intersections import calculate_pool_table_corners
from src.homography import PoolTableHomography
import cv2

# Detect markers and get corners
image = cv2.imread("input_images/img.png")
detector = MarkerDetector()
marker_dict, _ = detector.detect_markers(image)

# Get table corners
edges = find_marker_inner_corners(marker_dict)
corners = calculate_pool_table_corners(edges)

# Create homography (9-foot table: 100" × 50")
homography = PoolTableHomography(table_width=100, table_height=50, units="inches")
homography.compute_homography(corners)

# Convert a point (e.g., cue ball position)
# cue_ball_image = (1803, 2127)  # pixels

# results = detect_all_balls_on_table(image, corners, debug_mode=True)
# vis_image = visualize_all_balls(image, corners, results)
# cv2.imwrite("output_all_balls.jpg", vis_image)

cue_ball_image = detect_cue_ball_bottom(image, corners, debug_mode=True)
if cue_ball_image is not None:
    cue_ball_table = homography.image_to_table_coordinates(cue_ball_image)
    print(f"Cue ball position on table: {cue_ball_table[0]:.2f}, {cue_ball_table[1]:.2f} inches")

# Get top-down view
top_down_view = homography.warp_image_to_top_down(image, output_width=1000, output_height=500)
cv2.imwrite("top_down_view.jpg", top_down_view)