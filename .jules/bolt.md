## 2024-06-25 - Avoid JSON Deserialization Bottlenecks in Memory Search
**Learning:** Storing embeddings as JSON strings in SQLite causes significant CPU bottlenecks during similarity search, as every row retrieved requires redundant `json.loads` and Euclidean norm math recalculations in Python for the same vectors.
**Action:** Use `@functools.lru_cache` to cache parsed JSON vectors and their pre-computed norms, avoiding repeated `O(N)` deserialization and math overhead when computing similarities over bounded datasets.
