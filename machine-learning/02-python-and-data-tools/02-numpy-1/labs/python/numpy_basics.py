"""Mama Put's plates as a NumPy array: its shape and type, and maths on every day at once."""
import time

import numpy as np

plates = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=6, dtype=int)

print("shape:", plates.shape, "| dtype:", plates.dtype, "| ndim:", plates.ndim)
print("first week:", plates[:7])
print("total:", plates.sum(), "| average:", plates.mean().round(1), "| from", plates.min(), "to", plates.max())

naira = plates * 1500                        # every day times 1,500, with no loop
print("takings, first week:", naira[:7].tolist())
print("takings, two years:", naira.sum(), "naira")
print("days of 100 plates or more:", (plates >= 100).sum())

big = np.tile(plates, 1000)                  # the two years repeated 1,000 times: 731,000 days
start = time.perf_counter()
slow = [p * 1500 for p in big.tolist()]      # plain Python: one number at a time
loop_s = time.perf_counter() - start
start = time.perf_counter()
fast = big * 1500                            # NumPy: the whole array in one go
numpy_s = time.perf_counter() - start
print(f"731,000 days: list {loop_s * 1000:.0f} ms, NumPy {numpy_s * 1000:.1f} ms, about {loop_s / numpy_s:.0f} times faster")
