import time
import math
from typing import List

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

    for va, vb in zip(a, b):
        dot += va * vb
        norm_a += va * va
        norm_b += vb * vb

    denom = math.sqrt(norm_a * norm_b)
    if denom == 0:
        return 0.0

    return dot / denom

# generate vectors
a = [float(i) for i in range(1536)]
b = [float(1536 - i) for i in range(1536)]

t0 = time.time()
for _ in range(10000):
    cosine_old(a, b)
t1 = time.time()
old_time = t1 - t0

t0 = time.time()
for _ in range(10000):
    cosine_new(a, b)
t1 = time.time()
new_time = t1 - t0

print(f"Old: {old_time:.4f} s")
print(f"New: {new_time:.4f} s")
