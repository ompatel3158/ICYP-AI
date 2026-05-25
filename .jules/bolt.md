## 2024-05-24 - Eliminate Disk I/O in mss Screen Capture
**Learning:** Writing raw screen captures from `mss` to disk (via `mss.tools.to_png`) and re-reading them to process with Pillow is a severe performance bottleneck, adding significant disk I/O latency to the primary perception loop.
**Action:** Use `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` to convert the `mss` capture directly to a PIL image in memory. Use `io.BytesIO` to save the processed image to an in-memory buffer for base64 encoding, completely eliminating disk reads/writes.
