## 2024-05-19 - Python Loop Optimization
**Learning:** In CPython, when looping over multiple arrays, using `zip()` to iterate over elements is measurably faster than iterating over an index range and accessing elements by index (`a[i]`). This is because it eliminates the `BINARY_SUBSCR` overhead.
**Action:** Use `zip()` for parallel iteration when iterating over multiple sequences instead of index lookups to optimize inner loops, particularly in mathematical operations.
