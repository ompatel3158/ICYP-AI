import time
import os
import base64
import mss
import mss.tools
from PIL import Image
import io

class MockConfig:
    TEMP_DIR = "/tmp"
    MAX_IMAGE_WIDTH = 1280
    MAX_IMAGE_HEIGHT = 720
config = MockConfig()

def capture_screen_base64_old():
    temp_path = os.path.join(config.TEMP_DIR, "current_screen_old.png")

    with mss.mss() as sct:
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=temp_path)

    with Image.open(temp_path) as img:
        img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))
        resized_path = os.path.join(config.TEMP_DIR, "resized_screen_old.jpg")
        img.convert("RGB").save(resized_path, "JPEG", quality=80)

    with open(resized_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')

    if os.path.exists(temp_path):
        os.remove(temp_path)
    if os.path.exists(resized_path):
        os.remove(resized_path)

    return encoded_string

def capture_screen_base64_new():
    with mss.mss() as sct:
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)

    img = Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')
    img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))

    buffer = io.BytesIO()
    img.convert("RGB").save(buffer, format="JPEG", quality=80)

    encoded_string = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return encoded_string

# Setup display for mss in headless
os.system("Xvfb :99 -screen 0 1024x768x24 > /dev/null 2>&1 &")
os.environ["DISPLAY"] = ":99"
time.sleep(1)

# warmup
try:
    capture_screen_base64_old()
    capture_screen_base64_new()
except Exception as e:
    print(f"Warmup error: {e}")

start = time.time()
for _ in range(10):
    capture_screen_base64_old()
old_time = time.time() - start

start = time.time()
for _ in range(10):
    capture_screen_base64_new()
new_time = time.time() - start

print(f"Old Time: {old_time:.4f}s")
print(f"New Time: {new_time:.4f}s")
print(f"Speedup: {old_time/new_time:.2f}x")
