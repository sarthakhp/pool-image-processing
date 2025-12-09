import cv2
import numpy as np
import os

MARKER_SIZE = 200
MARKER_DICT = cv2.aruco.DICT_4X4_50
NUM_MARKERS = 16
OUTPUT_DIR = "output/dict_4x4_50"
BORDER_WIDTH = 40

def generate_aruco_marker(marker_id, marker_size=MARKER_SIZE, border_width=BORDER_WIDTH):
    aruco_dict = cv2.aruco.getPredefinedDictionary(MARKER_DICT)
    marker_image = cv2.aruco.generateImageMarker(aruco_dict, marker_id, marker_size)

    if border_width > 0:
        total_size = marker_size + 2 * border_width
        bordered_image = np.ones((total_size, total_size), dtype=np.uint8) * 255
        bordered_image[border_width:border_width+marker_size,
                      border_width:border_width+marker_size] = marker_image
        return bordered_image

    return marker_image

def save_marker(marker_image, marker_id, output_dir=OUTPUT_DIR):
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"marker_{marker_id}.png")
    cv2.imwrite(filename, marker_image)
    print(f"Generated marker {marker_id}: {filename}")

def generate_all_markers():
    total_size = MARKER_SIZE + 2 * BORDER_WIDTH
    print(f"Generating {NUM_MARKERS} ArUco markers (IDs 0-{NUM_MARKERS-1})")
    print(f"Dictionary: DICT_4X4_50")
    print(f"Marker size: {MARKER_SIZE}x{MARKER_SIZE} pixels")
    print(f"White border: {BORDER_WIDTH} pixels on each side")
    print(f"Total image size: {total_size}x{total_size} pixels")
    print(f"Output directory: {OUTPUT_DIR}/")
    print("\nMarker placement guide:")
    print("       [0]           [1]")
    print("     []──────────────────[]")
    print("  [7]│                   │[2]")
    print("     │    POOL TABLE     │")
    print("     │                   │")
    print("     []                  []")
    print("     │                   │")
    print("     │                   │")
    print("  [6]│                   │[3]")
    print("     []──────────────────[]")
    print("       [5]           [4]")
    print("\n2 markers at each edge of the table\n")

    for marker_id in range(NUM_MARKERS):
        marker_image = generate_aruco_marker(marker_id)
        save_marker(marker_image, marker_id)

    print(f"\n✅ Successfully generated {NUM_MARKERS} markers in '{OUTPUT_DIR}/' directory")
    print("\n⚠️  IMPORTANT TIPS FOR BETTER DETECTION:")
    print("1. Print markers on WHITE paper (not colored)")
    print("2. The white border helps detection on dark/colorful backgrounds")
    print("3. Ensure markers are flat and well-lit")
    print("4. Avoid shadows, glare, or reflections on markers")
    print("5. Place markers on contrasting surfaces when possible")
    print("6. Keep markers clean and undamaged")

if __name__ == "__main__":
    generate_all_markers()
