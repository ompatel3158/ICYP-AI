
## 2024-05-18 - Semantic Memory Search Performance Improvement
**Learning:** During similarity searches, repeated deserialization (`json.loads`) of stored JSON embeddings from SQLite alongside recalculating the Euclidean norm of each retrieved vector caused significant performance bottlenecks in standard query loops over many records.
**Action:** Implemented caching for vector retrieval by parsing embeddings and pre-calculating their norms using `@functools.lru_cache`, returning a tuple. Inlined the dot product calculation to efficiently reduce redundant math operations when calculating cosine similarities against an already normalized query vector.
