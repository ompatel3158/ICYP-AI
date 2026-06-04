## 2024-06-04 - Semantic memory optimization
**Learning:** In python loops iterating over multiple arrays, mathematically combine operations like `math.sqrt()` and use `zip()` to avoid indexed lookups, which improves performance noticeably.
**Action:** Always prefer `zip()` over `range(len())` for iterating over multiple lists simultaneously in computation-heavy areas.

## 2024-06-04 - Vision capture optimization
**Learning:** Avoid disk I/O completely when capturing screens and processing images by converting raw bytes directly into Pillow images. `mss.tools.to_png` creates temporary files leading to significant read/write overhead.
**Action:** Use `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` when working with `mss` and `PIL` directly to bypass the disk.
