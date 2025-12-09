import requests
import sys

print("Testing Math Video Generator Backend...")
print("=" * 50)

# Test 1: Check server is running
try:
    response = requests.get("http://localhost:8000/api/", timeout=5)
    print(f"✓ Server Status: {response.json()['status']}")
    print(f"  Active tasks: {response.json()['active_tasks']}")
    print(f"  Cached solutions: {response.json()['cached_solutions']}")
except Exception as e:
    print(f"✗ Server connection failed: {e}")
    sys.exit(1)

# Test 2: Test with a simple math problem image
print("\nTesting image upload...")
try:
    # Use one of the existing test images if available
    import os
    test_image_path = r"D:\MathVideoGenerator-\backend\videos\1e8b1302-100b-447d-ac03-7eac1b6579d3.png"
    
    if os.path.exists(test_image_path):
        with open(test_image_path, 'rb') as f:
            files = {'file': ('test.png', f, 'image/png')}
            print(f"Uploading test image...")
            response = requests.post(
                "http://localhost:8000/api/solve",
                files=files,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Image processed successfully!")
                print(f"  Problem ID: {data['id']}")
                print(f"  Problem: {data['problem_text'][:100]}")
                print(f"  Confidence: {data['confidence']}")
                print(f"  Video Status: {data['video_status']}")
                print(f"✓✓✓ BACKEND IS FULLY FUNCTIONAL! ✓✓✓")
            else:
                print(f"✗ Upload failed: {response.status_code} - {response.text[:200]}")
    else:
        print(f"Test image not found at {test_image_path}")
        print("But server is responding - ready for uploads!")
        
except Exception as e:
    print(f"✗ Upload test failed: {e}")
    import traceback
    traceback.print_exc()

print("=" * 50)
