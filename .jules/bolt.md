## 2024-05-23 - Optimize Semantic Memory Cosine Similarity

**Learning:** When scanning an SQLite database sequentially fetching JSON vectors as text, repeated calls to `json.loads(emb_json)` and repeated math norm calculation (`math.sqrt(sum(v*v))`) are extremely slow. By implementing `@functools.lru_cache(maxsize=None)` to pre-calculate and cache the parsed JSON lists and norms directly off the JSON string as key, we avoid repeating work over identical rows fetched. It's critical to use `maxsize=None` to prevent cache thrashing when processing a sequence larger than the default cache size. This change cuts down query time significantly.

**Action:** In local embedding similarity loops that query a database, always look for opportunities to parse and calculate static properties of stored string embeddings *once*, caching by the exact string. Ensure cache size covers the working set (e.g., `maxsize=None` if memory permits) when looping over multiple repeated elements in order.
