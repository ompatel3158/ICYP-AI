
## 2024-05-18 - Optimize Python vector math
**Learning:** In Python, iterating over multiple arrays simultaneously using `zip()` is noticeably faster (~25% in benchmarks) than manual indexed lookups `a[i]` and `b[i]`. It avoids the overhead of the `BINARY_SUBSCR` bytecode instruction on every iteration. Additionally, combining mathematical operations (e.g., `math.sqrt(x) * math.sqrt(y)` into `math.sqrt(x * y)`) reduces function call overhead.
**Action:** When implementing pure Python math operations on arrays or lists, prefer `zip()` over `range(len())` for iteration, and look for opportunities to factor out or combine mathematical operations like `sqrt` or `pow`.
