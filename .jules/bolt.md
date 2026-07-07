## 2024-05-19 - Optimize `_cosine` array looping
**Learning:** For performance optimizations in Python loops iterating over multiple arrays, using `zip()` is significantly faster and more idiomatic than indexed lookups. Additionally, mathematically combine operations like `math.sqrt()` where applicable.
**Action:** When implementing distance or vector operations, always prefer `zip(a, b)` over `range(len(a))` for speed and readability.
