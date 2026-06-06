## 2024-05-18 - Optimize Python Cosine Similarity loops
**Learning:** In purely Python vector arithmetic operations, indexing loops (`for i in range(n)`) incur massive `BINARY_SUBSCR` overhead. Combined `math.sqrt(a * b)` is also slightly faster than `math.sqrt(a) * math.sqrt(b)`.
**Action:** Use `zip(a, b)` iteration for iterating over parallel lists in Python instead of index lookups for immediate speedups. Keep an eye out for mathematical combinations.
