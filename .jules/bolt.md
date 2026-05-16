## 2024-05-24 - JSON parsing and repeated math operations in SQLite loops
**Learning:** In local SQLite applications with JSON-encoded BLOBs/Text (like embedding vectors), repeatedly deserializing `json.loads` and calculating vector norms inside the fetch loop creates a severe performance bottleneck.
**Action:** Use `@functools.lru_cache` to cache parsed JSON and pre-calculated complex metrics (like Euclidean norms) outside the loop to drastically reduce computation time (measured ~4x speedup).
