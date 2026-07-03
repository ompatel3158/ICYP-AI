## 2024-07-03 - Optimize Vector Similarities
**Learning:** Using `zip()` in Python loops over multiple arrays is significantly faster than indexed lookups to avoid `BINARY_SUBSCR` overhead. Also, combining mathematical operations like `math.sqrt()` reduces function call overhead.
**Action:** When calculating similarity or iterating over parallel arrays in hot loops, default to `zip()` and consolidate mathematical operations where algebraically equivalent.
