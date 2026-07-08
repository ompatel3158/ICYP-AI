import timeit
import random

def cosine_old(a, b):
    if not a or not b:
        return 0.0
    import math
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

def cosine_new(a, b):
    if not a or not b:
        return 0.0
    import math
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0
    for val_a, val_b in zip(a, b):
        dot += val_a * val_b
        norm_a += val_a * val_a
        norm_b += val_b * val_b
    denom = math.sqrt(norm_a * norm_b)
    if denom == 0:
        return 0.0
    return dot / denom

a = [random.random() for _ in range(1536)]
b = [random.random() for _ in range(1536)]

n_runs = 10000

t_old = timeit.timeit(lambda: cosine_old(a, b), number=n_runs)
t_new = timeit.timeit(lambda: cosine_new(a, b), number=n_runs)

print(f"Old: {t_old:.4f}s")
print(f"New: {t_new:.4f}s")
print(f"Improvement: {(t_old - t_new) / t_old * 100:.2f}%")
