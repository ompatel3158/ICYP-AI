## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2025-01-20 - In-Memory Screen Capture Optimization
**Learning:** Avoid severe disk I/O bottlenecks when processing `mss` screen captures. Saving captures to PNG and re-reading to JPEG via disk was taking ~0.61s. Processing entirely in-memory using `io.BytesIO` and `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` reduced capture time by ~70% down to ~0.18s, a huge win for responsive vision agents.
**Action:** Always process image captures from `mss` or similar raw capture tools in memory instead of reading and writing intermediary files to disk.
