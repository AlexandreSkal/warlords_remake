"""Pose of the king and the bearers of the Titan, done on the high detail models before they are reduced (T524).

The light men are made in the pose they keep in the game: carrying, and seated with the hammer. Bending the few
faces of a light T-pose arm by 130 degrees broke it (v001). Points are in the units of the Tripo models: front +X, widest side 1,
left arm along +Y, palm down, thumb to +X. A right arm is mirrored, posed as a left one and mirrored back.

One frame per joint: the point turns about the joint by a share of the turn of the next bone, so thickness stays.
PLACES (in metres in the group) are read by make_set.py too: hands and gear come from the same numbers.
"""
import math
import numpy as np
from mathutils import Matrix, Quaternion, Vector

KING, BEARER = 1.90, 1.83                                                  # heights in metres
V = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
FLIP = V(1, -1, 1)

# ---------------------------------------------------------------- places in the group, metres, front +X
WIDE = .17                                                                 # how much farther out the arms of the throne, the poles and the bearers stand (owner, T539)
AT, OUT = {'f': .67, 'r': -.93}, .915 + WIDE                                       # bearers along the pole, and from the middle
POLE = dict(y=.65 + WIDE, z=1.420, r=.058)
SEAT = dict(top=2.12, front=.275, back=-.534, side=.43, floor=1.717)       # purple cushions of the throne
HAMMER = 1.10                                                              # owner, 2026-12-27: 10% larger
GRIP, HAFT = V(.40, -.245, 2.535), unit((-.05, .86, .46)); HELD = 2.60        # middle of the king's right fist, where the haft points, height of the fist on the hammer solid
ELBOW = V(-.4, -.3, -1)                                                     # where his right elbow points: down, at his side (owner, T528)
HIP = V(-.04, 0, 2.29); LEAN = 8                                           # his hips; torso leaning back, degrees
HEAD = V(-.0863, 0, 3.2971)                                                 # top of his head, printed by apply(); his helmet goes there


def widen(p, edges):
    """The throne WIDE metres wider on each side, light or high (solid axes: width x, front -Y). Points in, points out.
    The arms move out whole, the seat and the lower back stretch, the peak stays; rivets, horns and discs keep their shape."""
    at = np.arange(len(p)); e = np.asarray(edges)                           # loose parts: every point takes the lowest number it is joined to
    while True:
        new = at.copy(); np.minimum.at(new, e[:, 0], at[e[:, 1]]); np.minimum.at(new, e[:, 1], at[e[:, 0]]); new = new[new]
        if (new == at).all(): break
        at = new
    _, part = np.unique(at, return_inverse=True); n = part.max() + 1; lo, hi = np.full((n, 3), 9.), np.full((n, 3), -9.); np.minimum.at(lo, part, p); np.maximum.at(hi, part, p)
    mid, size = (lo + hi) / 2, hi - lo; whole = (size[:, 2] < .8) & (size[:, 1] < .3) & (abs(mid[:, 0]) > .07)
    rear = (lo[:, 1] > .829) & (np.hypot(mid[:, 0], mid[:, 2] - 2.635) < .42)   # the great disc behind
    push = lambda x, z: np.sign(x) * WIDE * np.clip((abs(x) - .07) / .355, 0, 1) * (1 - np.clip((z - 2.95) / 1.08, 0, 1))
    q = p.copy(); q[:, 0] += np.where(rear[part], 0, np.where(whole[part], push(mid[:, 0], lo[:, 2])[part], push(p[:, 0], p[:, 2]))); return q


def widen_mesh(me):
    p = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', p); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e)
    # a glTF file splits points at seams: join them by place
    p = p.reshape(-1, 3); _, same = np.unique(p.round(5), axis=0, return_inverse=True); same = same.ravel(); first = np.full(same.max() + 1, len(p)); np.minimum.at(first, same, np.arange(len(p)))
    me.vertices.foreach_set('co', widen(p, np.concatenate([e.reshape(-1, 2), np.stack([np.arange(len(p)), first[same]], 1)])).ravel()); me.update()


# ---------------------------------------------------------------- shoulder pads (T539): two layers over the leather domes, the left one; the right one is its mirror
PAD = dict(at=V(-.140, .375, 2.800), tilt=16, x=.268, out=.245, into=.190, high=.280)


