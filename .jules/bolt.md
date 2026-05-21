## 2024-06-25 - Disk I/O bottleneck in screen capture
**Learning:** Writing intermediate files to disk for screen capture (using `mss` and `Pillow`) causes significant disk I/O bottlenecks and reduces performance.
**Action:** Image processing and transformations should be handled entirely in-memory using `io.BytesIO` and `Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")` to avoid this.
