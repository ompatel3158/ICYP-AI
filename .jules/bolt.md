## 2024-10-24 - Semantic Search Vector Norm Caching
**Learning:** Sequential database scans for vector similarity can be severely bottlenecked by repeated JSON deserialization and norm calculations for row embeddings.
**Action:** Use an unbounded `functools.lru_cache(maxsize=None)` keyed on the raw JSON string to cache parsed vectors and pre-calculated norms for memory stores querying a fixed set of rows repeatedly.