def pad_points(rho, h, th):
    """rho, h: shares of radius and height; th: angle round the pad, 0 to the front, 90 degrees outwards. Metres in the group."""
    y = np.sin(th); q = np.stack([rho * PAD['x'] * np.cos(th), rho * np.where(y > 0, PAD['out'], PAD['into']) * y, h * PAD['high']], -1)
    a = math.radians(PAD['tilt']); return PAD['at'] + q @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def pad_cap(t):
    """Upper layer from its top (0) to its edge (1)."""
    a = np.asarray(t) * math.radians(83); return np.sin(a) ** .93, np.cos(a) ** .93


def pad_skirt(t):
    """Lower layer: comes out under the cap and hangs over the upper arm."""
    t = np.asarray(t); return .955 + .115 * t ** .8, .22 - .62 * t


def in_pads(p):
    """The king's points as a pad sees them (both sides): distance from its middle, 1 on the pad; height as a share; how far out he is."""
    q = p * np.where(p[:, 1:2] < 0, FLIP, 1.) - PAD['at']; a = math.radians(PAD['tilt']); q = q @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]).T
    h = q[:, 2] / PAD['high']; return np.hypot(np.hypot(q[:, 0] / PAD['x'], q[:, 1] / np.where(q[:, 1] > 0, PAD['out'], PAD['into'])), np.maximum(h, 0)), h, abs(p[:, 1])


def under_pads(p):
    """Press the shoulders and sleeves in where they would come through the pads."""
    r, h, y = in_pads(p); w = ramp(y, .215, .27) * ramp(h, -.45, -.33); to = np.where(r < 1.30, np.minimum(r, np.interp(r, [0, .92, 1.0, 1.30], [0, .92, .925, 1.30])), r)
    k = (1 + (to / np.maximum(r, 1e-6) - 1) * w)[:, None]; side = np.where(p[:, 1:2] < 0, FLIP, 1.); c = PAD['at'] * side; low = np.where(h < 0, 1., k[:, 0]); d = p - c
    return c + d * np.c_[k, k, low]


def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def ramp(v, a, b): return soft((v - a) / (b - a))


def frame(along, down):
    """Rotation that takes +Y to `along` and -Z to `down` (made square to it)."""
    a = unit(along); d = np.asarray(down, float); d = unit(d - a * d.dot(a)); return np.stack([np.cross(a, -d), a, -d], 1)


def quat(m): q = Matrix(m.tolist()).to_quaternion(); return V(*q)


def turn(p, joint, to, q0, q1, w):
    """Points about a joint that moved to `to`, turned by the share w of the way from q0 to q1 (constant thickness)."""
    if q0.dot(q1) < 0: q1 = -q1
    a = math.acos(min(1, q0.dot(q1))); w = np.asarray(w)[:, None]
    q = q0 + (q1 - q0) * w if a < 1e-4 else (np.sin((1 - w) * a) * q0 + np.sin(w * a) * q1) / math.sin(a)
    q /= np.linalg.norm(q, axis=1)[:, None]; v = p - joint; t = 2 * np.cross(q[:, 1:], v); return to + v + q[:, :1] * t + np.cross(q[:, 1:], t)


def grip(p, h, r):
    """Close the open hand about a bar of radius r that lies along X under the knuckles. Returns points and the middle of the bar."""
    p = p.copy(); x, y, z = p.T; bar = V(h['x'], h['knuckle'], h['palm'] - r); mid = h['palm'] + h['half']; R = r + h['half']
    thumb = (x > h['edge']) & (y > h['root'] - .01) & (y < h['thumb'] + .02); side = ramp(x, h['edge'] - .004, h['edge'] + .006) * (y < h['thumb'] + .02)
    fingers = (y > h['knuckle']) & ~thumb; q = p[fingers]; along = q[:, 1] - h['knuckle']
    lim = h['half'] * (3 - 2 * ramp(along, 0, .018)); up = np.clip(q[:, 2] - mid + h['slope'] * along, -np.minimum(lim, R), lim) * (1 + (h.get('thin', 1) - 1) * ramp(along, 0, .018)); a = along / (R * h['tight']); out = R + up
    if h.get('fist'): out = (R + h['half']) * np.maximum(0, up + h['half']) / (2 * h['half']); a = np.minimum(a, 4.2)      # nothing held: no hole through the fist
    p[fingers] = np.stack([q[:, 0], bar[1] + out * np.sin(a), bar[2] + out * np.cos(a)], 1)
    w = side * ramp(y, h['root'] - .012, h['root'] + .022); q = p[thumb]; q[:, 1] = np.where(q[:, 1] > h['root'], h['root'] + (q[:, 1] - h['root']) * h.get('short', 1), q[:, 1]); root = V(h['edge'], h['root'], h['palm'] + h['half'])
    q = turn(q, root, root, V(1, 0, 0, 0), quat(np.array(Matrix.Rotation(math.radians(h['in']), 3, 'Z') @ Matrix.Rotation(math.radians(-h['down']), 3, 'X'))), w[thumb])
    p[thumb] = q; return p, bar


