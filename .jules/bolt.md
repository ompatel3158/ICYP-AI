## 2024-06-01 - Optimizing Cosine Similarity Calculations

**Learning:** When calculating dot products or distances over two lists in pure Python, iterating over `range(len(a))` and using index lookups (`a[i]`, `b[i]`) incurs significant `BINARY_SUBSCR` bytecode overhead. Replacing this with `zip(a, b)` can yield a measurable performance improvement (~25% speedup in local benchmarks). Combining multiple mathematical operations, such as calling `math.sqrt()` once on the product of two values rather than twice and multiplying the results, also contributes to faster execution.

**Action:** Look for `for i in range(...)` loops that access multiple arrays by index. Refactor them to use `zip()` for better idiomatic Python and performance. Consolidate mathematical function calls where mathematically equivalent.
