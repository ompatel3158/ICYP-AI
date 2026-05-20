## 2024-05-20 - Unbounded LRU Cache for SQLite Sequential Scans
**Learning:** The `SemanticMemoryStore` in `src/semantic_memory.py` parses JSON embeddings and calculates norms sequentially for every row in the DB during a search. Standard bounded caches thrash immediately since the number of rows often exceeds the cache size during a full scan.
**Action:** When implementing caching for sequential database scans where identical data might be re-fetched (e.g. repeated searches against the same DB rows), use `functools.lru_cache(maxsize=None)` to ensure parsed data is retained across queries.
