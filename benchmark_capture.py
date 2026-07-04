import time
import os
import io
import mss
import mss.tools
from PIL import Image
import base64
import config

# Create temp dir if it doesn't exist
os.makedirs(config.TEMP_DIR, exist_ok=True)

def capture_old():
    temp_path = os.path.join(config.TEMP_DIR, "current_screen.png")
    with mss.mss() as sct:
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=temp_path)

    with Image.open(temp_path) as img:
        img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))
        resized_path = os.path.join(config.TEMP_DIR, "resized_screen.jpg")
        img.convert("RGB").save(resized_path, "JPEG", quality=80)

    with open(resized_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    return encoded_string

def capture_new():
    with mss.mss() as sct:
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)

    img = Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')
    img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))

    buffered = io.BytesIO()
    img.convert("RGB").save(buffered, format="JPEG", quality=80)
    encoded_string = base64.b64encode(buffered.getvalue()).decode('utf-8')
    return encoded_string

import timeit

print("Benchmarking old capture...")
old_time = timeit.timeit("capture_old()", globals=globals(), number=10)
print(f"Old: {old_time / 10:.4f}s per capture")

print("Benchmarking new capture...")
new_time = timeit.timeit("capture_new()", globals=globals(), number=10)
print(f"New: {new_time / 10:.4f}s per capture")
