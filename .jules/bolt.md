## 2025-05-08 - [Optimize Cosine Similarity with LRU Cache]
**Learning:** The previous implementation in semantic_memory.py reparsed json embeddings and recalculated vector norms in python during cosine similarity computations for every document retrieved. This added O(n) repetitive, unoptimized calculations leading to slow search processing speeds.
**Action:** Used `functools.lru_cache` to cache parsed json arrays and the precomputed euclidean norm in memory, mapping the vector norms once and computing `q_norm` just once per search, thus mitigating redundant ops.
