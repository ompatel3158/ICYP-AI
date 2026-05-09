import json
import math
import time
import random

def _cosine_old(a, b):
    if not a or not b:
        return 0.0

    n = min(len(a), len(b))
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0

    for i in range(n):
        dot += a[i] * b[i]
        norm_a += a[i] * a[i]
        norm_b += b[i] * b[i]

    denom = math.sqrt(norm_a) * math.sqrt(norm_b)
    if denom == 0:
        return 0.0

    return dot / denom

import functools

@functools.lru_cache(maxsize=1024)
def _parse_and_norm(emb_json: str):
    vec = json.loads(emb_json)
    norm = math.sqrt(sum(v * v for v in vec))
    return vec, norm

def run_bench():
    # Generate 200 random vectors
    vectors = []
    for _ in range(200):
        vec = [random.random() for _ in range(128)]
        vectors.append(json.dumps(vec))

    q_vec = [random.random() for _ in range(128)]

    # Old way
    start = time.time()
    for _ in range(100): # simulate 100 queries
        for emb_json in vectors:
            vec = json.loads(emb_json)
            score = _cosine_old(q_vec, vec)
    old_time = time.time() - start

    # New way
    start = time.time()
    for _ in range(100): # simulate 100 queries
        q_norm = math.sqrt(sum(v * v for v in q_vec))
        for emb_json in vectors:
            vec, vec_norm = _parse_and_norm(emb_json)
            if q_norm == 0 or vec_norm == 0:
                score = 0.0
            else:
                n = min(len(q_vec), len(vec))
                dot = sum(q_vec[i] * vec[i] for i in range(n))
                score = dot / (q_norm * vec_norm)
    new_time = time.time() - start

    print(f"Old time: {old_time:.4f}s")
    print(f"New time: {new_time:.4f}s")

run_bench()
