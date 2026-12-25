"""Real stone for the smooth walls of a Tripo model, taken from its own good walls (T329).

    python3 stone_transfer.py <in.glb> <out.glb> [<dir for check strips>]

model/body v002 (Tripo) has the look the owner wants, but the lower half of the walls inside the yard came
out smooth. Every round wall is rolled out flat; the smooth part is filled with pieces of the outer wall
(colour, relief, roughness), joined along the darkest line between them, SCALE times larger. The points of
the mesh move with the relief and the normal picture gives the rest. All else stays: roof, domes, doors,
iron, ground. Plain numpy. Metres after `frame`: front -Y, up +Z, ground 0, 25 m wide.
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1:3]
CHECK = sys.argv[3] if len(sys.argv) > 3 else None
# name: x, y, radius at the foot (negative: seen from inside), radius at the top, height, angle of the seam (hidden there)
BODIES = {
    "keep": (0, 2.15, 5.65, 4.4, 5.4, -105), "west": (-5.26, 3.5, 2.42, 1.8, 5.3, 76), "east": (5.13, 3.61, 2.42, 1.75, 5.0, -78),
    "porch": (.01, -2.66, 1.72, 1.25, 4.8, 180), "forge": (-6.71, -1.53, 2.6, 2.3, 2.2, 145), "home": (6.7, -1.37, 2.5, 2.25, 2.0, -121),
    "gateW": (-2.59, -10.69, 1.75, 1.43, 3.4, -111), "gateE": (2.88, -10.69, 1.75, 1.43, 3.4, 115),
    "ringin": (0, .23, -10.4, -10.7, 2.5, 0), "ringout": (0, .23, 12.4, 12.2, 2.5, 180)}
PPM = 100          # Pixels per metre of the rolled out walls.
# The stones of the outer wall come in this much larger ("a bit thicker", owner, 2026-12-25): towers and keep, low walls.
SCALES = {k: 1.35 if k in ("keep", "west", "east", "porch") else 1.2 for k in BODIES}
BLOCK, OVER = 110, 36  # Size and overlap of the pieces, in pixels.
SLOPE = .7         # Strength of the relief in the normal picture.
DEEP, HIGH = .035, .045  # Most the points of the mesh move, in metres.
rng = np.random.default_rng(329)

# Highest place to look for smooth wall.
TOP = {"keep": 5.0, "west": 5.0, "east": 4.4, "porch": 4.4, "forge": 1.95, "home": 1.7, "gateW": 3.05, "gateE": 3.05, "ringin": 1.85}
# Dressed frames that stay: angle, bottom, half width with frame, start of the arch, top with frame; half width of the opening.
FRAMES = {
    "porch": [(0, 0, .92, 1.6, 2.6, .56), (0, 3.15, .30, 3.75, 4.16, .17)],
    "keep": [(a, 3.88, .37, 4.55, 5.0, 0) for a in (-70, -38, 38.5, 65)],
    "east": [(90, 0, .78, 1.5, 2.32, .42)],
    "forge": [(32, 0, 1.24, .55, 1.84, .86)],
    "home": [(-19, 0, .90, .62, 1.62, .56)],
    "gateW": [(90, 0, 1.02, 2.0, 3.1, 0)], "gateE": [(-90, 0, 1.02, 2.0, 3.1, 0)]}


# ---------------------------------------------------------------- small picture tools
def box(a, r, axis):
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis, dtype=np.float64)
    n = a.shape[axis]
    return np.float32((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis) - np.take(c, np.arange(n), axis)) / (2 * r + 1))


def blur(a, r):
    for _ in range(2):
        a = box(box(a, r, 0), r, 1)
    return a


def mean_near(a, ok, r):
    """Blur that only counts the good pixels."""
    w = blur(ok.astype(np.float32), r)
    b = blur(a * (ok[..., None] if a.ndim == 3 else ok), r)
    return b / np.maximum(w[..., None] if a.ndim == 3 else w, 1e-3)


def grow(ok, r):
    return blur_once(ok, r) > 1e-4


def blur_once(ok, r):
    return box(box(ok.astype(np.float32), r, 0), r, 1)


def fill(a, ok, n):
    a, ok = a.copy(), ok.copy()
    for _ in range(n):
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            o = np.roll(ok, sh, ax) & ~ok
            a[o] = np.roll(a, sh, ax)[o]
            ok = ok | o
    return a, ok


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def look(a, x, y):
    """Bilinear."""
    x, y = np.clip(x, 0, a.shape[1] - 1.001), np.clip(y, 0, a.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = (x - i), (y - j)
    if a.ndim == 3:
        u, v = u[:, None], v[:, None]
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


# ---------------------------------------------------------------- the file
raw = open(SRC, "rb").read()
n = struct.unpack("<I", raw[12:16])[0]
doc, blob = json.loads(raw[20:20 + n]), bytearray(raw[28 + n:])
prim = doc["meshes"][0]["primitives"][0]
assert len(doc["meshes"]) == 1 and len(doc["meshes"][0]["primitives"]) == 1


def read(k):
    a = doc["accessors"][k]
    v = doc["bufferViews"][a["bufferView"]]
    kind = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5120: "<i1"}[a["componentType"]]
    size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]] * int(kind[-1])
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    b = np.ndarray((a["count"], size), np.uint8, blob, o, (v.get("byteStride", size), 1))
    b = np.frombuffer(b.tobytes(), kind).reshape(len(b), -1)
    return np.float32(b / 127) if kind == "<i1" else b


pos, nor, tan, uv = (read(prim["attributes"][k]).astype(np.float32) for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"))
tri = read(prim["indices"]).reshape(-1, 3).astype(np.int64)
TURN = np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], np.float32)  # File axes (gate +X, up +Y) -> front -Y, up +Z.
size = 25 / np.ptp(pos @ TURN.T, axis=0)[0]
low = (pos @ TURN.T).min(0)[2]
co, no = pos @ TURN.T, unit(nor @ TURN.T)
co = np.float32((co - np.float32((0, 0, low))) * size)
mat = doc["materials"][prim["material"]]
IMG = {"color": mat["pbrMetallicRoughness"]["baseColorTexture"]["index"], "orm": mat["pbrMetallicRoughness"]["metallicRoughnessTexture"]["index"],
       "normal": mat["normalTexture"]["index"]}
IMG = {k: doc["textures"][v]["source"] for k, v in IMG.items()}
pics = {}
for k, i in IMG.items():
    v = doc["bufferViews"][doc["images"][i]["bufferView"]]
    pics[k] = np.array(Image.open(io.BytesIO(bytes(blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]))).convert("RGB"))
N = pics["color"].shape[0]

# ---------------------------------------------------------------- rolling out
class Wall:
    def __init__(self, name):
        self.name = name
        self.x, self.y, f, t, self.high, self.seam = BODIES[name]
        self.sign, self.foot, self.top = np.sign(f), abs(f), abs(t)
        self.mean = (self.foot + self.top) / 2

    def polar(self, p):
        a = np.degrees(np.arctan2(p[:, 0] - self.x, -(p[:, 1] - self.y)))
        a = (a - self.seam) % 360  # 0 at the seam.
        return a, p[:, 2], np.hypot(p[:, 0] - self.x, p[:, 1] - self.y)

    def frame(self, p):
        out = np.stack([p[:, 0] - self.x, p[:, 1] - self.y, np.zeros(len(p))], 1)
        out = unit(out) * self.sign
        up = np.broadcast_to((0., 0., 1.), out.shape)
        return np.cross(up, out), up, out

    def mine(self, p, n):
        """The points that lie on this wall."""
        d2 = (p[:, 0] - self.x) ** 2 + (p[:, 1] - self.y) ** 2
        near = np.nonzero((d2 > (min(self.foot, self.top) - .5) ** 2) & (d2 < (max(self.foot, self.top) + .5) ** 2) & (p[:, 2] < self.high + .2) & (p[:, 2] > -.05))[0]
        q = p[near]
        r = self.foot + (self.top - self.foot) * np.clip(q[:, 2] / self.high, 0, 1)
        return near[(np.abs(self.polar(q)[2] - r) < .5) & ((self.frame(q)[2] * n[near]).sum(1) > .35)]

    def xy(self, a, h, ppm):
        s = a / 360 * 2 * np.pi * self.mean
        if self.sign < 0:
            s = 2 * np.pi * self.mean - s
        return s * ppm, (self.high + .2 - h) * ppm

    def roll(self, ppm):
        use = self.use = self.mine(P, face)
        a, h, d = self.polar(P[use])
        H, L = int((self.high + .2) * ppm), int(2 * np.pi * self.mean * ppm)
        x, y = self.xy(a, h, ppm)
        x, y = np.clip(x.astype(int), 0, L - 1), np.clip(y.astype(int), 0, H - 1)
        r, u, o = self.frame(P[use])
        n = W[use]
        lit = np.stack([(n * r).sum(1), (n * u).sum(1), (n * o).sum(1)], 1)
        v = np.concatenate([col[use], (d * self.sign)[:, None], lit[:, :2] / np.maximum(lit[:, 2:], .25), orm[use][:, :2]], 1)
        im, cnt = np.zeros((H * L, 8)), np.bincount(y * L + x, minlength=H * L)
        for k in range(8):
            im[:, k] = np.bincount(y * L + x, v[:, k], H * L)
        im = (im / np.maximum(cnt, 1)[:, None]).reshape(H, L, 8).astype(np.float32)
        im, ok = fill(im, cnt.reshape(H, L) > 0, 3)
        if ppm > PPM:  # Finer than the picture: no steps between its pixels.
            im = np.where(ok[..., None], mean_near(im, ok, 1), im)
        self.ppm, self.im, self.ok = ppm, im, ok
        self.h = self.high + .2 - (np.arange(H) + .5) / ppm
        # Relief and slope without the shape of the wall itself.
        for k in (3, 4, 5):
            im[..., k] -= mean_near(im[..., k], ok, int(.45 * ppm))
        im[..., 3] = np.clip(im[..., 3], -.12, .15)
        g = im[..., :3]
        stone = self.stone = ok & (g[..., 1] > g[..., 0] - 3) & (g[..., 1] > g[..., 2] + 5) & (g.mean(2) > 45)  # Not iron, wood, holes.
        if self.name == "ringout":  # The ledge over the foot runs round the whole wall; only the stones are wanted.
            r_, m = int(1.5 * ppm), stone.astype(np.float32)
            share = np.maximum(box(box(m, r_, 1), 1, 0), .05)
            for k in (3, 4, 5):
                im[..., k] -= box(box(im[..., k] * m, r_, 1), 1, 0) / share
            row = box(box(g.mean(2) * m, r_, 1), 1, 0) / share
            im[..., :3] *= np.clip(mean_near(row, stone, int(.25 * ppm)) / np.maximum(row, 20), .8, 1.35)[..., None]
        light = g.mean(2)
        fine = np.abs(light - blur(light, max(2, int(.06 * ppm)))) + 40 * np.hypot(im[..., 4], im[..., 5]) * .5
        self.busy = mean_near(fine, self.stone, int(.17 * ppm))
        return self


# ---------------------------------------------------------------- where every pixel of the pictures lies on the model
px = np.stack([uv[tri][..., 0] * N - .5, uv[tri][..., 1] * N - .5], -1).astype(np.float64)
lo, hi = np.ceil(px.min(1) - 1e-6).astype(int), np.floor(px.max(1) + 1e-6).astype(int)
wide = (hi - lo + 1).max(1)
a, b, c = px[:, 0], px[:, 1], px[:, 2]
det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
tid, bar, prev = np.full((N, N), -1, np.int32), np.zeros((N, N, 2), np.float32), 0
for s in (2, 4, 6, 8, 12, 16, 24, 32, 64, 128, 256, 512, N):
    ids, prev = np.nonzero((wide > prev) & (wide <= s) & (np.abs(det) > 1e-9))[0], s
    oy, ox = [v.ravel() for v in np.meshgrid(np.arange(s), np.arange(s), indexing="ij")]
    step = max(1, int(1e6 // s ** 2))
    for i in range(0, len(ids), step):
        t = ids[i:i + step]
        x, y = lo[t, 0:1] + ox, lo[t, 1:2] + oy
        dx, dy = x - a[t, 0:1], y - a[t, 1:2]
        v = (dx * (c[t, 1] - a[t, 1])[:, None] - dy * (c[t, 0] - a[t, 0])[:, None]) / det[t][:, None]
        w = (dy * (b[t, 0] - a[t, 0])[:, None] - dx * (b[t, 1] - a[t, 1])[:, None]) / det[t][:, None]
        k, j = np.nonzero((v >= -1e-4) & (w >= -1e-4) & (v + w <= 1.0001) & (x >= 0) & (y >= 0) & (x < N) & (y < N))
        tid[y[k, j], x[k, j]] = t[k]
        bar[y[k, j], x[k, j], 0], bar[y[k, j], x[k, j], 1] = v[k, j], w[k, j]
cover = tid >= 0
near = np.zeros(len(tri), bool)  # Only the triangles of the walls are read: the rest of the model is not touched.
side = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
side, mid = unit(side), co[tri].mean(1)
point = np.zeros(len(co), bool)
for w in map(Wall, BODIES):
    near[w.mine(mid, side)] = True
    point[w.mine(co, no)] = True
near |= point[tri].any(1)
on = cover & near[tid]
corner = tri[tid[on]]
weight = np.stack([1 - bar[on].sum(1), bar[on][:, 0], bar[on][:, 1]], 1).astype(np.float32)


def inside(values, of=None):
    """A value of the corners at every pixel."""
    k = corner if of is None else corner[of]
    w = weight if of is None else weight[of]
    return sum(values[k[:, i]] * w[:, i:i + 1] for i in range(3))


def across(no):
    """Tangent and bitangent of the points, at right angles to these normals."""
    t = tan[:, :3] @ TURN.T
    t = unit(t - no * (t * no).sum(1, keepdims=True))
    return t, np.cross(no, t) * np.sign(tan[:, 3:])


T, B = across(no)
P = inside(co)
Nm = unit(inside(no))
face = side[tid[on]]
bump = np.float32(pics["normal"][on] / 127.5 - 1)
W = unit(inside(T) * bump[:, :1] + inside(B) * bump[:, 1:2] + Nm * bump[:, 2:])  # Normal as it is lit now.
col, orm = pics["color"][on].astype(np.float32), pics["orm"][on].astype(np.float32)
print("pixels read", on.mean(), flush=True)


def pic(a):
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


sources = {v: [Wall(k).roll(PPM * v) for k in ("ringout", "keep", "gateW", "west")] for v in sorted(set(SCALES.values()))}
targets = {k: Wall(k).roll(PPM) for k in TOP}
if CHECK:
    for w in targets.values():
        pic(w.im[..., :3]).save(f"{CHECK}/{w.name}-now.png")
        pic(w.busy * 8 * w.stone).save(f"{CHECK}/{w.name}-busy.png")
    print({w.name: np.round(np.percentile(w.busy[w.stone], (5, 25, 50, 75, 95)), 1).tolist() for w in targets.values()})


# ---------------------------------------------------------------- what is filled
# Under this line (angle from the front, height) a wall is filled from the ground up; above it only smooth spots are.
LINE = {"keep": [(-180, 2.5), (-100, 2.5), (-99, 5.1), (-84, 5.1), (-83, 2.5), (-70, 2.7), (-60, 3.45), (-46, 3.5), (-44, 4.05), (-24, 4.1), (-21, 5.1), (17, 5.1), (20, 3.45), (58, 3.45), (64, 2.9), (80, 2.5), (84, 2.5), (85, 5.1), (100, 5.1), (101, 2.5), (180, 2.5)],
        "west": [(-180, 2.45), (180, 2.45)], "east": [(-180, 2.45), (180, 2.45)],
        "porch": [(-180, 4.0), (-75, 3.9), (-50, 3.3), (-32, 3.2), (24, 3.1), (30, 2.8), (45, 2.9), (75, 3.5), (180, 3.6)],
        "forge": [(-180, 1.95), (180, 1.95)], "home": [(-180, 1.7), (180, 1.7)], "ringin": [(-180, 1.68), (180, 1.68)],
        "gateW": [(-180, 3.1), (-125, 3.1), (-124, 0), (44, 0), (45, 3.1), (180, 3.1)],
        "gateE": [(-180, 3.1), (-45, 3.1), (-44, 0), (124, 0), (125, 3.1), (180, 3.1)]}


def around(w):
    """Angle from the front of each column."""
    a = (np.arange(w.im.shape[1]) + .5) / w.im.shape[1] * 360
    a = 360 - a if w.sign < 0 else a
    return (a + w.seam + 180) % 360 - 180


def dressed(w):
    """Frames of doors and windows: 0 none, 1 frame, 2 opening; and the joints of their stones."""
    zone, joint = np.zeros(w.ok.shape, np.uint8), np.zeros(w.ok.shape, np.float32)
    for a, bottom, half, spring, top, hole in FRAMES.get(w.name, ()):
        x = ((around(w) - a + 180) % 360 - 180) / 180 * np.pi * w.mean
        h = w.h[:, None]
        rise = top - spring
        e = np.where(h > spring, np.hypot(x / half, (h - spring) / rise), np.abs(x) / half)
        on_ = (e < 1) & (h > bottom)
        zone[on_] = 1
        if hole:
            thick = half - hole
            e2 = np.where(h > spring, np.hypot(x / hole, (h - spring) / (rise - thick)), np.abs(x) / hole)
            zone[on_ & (e2 < 1)] = 2
            turn = np.where(h > spring, np.arctan2(np.maximum(h - spring, 0), np.abs(x)) * (half + rise) / 2 * .9, h - spring)
            d = np.abs((turn / .27 + .5) % 1 - .5) * .27
            joint = np.where(on_ & (e2 > 1.04), np.maximum(joint, np.clip(1 - d / .016, 0, 1)), joint)
    return zone, joint


def noise(shape, r):
    a = blur(np.float32(rng.random(shape)), r)
    return (a - a.mean()) / a.std()


def wanted(w):
    a, h = around(w), w.h[:, None]
    line = np.interp(a, *zip(*LINE[w.name]))[None] + (.05 if w.high > 4 else .012) * noise(w.ok.shape, 12)
    want = h < line
    if w.name in ("keep", "west", "east"):
        want |= (w.busy < 7.5) & w.stone & (h < TOP[w.name]) & ~grow(~w.ok, 12)
        want = blur_once(want, 9) > .5
    if w.name == "keep":  # The iron band at the back.
        band = (h > 1.72) & (h < 2.24) & (np.abs(a)[None] > 95)
        want &= ~(band & (blur_once(w.im[..., 0] > w.im[..., 1] - 3, 4) > .5))
    if w.name == "ringin":  # The posts.
        row = (w.h > .9) & (w.h < 1.4)
        c = w.im[row][..., :3].mean(0)
        post = (box((c[:, 0] > c[:, 1] - 1).astype(np.float32)[None], 4, 1) > .3)[0]
        want &= ~post[None] & (np.abs(a)[None] > 17)
    want &= dressed(w)[0] == 0
    return want & grow(w.ok, 6)


def feature(im):
    return np.concatenate([im[..., :3] / 22, im[..., 3:4] * 14, im[..., 4:6] * 1.6], -1)


def tables(w):
    bad = blur_once(~w.stone, 3) > .55
    black = blur_once(w.im[..., :3].mean(2) < 38, 2) > .5  # Edges of openings and posts.
    good = w.ok & ~grow(bad | black, 3) & (w.busy > 10.5)
    if w.name == "keep":
        good &= w.h[:, None] > 2.45
    if w.name in ("west", "east"):
        good &= w.h[:, None] > 2.3
    s = np.cumsum(np.cumsum(np.pad((~good).astype(np.int32), ((1, 0), (1, 0))), 0), 1)
    n = s[BLOCK:, BLOCK:] - s[:-BLOCK, BLOCK:] - s[BLOCK:, :-BLOCK] + s[:-BLOCK, :-BLOCK]
    y, x = np.nonzero(n[::3, ::3] < .05 * BLOCK ** 2)
    y, x = y * 3, x * 3
    return feature(w.im), y, x, np.zeros(len(y), np.float32)


def seam(err):
    """Cheapest path from the top row to the bottom row; True on its right."""
    c = err.copy()
    for i in range(1, len(c)):
        p = np.pad(c[i - 1], 1, constant_values=np.inf)
        c[i] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    j, out = int(c[-1].argmin()), np.zeros(c.shape, bool)
    for i in range(len(c) - 1, -1, -1):
        out[i, j + 1:] = True
        if i:
            k = np.arange(max(j - 1, 0), min(j + 2, c.shape[1]))
            j = int(k[c[i - 1, k].argmin()])
    return out


def lay(w, want):
    """Pieces of the good walls over the wanted places of a wall."""
    im, have = w.im.copy(), w.ok & ~want
    H, L = have.shape
    scale = SCALES[w.name]
    step, foot = BLOCK - OVER, w.name[:4] != "gate"
    floor = int(np.nonzero(w.h > .02)[0].max()) + 1
    for y in sorted(range(floor - BLOCK, -BLOCK, -step)):
        y0 = max(y, 0)
        for x0 in range(0, L, step):
            x0 = min(x0, L - BLOCK)
            sl = np.s_[y0:y0 + BLOCK, x0:x0 + BLOCK]
            todo = want[sl] & ~have[sl]
            if todo.sum() < 30:
                continue
            hv, f = have[sl], feature(im[sl])
            low_ = w.h[y0 + BLOCK - 1]  # Height of the lower edge.
            best = []
            for k, (src, (ft, ys, xs, used)) in enumerate(zip(sources[scale], TABLES[scale])):
                hs = src.h[np.minimum(ys + BLOCK - 1, len(src.h) - 1)] * scale
                if foot and low_ < .77 * scale:
                    ids = np.nonzero(np.abs(hs - low_) < .07)[0] if src.name == "ringout" else []
                else:
                    ids = np.nonzero(hs > (.77 * scale if src.name == "ringout" else 0))[0]
                if not len(ids):
                    continue
                ids = rng.choice(ids, min(len(ids), 1400 if src.name == "ringout" else 500), replace=False)
                yy, xx = np.nonzero(hv)
                pick = rng.choice(len(yy), min(len(yy), 700), replace=False) if len(yy) else np.zeros(0, int)
                d = ft[ys[ids][:, None] + yy[pick], xs[ids][:, None] + xx[pick]] - f[yy[pick], xx[pick]] if len(pick) else np.zeros((len(ids), 1, 6))
                e = (d ** 2).sum(2).mean(1) + used[ids] + rng.random(len(ids)) * .15
                i = e.argmin()
                best.append((e[i], k, ids[i]))
            _, k, i = min(best)
            src, (ft, ys, xs, used) = sources[scale][k], TABLES[scale][k]
            q = np.s_[ys[i]:ys[i] + BLOCK, xs[i]:xs[i] + BLOCK]
            used += 3 * np.exp(-((ys - ys[i]) ** 2 + (xs - xs[i]) ** 2) / (2 * 60 ** 2))
            err = ((ft[q] - f) ** 2).sum(2) * hv
            new = np.ones((BLOCK, BLOCK), bool)
            if hv[:, :OVER].mean() > .2:
                new[:, :OVER] &= seam(err[:, :OVER])
            if hv[:OVER].mean() > .2:
                new[:OVER] &= seam(err[:OVER].T).T
            new = (new | ~hv) & want[sl]
            soft = np.where(hv, np.clip(blur_once(new, 2), 0, 1) * want[sl], new)[..., None]
            im[sl] = im[sl] * (1 - soft) + src.im[q] * soft
            have[sl] |= want[sl]
    return im


def finish(w, want, new):
    """Shade of the old wall at large scale, joints that fade here and there, moss near the ground."""
    old, H = w.im, w.h[:, None]
    lum = lambda a: a[..., :3].mean(-1)
    shade = mean_near(lum(old), w.ok & want, 30) / 92
    lit = np.clip(shade, .72, 1.08) / np.maximum(mean_near(lum(new), want, 60) / 96, .5)
    c = new.copy()
    plain = mean_near(c, want | w.ok, 9)
    worn = np.clip(.06 + .28 * noise(want.shape, 45), 0, .45)[..., None]  # The reference: courses show, then fade.
    c[..., :6] = c[..., :6] * (1 - worn) + plain[..., :6] * worn
    c[..., :3] *= np.clip(lit, .7, 1.25)[..., None]
    moss = np.clip(.75 - H / 1.1, 0, 1) * np.clip(.45 + .5 * noise(want.shape, 22), 0, 1) + .5 * np.clip(noise(want.shape, 40) - 1.1, 0, 1)
    moss = np.clip(moss, 0, .55)[..., None]
    c[..., :3] = c[..., :3] * (1 - moss) + lum(c)[..., None] * np.float32((.92, 1.04, .62)) * .9 * moss
    c[..., :3] = c[..., :3] * 1.45 - .45 * blur(c[..., :3], 5)  # The larger stones lost some of their edge.
    c[..., :3] *= 1 + .012 * noise(want.shape, 1)[..., None]
    # Relief of the stones only, not the ledge over the foot of the outer wall; none beside frames, bands and edges.
    c[..., 3] -= mean_near(c[..., 3], want, 28)
    calm = np.clip(1 - blur((~want).astype(np.float32), 9) * 4, 0, 1)
    c[..., 3] = np.clip(c[..., 3] * SCALES[w.name], -DEEP, HIGH) * calm
    s = c[..., 4:6] - mean_near(c[..., 4:6], want, 28)
    c[..., 4:6] = SLOPE * s / np.maximum(1, np.linalg.norm(s, axis=2, keepdims=True) / .7)
    soft = np.clip(blur_once(want, 4) * 1.6 - .3, 0, 1) * want
    soft = soft * np.clip((H - .03 - .04 * noise(want.shape, 10)) / .10, 0, 1)
    return c, soft


TABLES = {v: [tables(s) for s in k] for v, k in sources.items()}
print({v: {s.name: len(t[1]) for s, t in zip(sources[v], k)} for v, k in TABLES.items()}, flush=True)
done = {}
for name, w in targets.items():
    want = wanted(w)
    new, soft = finish(w, want, lay(w, want))
    if name == "keep":  # The lower iron band at the back came out blurred: it takes the picture of the upper one.
        cols = np.abs(around(w)) > 124
        to, fro = np.nonzero((w.h > 1.70) & (w.h < 2.18))[0], np.nonzero((w.h > 3.70) & (w.h < 4.06))[0]
        row = np.linspace(fro[0], fro[-1], len(to)).astype(int)
        new[np.ix_(to, cols)] = w.im[np.ix_(row, cols)]
        soft[np.ix_(to, cols)] = 1
    zone, joint = dressed(w)
    done[name] = new, soft, joint * w.ok
    print(name, "filled", round(float(want.sum()) / PPM ** 2, 1), "m2", flush=True)
    if CHECK:
        show = w.im[..., :3] * (1 - soft[..., None]) + new[..., :3] * soft[..., None]
        pic(show * (1 - .45 * joint[..., None])).save(f"{CHECK}/{name}-new.png")
if "STOP" in __import__("os").environ:
    raise SystemExit


# ---------------------------------------------------------------- onto the model
move, touched = np.zeros((len(co), 3), np.float32), np.zeros(len(P), bool)
for name, w in targets.items():
    new, soft, joint = done[name]
    i = w.mine(co, no)
    a, h, _ = w.polar(co[i])
    x, y = w.xy(a, h, PPM)
    move[i] += (look(blur_once(new[..., 3] * soft, 2), x - .5, y - .5)[:, None] * w.frame(co[i])[2]).astype(np.float32)
co2 = co + move


def welded(p):
    _, back = np.unique(np.round(co * 2e4).astype(np.int64) @ np.array([1, 1 << 21, 1 << 42]), return_inverse=True)
    f = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    return unit(np.stack([sum(np.bincount(back[tri[:, i]], f[:, k], back.max() + 1) for i in range(3)) for k in range(3)], 1))[back]


moved = np.zeros(len(co), bool)
moved[tri[(np.abs(move).max(1) > 1e-6)[tri].any(1)]] = True
no2 = np.where(moved[:, None], unit(no + welded(co2) - welded(co)), no).astype(np.float32)
T2, B2 = across(no2)
W2, col2, orm2 = W.copy(), col.copy(), orm.copy()
for name, w in targets.items():
    new, soft, joint = done[name]
    i = w.use
    a, h, _ = w.polar(P[i])
    x, y = w.xy(a, h, PPM)
    v, k, j = look(new, x - .5, y - .5), look(soft, x - .5, y - .5)[:, None], look(joint, x - .5, y - .5)[:, None]
    r_, u_, _ = w.frame(P[i])
    gy, gx = np.gradient(blur_once(joint, 1))
    groove = -(r_ * look(gx, x - .5, y - .5)[:, None] - u_ * look(gy, x - .5, y - .5)[:, None]) * -1.6
    W2[i] = unit(W[i] * (1 - k) + unit(Nm[i] + r_ * v[:, 4:5] + u_ * v[:, 5:6]) * k + groove * (1 - k))
    col2[i] = (col[i] * (1 - k) + v[:, :3] * k) * (1 - .42 * j)
    orm2[i, :2] = orm[i, :2] * (1 - k) + v[:, 6:8] * k
    touched[i[(k[:, 0] > 0) | (j[:, 0] > 0)]] = True
touched |= moved[corner].any(1)
t = np.nonzero(touched)[0]
n2, t2, b2 = unit(inside(no2, t)), inside(T2, t), inside(B2, t)
flat = np.stack([(W2[t] * t2).sum(1), (W2[t] * b2).sum(1), np.maximum((W2[t] * n2).sum(1), .15)], 1)
yy, xx = np.nonzero(on)
mask = np.zeros((N, N), bool)
mask[yy[t], xx[t]] = True
for key, val in (("color", col2[t]), ("orm", orm2[t]), ("normal", unit(flat) * 127.5 + 127.5)):
    im = pics[key]
    im[yy[t], xx[t]] = np.uint8(np.clip(val + .5, 0, 255))
    edge, _ = fill(im, mask, 5)  # Past the edge of each patch, so that no old colour bleeds in.
    im[~cover] = edge[~cover]
print("points moved", int((np.abs(move).max(1) > 1e-6).sum()), "most", round(float(np.linalg.norm(move, axis=1).max()), 3), "m; pixels", len(t), flush=True)

# ---------------------------------------------------------------- the new file
tan2 = np.concatenate([np.where(moved[:, None], T2 @ TURN, tan[:, :3]), np.sign(tan[:, 3:])], 1)
pos2 = (co2 / size + np.float32((0, 0, low))) @ TURN
arrays = [(pos2, 5126, "VEC3"), (no2 @ TURN, 5126, "VEC3"), (tan2, 5126, "VEC4"), (uv, 5126, "VEC2"), (tri.reshape(-1, 1), 5125, "SCALAR")]
data, views, acc = b"", [], []
for i, (v, kind, what) in enumerate(arrays):
    b = v.astype("<f4" if kind == 5126 else "<u4").tobytes()
    views.append({"buffer": 0, "byteOffset": len(data), "byteLength": len(b), "target": 34963 if i == 4 else 34962})
    acc.append({"bufferView": i, "componentType": kind, "count": len(v), "type": what})
    data += b
acc[0].update(min=pos2.astype(np.float32).min(0).tolist(), max=pos2.astype(np.float32).max(0).tolist())
images = []
for key in ("color", "orm", "normal"):
    f = io.BytesIO()
    Image.fromarray(pics[key]).save(f, "PNG" if key == "normal" else "JPEG", **({} if key == "normal" else {"quality": 94, "subsampling": 0}))
    data += b"\0" * (-len(data) % 4)
    views.append({"buffer": 0, "byteOffset": len(data), "byteLength": f.tell()})
    data += f.getvalue()
    images.append({"name": "citadel_" + key, "mimeType": "image/png" if key == "normal" else "image/jpeg", "bufferView": len(views) - 1})
data += b"\0" * (-len(data) % 4)
mat = {"name": "citadel", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "normalTexture": {"index": 2}}
doc = {"asset": {"version": "2.0", "generator": "stone_transfer.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "citadel", "mesh": 0}],
       "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TANGENT": 2, "TEXCOORD_0": 3}, "indices": 4, "material": 0}]}],
       "materials": [mat], "samplers": [{"wrapS": 10497, "wrapT": 10497}], "textures": [{"source": i, "sampler": 0} for i in range(3)], "images": images,
       "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}
head = json.dumps(doc).encode()
head += b" " * (-len(head) % 4)
with open(OUT, "wb") as f:
    f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(head) + len(data)) + struct.pack("<II", len(head), 0x4E4F534A) + head + struct.pack("<II", len(data), 0x004E4942) + data)
print("SIZE", (len(data) + len(head)) >> 20, "MB")
