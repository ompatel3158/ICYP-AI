## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2025-01-20 - In-Memory Screen Capture Optimization
**Learning:** Using `mss` to capture the screen directly to an in-memory `PIL` Image via `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` and compressing it via `io.BytesIO` is significantly faster (around 1.7x speedup) than saving the capture to a file on disk and reloading it.
**Action:** Avoid disk I/O bottlenecks by processing high-frequency data streams (like screen captures) entirely in-memory using `BytesIO`.