def arm(p, j, hand, bar_at, bar_dir, palm, r, elbow, drop=V(0, 0, 0), stretch=1., cloak=None):
    """Left arm: the hand holds a bar at bar_at along bar_dir (to the thumb) with the palm facing `palm` (None: as the forearm brings it); the elbow points to `elbow`."""
    S, E, W = (V(*j[k]) for k in 'SEW'); q, bar = grip(p, hand, r); x, y, z = p.T
    q[:, 1] = np.where(y > S[1], S[1] + (np.minimum(y, W[1]) - S[1]) * stretch + (q[:, 1] - np.minimum(y, W[1])), q[:, 1]); far = lambda v: V(v[0], S[1] + (min(v[1], W[1]) - S[1]) * stretch + v[1] - min(v[1], W[1]), v[2])
    E, W, bar = far(E), far(W), far(bar)
    # Hand: thumb along the bar, palm towards it; then shoulder and two bones. Without `palm` the wrist is straight: the hand goes on where the forearm points
    d = unit(bar_dir); S1 = S + drop; a, b = np.linalg.norm(E - S), np.linalg.norm(W - E); n = palm; E1 = S1 + V(0, 0, -a)
    for _ in range(1 if palm is not None else 60):
        if palm is None: n = np.cross(unit(np.asarray(bar_at, float) - E1), d)
        n = np.asarray(n, float); n = unit(n - d * n.dot(d)); Rh = np.stack([d, np.cross(-n, d), -n], 1); to = np.asarray(bar_at, float) - Rh @ (bar - W)
        l = np.linalg.norm(to - S1); m = min(l, (a + b) * .999); v = unit(to - S1)
        c = (a * a + m * m - b * b) / (2 * a * m); e = np.asarray(elbow, float); e = unit(e - v * e.dot(v)); E1 = S1 + a * (c * v + math.sqrt(max(0, 1 - c * c)) * e)
    if l > m + 1e-3: print(f'  arm too short by {l - m:.3f}')
    u, f = unit(E1 - S1), unit(to - E1); bend = np.cross(u, f); print(f'  elbow {math.degrees(math.acos(u.dot(f))):.0f} degrees at', E1.round(3), 'wrist', math.degrees(math.acos(np.clip(f.dot(Rh[:, 1]), -1, 1))).__round__())
    Ru, Rf = frame(u, bend), frame(f, bend)
    # The hand turns the lower half of the forearm with it
    n0, n1 = Rf @ V(0, 0, 1), Rh @ V(0, 0, 1); n1 = unit(n1 - f * n1.dot(f)); twist = math.atan2(np.cross(n0, n1).dot(f), n0.dot(n1)); print(f'  twist {math.degrees(twist):.0f}')
    Rt = np.array(Matrix.Rotation(twist, 3, Vector(f))) @ Rf; I = V(1, 0, 0, 0)
    y0 = p[:, 1]; zone = lambda c, w: ramp(y0, c - w, c + w); hold = np.maximum(ramp(z, *j['pit']), ramp(y0, j['pit_y'], j['pit_y'] + .02))
    chest = q + drop * (ramp(y0, j['neck'], S[1]) * ramp(z, S[2] - .16, S[2] - .02))[:, None]
    w = ramp(y0, *j['shoulder']) * hold
    upper = turn(chest, S1, S1, I, quat(Ru), w)
    fore = turn(q, E, E1, quat(Ru), quat(Rf), zone(E[1] if stretch == 1 else V(*j['E'])[1], j['elbow']))
    low = V(*j['E'])[1]; wr = V(*j['W'])[1]; k = np.clip((y0 - low - .02) / (wr - low - .02), 0, 1)
    fore2 = turn(q, E, E1, quat(Rf), quat(Rt), k); tip = turn(q, W, to, quat(Rt), quat(Rh), zone(wr, .016))
    out = np.where((y0 < (low + V(*j['S'])[1]) / 2)[:, None], upper, fore); out = np.where((y0 > low + j['elbow'])[:, None], fore2, out); out = np.where((y0 > wr - .016)[:, None], tip, out)
    if cloak is not None: over = turn(p + drop * ramp(y0, j['neck'], S[1])[:, None], S1, S1, I, quat(Ru), ramp(y0, *j['shoulder']) * .78); out = out + (over - out) * cloak[:, None]
    arms = (y0 > j['neck']) & (z > S[2] - .2); return np.where(arms[:, None], out, p)


