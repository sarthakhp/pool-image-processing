import requests
import json


def convert_coordinates_simple(
    image_path: str,
    cue_ball_x: float,
    cue_ball_y: float,
    object_ball_x: float,
    object_ball_y: float,
    table_width: float = 100.0,
    table_height: float = 50.0,
    unit: str = "inches"
):
    url = "http://localhost:8000/convert-coordinates"
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {
            'cue_ball_x': cue_ball_x,
            'cue_ball_y': cue_ball_y,
            'object_ball_x': object_ball_x,
            'object_ball_y': object_ball_y,
            'table_width': table_width,
            'table_height': table_height,
            'unit': unit
        }
        
        response = requests.post(url, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print("✅ Conversion successful!")
            print(f"\nCue Ball:")
            print(f"  Pixel: ({cue_ball_x}, {cue_ball_y})")
            print(f"  Table: ({result['cue_ball_table']['x']:.2f}, {result['cue_ball_table']['y']:.2f}) {result['cue_ball_table']['unit']}")
            
            print(f"\nObject Ball:")
            print(f"  Pixel: ({object_ball_x}, {object_ball_y})")
            print(f"  Table: ({result['object_ball_table']['x']:.2f}, {result['object_ball_table']['y']:.2f}) {result['object_ball_table']['unit']}")
        else:
            print(f"❌ Error: {result['error']}")
        return result
    else:
        print(f"❌ HTTP Error: {response.status_code}")
        print(response.text)
        return None


def convert_coordinates_detailed(
    image_path: str,
    cue_ball_x: float,
    cue_ball_y: float,
    object_ball_x: float,
    object_ball_y: float
):
    url = "http://localhost:8000/convert-coordinates-detailed"
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {
            'cue_ball_x': cue_ball_x,
            'cue_ball_y': cue_ball_y,
            'object_ball_x': object_ball_x,
            'object_ball_y': object_ball_y
        }
        
        response = requests.post(url, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print("✅ Conversion successful!")
            
            metadata = result['metadata']
            print(f"\n📊 Processing Metadata:")
            print(f"  Image size: {metadata['image_width']}x{metadata['image_height']}")
            print(f"  Markers detected: {metadata['markers_info']['markers_detected']}/{metadata['markers_info']['markers_required']}")
            print(f"  Marker IDs: {metadata['markers_info']['marker_ids']}")
            print(f"  Processing time: {metadata['processing_time_ms']:.2f} ms")
            
            print(f"\n📍 Table Corners (pixels):")
            for corner_name, coords in metadata['table_corners_pixel'].items():
                print(f"  {corner_name}: ({coords['x']:.2f}, {coords['y']:.2f})")
            
            print(f"\n🎱 Ball Positions:")
            print(f"  Cue Ball: ({result['cue_ball_table']['x']:.2f}, {result['cue_ball_table']['y']:.2f}) {result['cue_ball_table']['unit']}")
            print(f"  Object Ball: ({result['object_ball_table']['x']:.2f}, {result['object_ball_table']['y']:.2f}) {result['object_ball_table']['unit']}")
        else:
            print(f"❌ Error: {result['error']}")
        return result
    else:
        print(f"❌ HTTP Error: {response.status_code}")
        return None


def batch_convert_coordinates(
    image_path: str,
    coordinates: list
):
    url = "http://localhost:8000/batch-convert-coordinates"
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {
            'coordinates_json': json.dumps(coordinates)
        }
        
        response = requests.post(url, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print("✅ Batch conversion successful!")
            print(f"\nConverted {len(result['table_coordinates'])} coordinates:")
            for i, coord in enumerate(result['table_coordinates'], 1):
                print(f"  {i}. ({coord['x']:.2f}, {coord['y']:.2f}) {coord['unit']}")
        else:
            print(f"❌ Error: {result['error']}")
        return result
    else:
        print(f"❌ HTTP Error: {response.status_code}")
        return None


if __name__ == "__main__":
    print("="*60)
    print("EXAMPLE 1: Simple Coordinate Conversion")
    print("="*60)
    convert_coordinates_simple(
        image_path="input_images/img.png",
        cue_ball_x=1803,
        cue_ball_y=2127,
        object_ball_x=1500,
        object_ball_y=1800
    )
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Detailed Conversion with Metadata")
    print("="*60)
    convert_coordinates_detailed(
        image_path="input_images/img.png",
        cue_ball_x=1803,
        cue_ball_y=2127,
        object_ball_x=1500,
        object_ball_y=1800
    )
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Batch Conversion")
    print("="*60)
    batch_convert_coordinates(
        image_path="input_images/img.png",
        coordinates=[
            {"x": 1803, "y": 2127},
            {"x": 1500, "y": 1800},
            {"x": 2000, "y": 2000},
            {"x": 1200, "y": 1500}
        ]
    )

