"""Every face the player can see looks outwards (T199): blender -b --python-exit-code 1 --python faces.py
Unreal draws one side of a face only; Blender draws both, so a face turned
inwards is seen as a hole only in the game. Rays from the height of the game
camera, from eight sides and from above, look for them."""
import math, os, sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shape, works

LIMIT = .004  # share of the rays; the last few are slits, blades of grass and hoops


def look(name, co, no, owner, limit=LIMIT, step=.13):
    co = np.asarray(co, float); tree = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(range(i, i + 4)) for i in range(0, len(co), 4)])
    up = np.asarray(no, float).reshape(-1, 4, 3).sum(1); hits, wrong = 0, {}
    views = [(math.radians(a), math.radians(38)) for a in range(0, 360, 45)] + [(0, math.radians(89))]
    centre = (co.min(0) + co.max(0)) / 2; reach = np.linalg.norm(co.max(0) - co.min(0)) / 2
    for turn, pitch in views:
        d = np.array((math.sin(turn) * math.cos(pitch), math.cos(turn) * math.cos(pitch), -math.sin(pitch)))
        right = np.array((math.cos(turn), -math.sin(turn), 0)); high = np.cross(right, d)
        for x in np.arange(-reach, reach, step):
            for y in np.arange(-reach, reach, step):
                face = tree.ray_cast(Vector(centre + right * x + high * y - d * 40), Vector(d))[2]
                if face is None: continue
                hits += 1
                if up[face] @ d > 1e-6: k = owner(face); wrong[k] = wrong.get(k, 0) + 1
    share = sum(wrong.values()) / max(hits, 1); worst = sorted(wrong.items(), key=lambda k: -k[1])[:6]
    print("ok  " if share < limit else "FAIL", f"{name}: {share:.2%} of {hits} rays meet the back of a face", worst); return share < limit


good = []
for level in (0, 1, 2):
    q = shape.finished(level); good.append(look(f"version {level}", q.co, q.no, lambda f: "all", .01 if level == 2 else LIMIT))  # the far one keeps only the fronts of its stones
pieces = works.everything()
for p in (.2, .45, .62, .85):
    co, no, who = [], [], []
    for i, k in enumerate(pieces):
        if k.start + k.dur <= p < k.end: co += list(k.q.co); no += list(k.q.no); who += [i] * (len(k.q.co) // 4)
    good.append(look(f"site at {p}", co, no, lambda f: (who[f], pieces[who[f]].kind)))
raise SystemExit(not all(good))
