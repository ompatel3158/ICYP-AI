## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2024-07-18 - Avoid disk I/O for screen captures
**Learning:** Saving raw byte captures from screen recording tools like `mss` to disk as an intermediate step (e.g., to a temporary PNG file) before processing them in libraries like Pillow creates a massive disk I/O bottleneck and performance penalty, especially when operations occur frequently (like in an agent event loop).
**Action:** When handling raw byte buffers in python, process them entirely in memory. For `mss`, map the raw `.bgra` buffer into a PIL Image directly using `Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")`, and compress to JPEG into memory via `io.BytesIO()`. This improves capture latency significantly.
