## 2024-05-14 - SemanticMemoryStore Cosine Math Bug

**Learning:** When optimizing vector math (like cosine similarity), be careful not to assume all vectors are guaranteed to be the exact same length. While optimizing `_cosine` to use pre-calculated norms instead of recalculating them dynamically, I inadvertently caused a bug where vectors of unequal lengths would have their dot product truncated to the shortest length, but then be divided by the *full* original length's norm, producing an invalid cosine similarity score outside the expected [-1, 1] bounds.

**Action:** When extracting mathematical operations (like `math.sqrt`) that occur over an iterating range (`min(len(a), len(b))`), verify whether the range limits might vary dynamically. Always preserve the original function's edge-case fallback logic exactly.
