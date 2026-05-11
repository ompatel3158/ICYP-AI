## 2024-05-24 - [Optimize Semantic Memory with lru_cache for JSON parsing]
**Learning:** Parsing JSON embeddings and calculating their Euclidean norms inside a database retrieval loop introduces a significant, measurable performance bottleneck in Python.
**Action:** Always pre-calculate and cache constants inside tight loops. Use `@functools.lru_cache` to memoize the parsing of invariant strings (like JSON vectors from the DB) and their norm computations. This yielded a ~4x speedup on vector cosine similarity evaluations locally.
