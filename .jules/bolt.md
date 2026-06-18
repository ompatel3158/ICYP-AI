## 2024-06-18 - Optimize cosine similarity computation
**Learning:** For safe performance optimizations in Python loops iterating over multiple arrays, using `zip()` is significantly faster and more idiomatic than indexed lookups (even aliased ones) to avoid `BINARY_SUBSCR` overhead. Mathematically combining operations like `math.sqrt(norm_a) * math.sqrt(norm_b)` into `math.sqrt(norm_a * norm_b)` also helps.
**Action:** Prioritize `zip()` when iterating over paired lists instead of `range(len())` index lookups for mathematical functions over vectors in hot paths.
