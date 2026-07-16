## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.

## 2025-01-20 - In-Memory Screen Capture Optimization
**Learning:** The application functions as a local PC agent that captures screen input using the 'mss' and 'Pillow' libraries. Image processing and transformations should be handled entirely in-memory (e.g., using 'io.BytesIO') to avoid severe disk I/O bottlenecks. When converting `mss` screen captures directly to `PIL` Images in-memory, use `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` to correctly map the BGRA raw bytes.
**Action:** Process screenshots and temporary images entirely in-memory using `PIL.Image.frombytes` and `io.BytesIO`, removing unnecessary disk writes and reads.
