
## 2024-05-18 - Fast Array Operations with zip()
**Learning:** In Python loops iterating over multiple arrays, using `zip()` is significantly faster (~25%) and more idiomatic than indexed lookups. Iterating over `zip(a, b)` avoids `BINARY_SUBSCR` execution overhead. Furthermore, repeated mathematical operations such as `math.sqrt()` can often be algebraically combined for additional speed boosts.
**Action:** When working with computationally heavy distance formulas like cosine similarity or other array-based iteration loops that process items pairwise, use `zip(a, b)` instead of looping via indices like `range(len(a))`.
