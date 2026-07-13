## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.
## 2024-05-18 - Avoid disk I/O in vision capture loop
**Learning:** Screen captures using `mss` were being written to disk as PNG files, read back with Pillow, resized, written to disk as JPEG, and read back again to encode to base64. This caused severe disk I/O bottlenecks in the vision control loop.
**Action:** Always process screen captures entirely in-memory using `io.BytesIO` and direct byte conversion `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')`.