def sides(p, left, right):
    """Pose both arms; `right` gets mirrored points and gives mirrored points back."""
    l = p[:, 1] > 0; p = p.copy(); p[l] = left(p[l]); p[~l] = right(p[~l] * FLIP) * FLIP; return p


def fist(hand): return {**hand, 'fist': True, 'tight': 1., 'down': 40, 'in': 0, 'short': .6}


# ---------------------------------------------------------------- bearer: pole on the right shoulder, rings and shield on the left arm
B_HAND = dict(x=-.040, knuckle=.418, palm=.196, half=.010, slope=.10, tight=.8, edge=.000, root=.374, thumb=.437, down=45, **{'in': 25})
B_ARM = dict(S=(-.035, .140, .222), E=(-.035, .235, .218), W=(-.038, .362, .212), neck=.055, shoulder=(.105, .175), pit=(.12, .165), pit_y=.150, elbow=.030)


def bearer(p):
    """p: points of the high model, feet at the lowest point. Returns them posed, in the same units."""
    k = BEARER / np.ptp(p[:, 2]); foot = p[:, 2].min(); at = V(.115 / 1, (OUT - POLE['y']) / k, foot + POLE['z'] / k)
    # The pole presses the shoulder down: nothing of him stands higher than its lower side there
    def carry(q):
        q = arm(q, B_ARM, {**B_HAND, 'thin': .65}, at - V(0, 0, .005), (-1, 0, 0), (0, -1, -.25), POLE['r'] / k, (.25, .9, -1), drop=V(.0, -.004, -.040)); r = POLE['r'] / k
        d = q[:, 1] - at[1]; under = at[2] - np.sqrt(np.maximum(0, (r * .8) ** 2 - np.minimum(abs(d), r * .8) ** 2)); near = (q[:, 0] < .035) & (q[:, 2] > at[2] - .09) & (q[:, 1] > .07)
        w = 1 - ramp(abs(d), r * .8, r * 2.2); q[:, 2] = np.where(near & (q[:, 2] > under), q[:, 2] + (under - q[:, 2]) * w, q[:, 2]); return q
    rest = lambda q: arm(q, B_ARM, fist(B_HAND), (.012, .222, -.075), (1, .1, 0), (0, -1, 0), .003, (-1, .25, 0), drop=V(0, -.004, -.028))
    return sides(p, rest, carry)


# ---------------------------------------------------------------- king: seated, right hand on the haft, left hand on his thigh
K_HAND = dict(x=-.020, knuckle=.428, palm=.190, half=.012, slope=.10, tight=.85, edge=.024, root=.380, thumb=.447, down=55, **{'in': 35})
K_ARM = dict(S=(-.025, .165, .222), E=(-.025, .270, .210), W=(-.022, .372, .204), neck=.075, shoulder=(.115, .200), pit=(.10, .150), pit_y=.180, elbow=.028)


def mantle_of(o):
    """1 on the leather domes of the king, by the colour of the picture at each point."""
    me = o.data; img = next(l.from_node.image for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED' for l in n.inputs['Base Color'].links)
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); w, h = img.size; a = a.reshape(h, w, 4)
    uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); at = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', at)
    c = np.zeros((len(me.vertices), 3)); c[at] = a[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1), :3]
    p = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', p); x, y, z = p.reshape(-1, 3).T
    m = ((c[:, 0] - c[:, 2] > .06) & (abs(y) > .10) & (abs(y) < .285) & (z > .19) & ~((c[:, 0] > .42) & (c[:, 2] > .20) & (abs(y) > .258) & (z < .262))).astype(float)
    e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = np.bincount(e.ravel(), minlength=len(m)) + 1e-9
    for _ in range(4): m = (np.bincount(e[:, 0], m[e[:, 1]], len(m)) + np.bincount(e[:, 1], m[e[:, 0]], len(m))) / n
    return m


def king_frame(p):
    k = KING / np.ptp(p[:, 2]); foot = p[:, 2].min(); hip = V(-.01, 0, foot + .465 * KING / k); return k, foot, hip


def lean(q, hip, back=False):
    """The torso leans back about the hips; the head stays level."""
    a = -LEAN * (-1 if back else 1); i = V(1, 0, 0, 0); return turn(q, hip, hip, i, quat(np.array(Matrix.Rotation(math.radians(a), 3, 'Y'))), np.ones(len(q)))


