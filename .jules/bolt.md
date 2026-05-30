## 2024-05-24 - Screen Capture Bottleneck
**Learning:** Writing raw screen captures to disk (PNG) and reading them back for resizing creates a severe I/O bottleneck. Converting `mss` screen captures directly to `PIL` Images in-memory using `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` correctly maps the BGRA raw bytes and avoids disk operations.
**Action:** Always process images in-memory (e.g., using `io.BytesIO`) when capturing screens to reduce latency and disk wear.
