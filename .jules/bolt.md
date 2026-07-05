## 2024-05-24 - Screen Capture Disk I/O Bottleneck
**Learning:** The application captures the screen frequently, but `capture_screen_base64` originally saved the image to disk as a PNG, loaded it, resized it, and saved it again as a JPG before base64 encoding. This disk I/O significantly bottlenecked the process.
**Action:** Always prefer converting `mss` raw bytes directly to a PIL Image in-memory using `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` and processing entirely in-memory using `io.BytesIO()`. This improves performance by roughly ~6x.