def king(p, mantle):
    """mantle: which points are the leather domes, 0 to 1; they follow the arm less than half.
    Returns posed points in metres in the group, and where the middle of the top of his head is, for the helmet."""
    k, foot, hip = king_frame(p); into = lambda v: lean((V(*v)[None] - HIP) / k + hip, hip, True)[0]; way = lambda v: into(HIP + V(*v)) - into(HIP)
    x, y, z = p.T; rest = p.copy()
    one = p[:, 1] > 0
    right = lambda q: arm(q, K_ARM, K_HAND, into(GRIP) * FLIP, way(HAFT) * FLIP, None, .052 * HAMMER / k, way(ELBOW) * FLIP, drop=V(.01, 0, -.012), stretch=1.14, cloak=mantle[~one])
    left = lambda q: arm(q, K_ARM, fist(K_HAND), into((.24, .31, 2.47)), way((-.2, -1, .1)), way((.1, 0, -1)), .004, (-.4, .8, -.5), drop=V(.01, 0, -.012), stretch=1.14, cloak=mantle[one])
    q = sides(p, left, right)
    # Legs: thighs forward, shins down; thighs a little longer, so that the shins clear the cushion
    knee_z = foot + .272 * KING / k; low = z < hip[2] + .05; thigh = turn(rest, hip, hip, V(1, 0, 0, 0), quat(np.array(Matrix.Rotation(math.radians(-88), 3, 'Y'))), 1 - ramp(z, hip[2] - .035, hip[2] + .035))
    w = ramp(-z, -hip[2], -knee_z); thigh[:, 0] += .062 * w; knee = V(-.005, 0, knee_z); kt = turn(knee[None], hip, hip, V(1, 0, 0, 0), quat(np.array(Matrix.Rotation(math.radians(-88), 3, 'Y'))), np.ones(1))[0] + V(.062, 0, 0)
    # The mail skirt sinks between the thighs
    thigh[:, 2] -= .085 * ramp(x, .045, .070) * ramp(-z, .03, .17) * ramp(-abs(y), -.090, -.015)
    shin = turn(rest, knee, kt, quat(np.array(Matrix.Rotation(math.radians(-88), 3, 'Y'))), V(1, 0, 0, 0), 1 - ramp(z, knee_z - .016, knee_z + .012))
    legs = np.where((z < knee_z + .013)[:, None], shin, thigh); t = ramp(z, hip[2] + .035, hip[2] + .05)[:, None]
    q = np.where(low[:, None], legs, q); up = lean(q, hip); s = ramp(z, hip[2] - .0, hip[2] + .10)[:, None]; q = q + (up - q) * s
    neck = V(-.02, 0, .275); neck1 = lean(neck[None], hip)[0]; h = ramp(z, .285, .325) * (abs(y) < .085); level = p + neck1 - neck; q = q + (level - q) * h[:, None]
    m = (q - hip) * k + HIP; kz = (kt[2] - hip[2]) * k + HIP[2]; d = z < knee_z; sole = m[d, 2].min()
    m[d, 2] = np.where(m[d, 2] < kz, kz - (kz - m[d, 2]) * (kz - SEAT['floor']) / (kz - sole), m[d, 2])                    # soles on the platform
    # He sits on the cushion, not in it, and leans on the back
    seat = (m[:, 0] < SEAT['front'] + .02) & (abs(m[:, 1]) < SEAT['side'] + .02) & (m[:, 2] > SEAT['top'] - .45) & (z < hip[2] + .06)
    top = SEAT['top'] + .004; m[:, 2] = np.where(seat & (m[:, 2] < top + .05), top + .05 * np.exp((np.minimum(m[:, 2], top + .05) - top - .05) / .05), m[:, 2])
    m[:, 0] = np.maximum(m[:, 0], SEAT['back'] + .004); m = under_pads(m); t = p[p[:, 2] > foot + .90 * KING / k]; return m, (V((t[:, 0].min() + t[:, 0].max()) / 2, 0, p[:, 2].max()) + neck1 - neck - hip) * k + HIP


def apply(o, piece):
    """Pose a high model in place, in metres: bearer with his soles at 0, king where he sits. Seams are closed first."""
    import bmesh
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
    for a in [a.name for a in me.attributes if a.name in ('custom_normal', 'sharp_edge', 'sharp_face')]: me.attributes.remove(me.attributes[a])
    p = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)
    if piece == 'body':
        mantle = mantle_of(o); me.color_attributes.new('mantle', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.repeat(mantle, 4).astype(np.float32)); q, head = king(p, mantle); print('HEAD', head.round(4))
    else: q = (bearer(p) - V(0, 0, p[:, 2].min())) * BEARER / np.ptp(p[:, 2])
    me.vertices.foreach_set('co', q.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); return q
