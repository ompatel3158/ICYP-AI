## 2024-06-29 - Optimize cosine similarity loop
**Learning:** Pure Python iterations over iterables using `zip()` are significantly faster than accessing lists via indices in a `range()` loop due to bypassing `__getitem__` overhead, and mathematical operations like `math.sqrt()` should be combined when possible.
**Action:** Use `zip()` instead of `range(len())` for iterating over multiple parallel lists in tight loops, especially for numerical operations.
