## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2025-01-20 - Vision Control Screen Capture Optimization
**Learning:** The application acts as a local PC agent using `mss` to capture the screen at high frequency. Saving raw PNGs to disk and resizing them via disk read/writes introduced a severe performance bottleneck. Processing the screen captures entirely in-memory using `io.BytesIO` and direct conversion of `sct_img.bgra` to a PIL Image avoids these expensive disk I/O operations and speeds up the capture by about ~56%.
**Action:** When working with continuous image capture and processing, always handle the image transformations (resizing, formatting) entirely in-memory using `io.BytesIO` and avoid writing intermediary files to disk.
