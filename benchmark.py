import time
import math
from typing import List
import random

def cosine_old(a: List[float], b: List[float]) -> float:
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

def cosine_new(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0
    # ⚡ Bolt Optimization: Use zip() instead of indexed lookups to avoid BINARY_SUBSCR overhead
    for val_a, val_b in zip(a, b):
        dot += val_a * val_b
        norm_a += val_a * val_a
        norm_b += val_b * val_b
    # ⚡ Bolt Optimization: Combine math.sqrt() calls to save one function call
    denom = math.sqrt(norm_a * norm_b)
    if denom == 0:
        return 0.0
    return dot / denom

vec_a = [random.random() for _ in range(1536)]
vec_b = [random.random() for _ in range(1536)]

start = time.time()
for _ in range(10000):
    cosine_old(vec_a, vec_b)
old_time = time.time() - start

start = time.time()
for _ in range(10000):
    cosine_new(vec_a, vec_b)
new_time = time.time() - start

print(f"Old time: {old_time:.4f}s")
print(f"New time: {new_time:.4f}s")
print(f"Improvement: {(old_time - new_time) / old_time * 100:.2f}%")
