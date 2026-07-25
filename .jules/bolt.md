## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2024-05-23 - In-Memory Screen Capture Optimization
**Learning:** Saving screen captures to disk before resizing and converting them to base64 creates a severe disk I/O bottleneck.
**Action:** Use `io.BytesIO` and `Image.frombytes` to keep the entire image processing pipeline in-memory.
