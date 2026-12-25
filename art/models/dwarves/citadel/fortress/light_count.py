"""Triangles of the light Citadel by part: python3 light_count.py"""
import collections

import numpy as np

import light_shape

print("pixels a metre", round(light_shape.pack(), 1))
for name, m in (("finished", light_shape.finished()), ("stage 1", light_shape.stage(1)), ("stage 2", light_shape.stage(2))):
    co = m.arrays()[0]
    tri = 2 - (np.linalg.norm(co - np.roll(co, -1, 1), axis=2) < 1e-5).sum(1)
    parts = collections.Counter()
    for k, t in zip(m.kind, tri):
        parts[k] += int(t)
    print(name, tri.sum(), dict(parts))
