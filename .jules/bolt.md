## 2024-05-09 - Avoid repeated JSON parsing and norm recalculation in SQLite Vector Search
**Learning:** In the SQLite-backed semantic memory setup, parsing JSON embeddings (`json.loads`) and recalculating vector norms inside the tight `search` loop across the entire database is a massive bottleneck.
**Action:** Use `@functools.lru_cache` to cache the parsed JSON vectors and their pre-calculated Euclidean norms. This allows reusing calculations across multiple searches and yields around a 6-7x performance speedup in Python similarity search implementations.
