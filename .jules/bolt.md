## 2024-06-14 - Python Loop Optimization with zip()
**Learning:** In pure Python calculations (like cosine similarity), iterating over multiple arrays with explicit index lookups (`a[i] * b[i]`) incurs significant `BINARY_SUBSCR` overhead. Using `zip(a, b)` eliminates this lookup overhead and performs faster.
**Action:** When optimizing tight numerical loops in Python without NumPy, always prefer `zip()` over indexed access.
