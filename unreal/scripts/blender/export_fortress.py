"""Write the fortress Citadel for Unreal (T356): the finished building and the work that makes it.

    blender -b --factory-startup --python-exit-code 1 -P export_fortress.py -- <light.npz and tex of light_body.py> <pictures of light_bake.py> <WarlordsSpike/SourceArt/Citadel>

SM_Citadel.fbx is the light model. SM_CitadelSite.fbx is the same model cut in blocks that come one by one, with
the inside of its walls, and the crane, the scaffolding and the stock of going_up.py (second material). What a piece
does at which moment is in its texture coordinates, read by M_CitadelSite:
  1 start, end   2 path x, y   3 path z, duration (metres of the art, whose front is -Y; share of the work)
  tone alpha     what kind of piece it is (going_up.KINDS / 8)
building.json: size, lights, places on the picture, the crane.
WIDE is the width in the game: the 8 cells of 2 m of the rules. The art is 25 m wide.
"""
import json
import math
import os
import shutil
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "citadel", "fortress"))
import dress
import going_up as up
import light_body
import light_shape as light

SRC, WORKS, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
WIDE = float(os.environ.get("CITADEL_WIDE", 16))
SCALE = WIDE / 25
os.makedirs(OUT, exist_ok=True)

# name: x, y, radius at the foot and at the top of the wall, height of the wall, height of the top, thickness, pieces round, name in going_up, hours of the dome
BODY = {"keep": (0, 2.15, 5.65, 4.4, 5.25, 9, .9, 16, "keep", None), "west": (-5.26, 3.5, 2.42, 1.85, 5.0, 7, .55, 8, "west tower", (.768, .800)),
        "east": (5.13, 3.61, 2.42, 1.85, 4.6, 6.2, .55, 8, "east tower", (.752, .785)), "porch": (.01, -2.66, 1.72, 1.28, 4.6, 6, .42, 8, "gate tower", (.742, .772)),
        "forge": (-6.71, -1.53, 2.6, 2.3, 1.95, 4.1, .5, 10, "forge", (.650, .692)), "home": (6.7, -1.37, 2.5, 2.28, 1.85, 4, .5, 10, "quarters", (.655, .697)),
        "gateW": (-2.59, -10.69, 1.78, 1.40, 3.2, 4.3, .5, 8, "gatehouse -1", (.690, .722)), "gateE": (2.88, -10.69, 1.78, 1.40, 3.2, 4.3, .5, 8, "gatehouse 1", (.696, .728))}
HOLE = {"porch": (0, 24, 2.0), "forge": (32, 27, 1.7), "home": (-19, 18, 1.4)}  # No inner wall behind a door: angle, half width, top.
RING, RING_TOP, SECTORS, STEP = (0, .23), 2.02, 44, .70
LAY = up.LAY


