## 2024-06-03 - Avoid severe disk I/O bottlenecks for images
**Learning:** Image processing and transformations should be handled entirely in-memory (e.g., using `io.BytesIO`) to avoid severe disk I/O bottlenecks. In `vision_control.py`, screen captures using `mss` were written to disk as PNGs before being re-read to scale.
**Action:** Always process image captures in memory. For `mss`, convert `sct_img` directly to a PIL image using `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')`.
