## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2024-07-15 - In-memory PIL conversion from MSS raw bytes
**Learning:** Writing rapid raw screen captures to disk (e.g., using `mss.tools.to_png`) prior to resizing for vision inference causes severe disk I/O bottlenecks. Converting `sct_img` directly with `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` correctly maps BGRA bytes in memory, skipping the disk completely.
**Action:** Always process screen captures completely in-memory using `BytesIO` and direct memory mapping to minimize latency when building visual pipelines.