def faced(p):
    """The art looks to -Y; the rules of the game want the front at +X, which is +X here too."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 1], p[..., 0], p[..., 2]], -1)


# ---------------------------------------------------------------- cutting
def split(t, tag, d):
    """Cuts triangles [n][3][values] along d = 0; d: a value for each corner. Pieces keep their tag."""
    d = np.where(np.abs(d) < 1e-4, 0, d)
    plus, minus = (d > 0).sum(1), (d < 0).sum(1)
    cut = (plus > 0) & (minus > 0)
    out, tags = [t[~cut]], [tag[~cut]]
    t, d, tag, plus = t[cut], d[cut], tag[cut], plus[cut]
    if not len(t):
        return out[0], tags[0]
    sign = np.where(plus == 1, 1, -1)  # The side with a single corner; a corner on the line counts to the other side.
    alone = np.argmax(d * sign[:, None] > 0, 1)
    turn = (alone[:, None] + np.arange(3)) % 3
    row = np.arange(len(t))[:, None]
    t, d = t[row, turn], d[row, turn]
    mix = lambda i: t[:, 0] + (t[:, i] - t[:, 0]) * np.clip(d[:, 0] / (d[:, 0] - d[:, i]), 0, 1)[:, None]
    p, q = mix(1), mix(2)
    for tri in ((t[:, 0], p, q), (p, t[:, 1], t[:, 2]), (p, t[:, 2], q)):
        tri = np.stack(tri, 1)
        big = np.linalg.norm(np.cross(tri[:, 1, :3] - tri[:, 0, :3], tri[:, 2, :3] - tri[:, 0, :3]), axis=1) > 1e-6
        out.append(tri[big])
        tags.append(tag[big])
    return np.concatenate(out), np.concatenate(tags)


def owner(t):
    """The part of the building each triangle belongs to."""
    c = t[..., :3].mean(1)
    x, y, z = c.T
    n = np.cross(t[:, 1, :3] - t[:, 0, :3], t[:, 2, :3] - t[:, 0, :3])
    flat = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9) > .75
    who = np.full(len(t), "keep", dtype="U8")
    far = np.hypot(x - RING[0], y - RING[1])
    free = lambda pad: np.hypot(x, y - 2.15) > 5.65 - 1.25 * np.clip(z / 5.25, 0, 1) + pad
    for k, reach in (("west", 2.65), ("east", 2.65), ("porch", 2.0), ("forge", 2.95), ("home", 2.95)):
        b = BODY[k]
        r = np.hypot(x - b[0], y - b[1])
        dome = np.hypot(r, (z - b[4]) * 1.1) < 2.12 if k in ("west", "east", "porch") else True
        who[(r < reach) & free(.03) & (z < b[5]) & ((z < b[4]) | dome)] = k
    who[(z < .40) & flat & (far < 10.6)] = "ground"
    who[far > 9.7] = "ring"
    who[(np.abs(x) < 1.8) & (y < -8.9)] = "arch"
    for k in ("gateW", "gateE"):
        b = BODY[k]
        who[(np.hypot(x - b[0], y - b[1]) < 2.12) & ((np.abs(x) > 1.35) | (z > 3.6))] = k
    return who


def waves(a, seed):
    return .5 + .3 * np.sin(2 * a + seed) + .2 * np.sin(5 * a + 2 * seed)


def wall_hours(z, a, name, top):
    """Start of the block whose foot is at height z: stage 1 and 2 stop at the heights of the approved stages."""
    one, two = (light.CUT[k].get(name, (.55, 1.25)[k - 1]) for k in (1, 2))
    h = z + STEP * .9 * waves(a, light.SEED[name])
    return np.interp(h, (0, one, one + .01, two, two + .01, top + STEP * .5), (up.FIRST[name], .288, .315, .548, .566, up.DONE[name] - LAY))


class Pieces:
    def __init__(self):
        self.rows = []

    def add(self, t, start, end=2.0, path=(0, 0, .45), dur=LAY, kind=0):
        n = len(t)
        wide = lambda v, *s: np.broadcast_to(np.asarray(v, float), (n, *s)).copy()
        self.rows.append((t, wide(start), wide(end), wide(path, 3), wide(dur), wide(kind)))

    def all(self):
        return [np.concatenate(c) for c in zip(*self.rows)]


def cut_round(t, x, y, n, turn=0.0):
    """Cuts in n sectors, and tells the sector of each piece and its middle angle."""
    tag = np.zeros(len(t))
    for k in range((n + 1) // 2 if n % 2 == 0 else n):
        a = turn + 2 * math.pi * k / n
        t, tag = split(t, tag, (t[..., 0] - x) * math.cos(a) + (t[..., 1] - y) * math.sin(a))
    c = t[..., :3].mean(1)
    a = np.arctan2(c[:, 0] - x, -(c[:, 1] - y))
    return t, (np.floor((a - turn) / (2 * math.pi / n)) + .5) * 2 * math.pi / n + turn


def cut_flat(t, heights):
    tag = np.zeros(len(t))
    for h in heights:
        t, tag = split(t, tag, t[..., 2] - h)
    return t, np.digitize(t[..., 2].mean(1), heights)


def levels(top):
    return np.arange(1, math.ceil(top / STEP)) * STEP


def quad(p, uv, n):
    """Two triangles of a quad, looking the way of n."""
    p, uv = np.asarray(p, float), np.asarray(uv, float)
    if np.cross(p[2] - p[0], p[3] - p[1]) @ n < 0:
        p, uv = p[::-1], uv[::-1]
    v = np.concatenate([p, np.broadcast_to(np.asarray(n, float), p.shape), uv], 1)
    return [v[[0, 1, 2]], v[[0, 2, 3]]]


def stone_uv(u0, u1, v0, v1):
    c = light.CHARTS[light.tops_chart()]
    at = lambda u, v: ((c.x + u * c.scale) / light.SIZE, (c.y + v * c.scale) / light.SIZE)
    return [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]


def inside(works, name):
    """Inner face and top of every block of a wall, so that a wall is as thick as it is while it grows."""
    x, y, foot, head, top, _, thick, n, up_name, _ = BODY[name]
    keep = BODY["keep"]
    r = lambda h: foot + (head - foot) * min(h / top, 1) - .05
    hs = [0, *levels(top), top]
    for j in range(n):
        a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        mid = (a0 + a1) / 2
        at = lambda a, q, h: (x + q * math.sin(a), y - q * math.cos(a), h)
        for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
            c = at(mid, r(h0) - thick / 2, h0)
            if name in ("west", "east", "porch") and math.hypot(c[0] - keep[0], c[1] - keep[1]) < 5.0 - .24 * h0:
                continue
            if name in HOLE and abs((math.degrees(mid) - HOLE[name][0] + 180) % 360 - 180) < HOLE[name][1] and h0 < HOLE[name][2]:
                continue
            u = (j * 1.31 + i * .7) % 5.5
            wide = min(r(h0) * (a1 - a0), 2.2)
            t = quad([at(a0, r(h0) - thick, h0), at(a1, r(h0) - thick, h0), at(a1, r(h1) - thick, h1), at(a0, r(h1) - thick, h1)], stone_uv(u, u + wide, .02, .62), np.array((-math.sin(mid), math.cos(mid), 0)))
            t += quad([at(a0, r(h1), h1 - .01), at(a1, r(h1), h1 - .01), at(a1, r(h1) - thick, h1 - .01), at(a0, r(h1) - thick, h1 - .01)], stone_uv(u, u + wide, .02, .97), np.array((0, 0, 1)))
            works.add(np.array(t), wall_hours(h0, mid, up_name, top))


def house(t):
    """The light model in pieces, and the inside of its walls."""
    done, works = Pieces(), Pieces()
    who = owner(t)
    for name, (x, y, foot, head, top, peak, thick, n, up_name, dome) in BODY.items():
        w, _ = cut_flat(t[who == name], np.r_[levels(top), top])
        w, a = cut_round(w, x, y, n)
        z = w[..., 2].mean(1)
        low = np.floor(np.minimum(z, top - .001) / STEP) * STEP
        wall = z < top
        done.add(w[wall], wall_hours(low, a, up_name, top)[wall])
        w, a, z = w[~wall], a[~wall], z[~wall]
        if name == "keep":
            r = np.hypot(*(w[..., :2].mean(1) - (x, y)).T)
            turn = (a % (2 * math.pi)) / (2 * math.pi)
            start = np.where(z < 6.0, .752 + .03 * (z - top) / .8 + .012 * turn, .800 + .055 * np.clip((6.2 - r) / 3.4, 0, 1) + .008 * turn)
            start = np.where((r < 2.6) & (z > 7.3), .872 + .02 * np.clip((z - 7.4) / 1.5, 0, 1) + .008 * turn, start)
            done.add(w, start, path=(0, 0, .5))
            continue
        w, i = cut_flat(w, top + (peak - top) * np.array((.18, .45, .72)))
        a = np.arctan2(*(w[..., :2].mean(1) - (x, y)).T * np.array((1, -1))[:, None])
        a = np.floor(a / (2 * math.pi / n)) / n + .5
        start = dome[0] + (dome[1] - dome[0]) * (i + a) / 4
        tall = (np.hypot(*(w[..., :2].mean(1) - (x, y)).T) < 1.0) & (w[..., 2].mean(1) > 3.9) & (name == "forge")
        start[tall] = .700 + .03 * (w[tall][..., 2].mean(1) - 3.9) / 2
        done.add(w, start, path=(0, 0, .35))
        inside(works, name)
    inside(works, "keep")
    # The ring: blocks up to the cap, then the cap from the gate to the back.
    w, _ = cut_flat(t[who == "ring"], np.r_[STEP, 2 * STEP, RING_TOP])
    w, a = cut_round(w, *RING, SECTORS)
    z = w[..., 2].mean(1)
    cap = z > RING_TOP
    low = np.minimum(np.floor(z / STEP), 2) * STEP
    done.add(w[~cap], wall_hours(low, a, "ring", RING_TOP)[~cap])
    done.add(w[cap], .695 + .055 * np.abs(a[cap]) / math.pi, path=(0, 0, .5))
    for j in range(SECTORS):
        a0, a1 = 2 * math.pi * j / SECTORS, 2 * math.pi * (j + 1) / SECTORS
        mid = (a0 + a1) / 2
        if abs((mid + math.pi) % (2 * math.pi) - math.pi) < .30:
            continue
        at = lambda a, q, h: (q * math.sin(a), RING[1] - q * math.cos(a), h)
        for i, h in enumerate((STEP, 2 * STEP, RING_TOP)):
            u = (j * 1.27 + i) % 5.5
            works.add(np.array(quad([at(a0, 12.0, h - .01), at(a1, 12.0, h - .01), at(a1, 10.6, h - .01), at(a0, 10.6, h - .01)], stone_uv(u, u + 1.3, .02, .97), np.array((0, 0, 1)))),
                      wall_hours(i * STEP, (mid + math.pi) % (2 * math.pi) - math.pi, "ring", RING_TOP))
    w, i = cut_flat(t[who == "arch"], np.r_[STEP, 2 * STEP, 3 * STEP, 2.7])
    done.add(w, np.where(w[..., 2].mean(1) > 2.7, .70, .60 + .02 * i), path=(0, 0, .4))
    w = t[who == "ground"]
    c = w[..., :3].mean(1)
    done.add(w, .010 + .032 * np.hypot(c[:, 0], c[:, 1]) / 12.5, path=(0, 0, 0), dur=.001)
    return done, works


def extras(t):
    """Fire at the end, then the banners."""
    p = Pieces()
    area = lambda k: (lambda u, v, b: (u > b[0]) & (u < b[2]) & (v > b[1]) & (v < b[3]))(*(t[..., 6:8].mean(1).T * light_body.SIZE), light_body.AREA[k])
    cloth = area("cloth") | area("band")
    x = t[..., 0].mean(1)
    p.add(t[~cloth], .925, path=(0, 0, 0), dur=.001)
    p.add(t[cloth], .966 + .004 * (x[cloth] > 0) + .004 * (t[cloth][..., 2].mean(1) > 2.4), path=(0, 0, 0), dur=.001)
    return p


def site(works):
    w = up.Works()
    up.LAID.clear()
    up.site(w)
    m = light.Mesh()  # The dome that was fitted together on the ground; its plates go up one by one.
    light.dome(m, "west dome", -14.4, -7.2, .62, 1.82, .82, 28, 6, brackets=0, kind="wood")
    h = up.dome_hours(m, 0, 1)
    w.add(m, .40 + .05 * h, .766 + .032 * h, path=(0, 0, .35))
    w.close()
    v = np.concatenate([w.co, w.no, w.uv], 2)
    for k in ((0, 1, 2), (0, 2, 3)):
        t = v[:, k]
        good = np.linalg.norm(np.cross(t[:, 1, :3] - t[:, 0, :3], t[:, 2, :3] - t[:, 0, :3]), axis=1) > 1e-6
        works.add(t[good], w.start[good], w.end[good], w.path[good], w.dur[good], w.kind[good])


# ---------------------------------------------------------------- files
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = 0.01
MATERIAL = [bpy.data.materials.new("Citadel"), bpy.data.materials.new("CitadelWorks")]


def to_object(name, t, slot=0, alpha=None, extra=()):
    me = bpy.data.meshes.new(name)
    n = len(t)
    me.from_pydata((faced(t[..., :3]).reshape(-1, 3) * 100 * SCALE).tolist(), [], np.arange(3 * n).reshape(-1, 3).tolist(), shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", t[..., 6:8].astype(np.float32).ravel())
    for i, uv in enumerate(extra):
        uv = np.repeat(np.array(uv, np.float32), 3, 0)
        uv[:, 1] = 1 - uv[:, 1]  # Unreal turns v round.
        me.uv_layers.new(name=f"Data{i + 1}").uv.foreach_set("vector", uv.ravel())
    tone = np.ones((3 * n, 4), np.float32)
    if alpha is not None:
        tone[:, 3] = np.repeat(alpha, 3)
    me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER").data.foreach_set("color", tone.ravel())
    for m in MATERIAL[:1] if not len(extra) else MATERIAL:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.broadcast_to(slot, n).astype(np.int32))
    no = faced(t[..., 3:6]).reshape(-1, 3)
    me.normals_split_custom_set((no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)).tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def hulls(name):
    """Simple shapes: units walk round them and the mouse finds them."""
    rings = [([(b[0] + b[2] * math.sin(a), b[1] - b[2] * math.cos(a), z) for z in (0, b[4]) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]) for b in BODY.values()]
    for a0, a1 in zip(*(lambda a: (a[:-1], a[1:]))(np.linspace(.27, 2 * math.pi - .27, 19))):
        rings.append([(q * math.sin(a), RING[1] - q * math.cos(a), z) for z in (0, 2.3) for a, q in ((a0, 10.6), (a0, 12.4), (a1, 12.4), (a1, 10.6))])
    out = []
    for i, co in enumerate(rings):
        n = len(co) // 2
        me = bpy.data.meshes.new("hull")
        me.from_pydata((faced(co) * 100 * SCALE).tolist(), [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
        out.append(bpy.data.objects.new(f"UCX_{name}_{i:02d}", me))
        bpy.context.scene.collection.objects.link(out[-1])
    return out


def write(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", use_tspace=True, colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
    for o in objects:
        bpy.data.objects.remove(o)


d = np.load(os.path.join(SRC, "light.npz"))
model = np.concatenate([d["co"], d["no"], d["uv"]], 2).astype(float)
write("SM_Citadel", [to_object("SM_Citadel", model), *hulls("SM_Citadel")])
light.pack()
side = model[..., 6].mean(1) > (min(a[0] for a in light_body.AREA.values()) - 8) / light_body.SIZE  # The column of banner, fire and iron.
done, works = house(model[~side])
done.rows += extras(model[side]).rows
site(works)
a, b = done.all(), works.all()
t, start, end, path, dur, kind = (np.concatenate(c) for c in zip(a, b))
slot = np.r_[np.zeros(len(a[0]), int), np.ones(len(b[0]), int)]
np.savez(os.path.join(SRC, "site.npz"), t=t, start=start, end=end, path=path, dur=dur, kind=kind, slot=slot)
data = (np.stack([start, np.minimum(end, 2)], 1), path[:, :2], np.stack([path[:, 2], dur], 1))
write("SM_CitadelSite", [to_object("SM_CitadelSite", t, slot, kind / 8, data), *hulls("SM_CitadelSite")])

# The smoke over the chimney of the forge: cards that the shader turns to the camera.
x, y, top = -6.71 * SCALE, -1.53 * SCALE, 5.85 * SCALE
puffs, phase = [], []
for i in range(10):
    puffs += quad([(x / SCALE - .1, y / SCALE, top / SCALE - .1), (x / SCALE + .1, y / SCALE, top / SCALE - .1), (x / SCALE + .1, y / SCALE, top / SCALE + .1), (x / SCALE - .1, y / SCALE, top / SCALE + .1)],
                  [(0, 0), (1, 0), (1, 1), (0, 1)], np.array((0, -1, 0)))
    phase += [(i / 10, 0)] * 2
MATERIAL.pop()
write("SM_CitadelSmoke", [to_object("SM_CitadelSmoke", np.array(puffs), 0, None, (phase,))])
for name in ("color", "normal", "orm", "glow"):
    shutil.copy(os.path.join(SRC, "tex", f"citadel_{name}.png"), os.path.join(OUT, f"T_Citadel_{name}.png"))
    if name != "glow":
        shutil.copy(os.path.join(WORKS, f"citadel_{name}.png"), os.path.join(OUT, f"T_CitadelWorks_{name}.png"))
area = lambda k: [[light_body.AREA[k][i] / light_body.SIZE, light_body.AREA[k][i + 1] / light_body.SIZE] for i in (0, 2)]
ax, (fx, fy, _) = dress.axes(dress.FORGE[2]), dress.FORGE
mouth = faced(np.array((fx, fy, 1.25)) + ax[2] * 3.0) * SCALE
info = {"scale": SCALE, "triangles": len(model), "siteTriangles": len(t), "flame": area("flame"), "banner": area("cloth"), "smoke": faced((x, y, top)).tolist(), "fire": {"forge": .925},
        "crane": {"mast": light.MAST.tolist(), "wheel": light.WHEEL.tolist(), "tip": light.TIP.tolist(), "cycle": up.CYCLE, "atStage": up.AT_STAGE, "stage1": up.STAGES[1], "pick": up.PICK},
        "lights": [{"kind": "forge", "position": [round(float(v), 3) for v in mouth], "strength": 0.6}]}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
bad = [n for n, v in (("start", start), ("end", end), ("path", path)) if not np.isfinite(v).all()]
print("EXPORT", json.dumps({"light": len(model), "site": len(t), "house pieces": len(a[0]), "area kept": round(float(np.linalg.norm(np.cross(a[0][:, 1, :3] - a[0][:, 0, :3], a[0][:, 2, :3] - a[0][:, 0, :3]), axis=1).sum()
      / np.linalg.norm(np.cross(model[:, 1, :3] - model[:, 0, :3], model[:, 2, :3] - model[:, 0, :3]), axis=1).sum()), 4), "bad": bad, "last start": float(start.max())}))
