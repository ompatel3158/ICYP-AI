## 2025-01-20 - Initialization
**Learning:** Initializing journal to document learnings.
**Action:** Use this journal for any surprising performance lessons.

## 2025-01-20 - Cosine Similarity Math Optimization
**Learning:** In Python, optimizing loops that iterate over multiple arrays (like in cosine similarity) by using `zip()` is about 27% faster than using indexed lookups (even aliased ones) because it avoids `BINARY_SUBSCR` overhead. Additionally, mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` reduces function call overhead.
**Action:** Use `zip()` when iterating over parallel lists and look for opportunities to combine math operations in hot loops.
## 2024-05-24 - Optimize mss screen captures in memory
**Learning:** Saving captured mss screen bytes to a PNG file and reading it back to downsize is a severe performance bottleneck. It causes 2 complete disk write/read cycles every time the agent needs to see the screen, doubling the capture time.
**Action:** When capturing with `mss`, bypass the disk entirely. Read directly using `Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')` and process using an `io.BytesIO` buffer. This saves disk I/O and prevents temp file leakage.
