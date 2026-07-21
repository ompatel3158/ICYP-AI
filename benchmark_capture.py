import timeit
import vision_control
import io
import mss
from PIL import Image
import base64
import config

def new_capture():
    with mss.mss() as sct:
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)

    img = Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')
    img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=80)

    return base64.b64encode(buffer.getvalue()).decode('utf-8')

print("Benchmarking...")
t_old = timeit.timeit(vision_control.capture_screen_base64, number=10)
t_new = timeit.timeit(new_capture, number=10)

print(f"Old: {t_old:.4f}s")
print(f"New: {t_new:.4f}s")
print(f"Improvement: {(t_old - t_new) / t_old * 100:.2f}%")
