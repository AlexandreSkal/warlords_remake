"""Poses of the goblin on the Gobshooter, worked out on the skeleton the Goblin stands in (T675).

A deforming matrix is the same whatever pose is the rest, so a pose made here goes unchanged to the seated bones. Places are in metres
from the seat (SEAT_Y, SEAT_Z), of the drawn size; x is to the outside for hands and feet of either side.
blender -b --factory-startup -P gob.py -- <goblin.blend of orcs/goblin rig/body>  writes goblin-rest.json
"""
import json, math, os, sys
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'goblin-rest.json'); sys.path[:0] = [HERE]
from machine import GOBLIN, SEAT_Y, SEAT_Z
SIZE, CHAIN = .75, ['goblin', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head']

def mix(a, b, t):
    lerp = lambda x, y: tuple(lerp(p, q) for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return {k: lerp(a[k], b[k]) for k in a}


def through(a, m, b, t):
    """From a to b by way of m."""
    return mix(a, m, 2 * t) if t < .5 else mix(m, b, 2 * t - 1)


SIT = dict(shrug=(0, 0), p=(0, .125, .135), lean=(10, 19, 26, 29, 14), turn=0, head=(-6, 0))
for s in 'lr': SIT.update({'foot_' + s: (.105, -.225, .100), 'toe_' + s: (.20, -.86, -.30), 'sole_' + s: (0, .3, -1), 'knee_' + s: (.55, -.35, 1), 'hand_' + s: (.300, -.030, .250), 'elbow_' + s: (.9, .55, .2), 'finger_' + s: (.34, -.62, -.70), 'palm_' + s: (-.60, .30, -.74)})
both = lambda **k: {a + s: v for a, v in k.items() for s in ('_l', '_r')}
FIST = dict(shrug=(0, 15), hand_r=(.42, -.12, .80), elbow_r=(1, 1.2, .3), finger_r=(-.1, -.15, 1), palm_r=(0, -1, -.1))
WAVE = {**SIT, **FIST, 'lean': (4, 10, 14, 15, 4), 'head': (-12, 0)}                                 # upright, right fist over his head
BRACED = {**SIT, 'p': (0, .150, .135), 'lean': (4, 14, 24, 28, 18), 'head': (-10, 0), **both(hand=(.300, .000, .265))}      # pressed into the seat by the start
FLY = dict(shrug=(0, 0), p=(0, 0, 0), lean=(78, 74, 70, 68, 60), turn=0, head=(28, 0),                              # flat on his belly in the air, arms and legs spread
           **both(foot=(.27, .47, .10), toe=(.25, .9, -.1), sole=(0, .1, 1), knee=(.8, -.3, -.6), hand=(.44, -.58, .14), elbow=(.6, .3, .6), finger=(.4, -.9, .1), palm=(0, .1, -1)))
LIMP = dict(shrug=(0, 0), p=(0, 0, 0), lean=(-88, -90, -91, -90, -84), turn=0, head=(-78, 24),                      # flat on his back, head to the rear
            foot_l=(.24, -.50, -.03), foot_r=(.10, -.36, -.02), toe_l=(.5, -.3, .8), toe_r=(.4, -.3, .8), sole_l=(0, -1, -.3), sole_r=(0, -1, -.3), knee_l=(.6, 0, 1), knee_r=(.7, 0, 1),
            hand_l=(.53, .18, .00), hand_r=(.52, .12, .00), elbow_l=(1, 0, -.2), elbow_r=(1, 0, -.2), finger_l=(.8, -.5, -.1), finger_r=(.8, -.5, -.1), palm_l=(0, .3, -1), palm_r=(0, .3, -1))
REACH = {**SIT, 'lean': (5, 12, 18, 20, 7), 'head': (-10, 0), 'hand_r': (.36, -.20, .50), 'elbow_r': (1, .8, 0), 'finger_r': (-.1, -1, .1), 'palm_r': (0, .1, -1)}      # between the seat and the fist in the air
TUMBLE = {**mix(SIT, LIMP, .45), **both(hand=(.42, -.05, .42), elbow=(.5, .9, -.3), finger=(.8, -.3, .3), palm=(0, .2, -1)), 'palm_r': (-.6, .2, -.8)}                                      # thrown off, arms out


def frame(d, f): d = d.normalized(); g = (f - d * f.dot(d)).normalized(); return Matrix((d, g, d.cross(g))).transposed()


class Goblin:
    def __init__(self):
        r = json.load(open(FILE)); self.rest = {k: Matrix(m) for k, m in r.items()}
        for m in self.rest.values(): m.translation *= SIZE
        self.at = {k: m.translation.copy() for k, m in self.rest.items()}
    def put(self, k, head, way0, way, side0, side): self.m[k] = Matrix.Translation(head) @ (frame(way, side) @ frame(way0, side0).transposed() @ self.rest[k].to_3x3()).to_4x4()
    def under(self, k, parent): return self.m[parent] @ self.rest[parent].inverted() @ self.rest[k]
    def limb(self, a, b, c, target, pole, side):
        p, l1, l2 = self.m[a].translation.copy(), (self.at[b] - self.at[a]).length, (self.at[c] - self.at[b]).length; d = target - p; far = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .995); d.normalize()
        k = (l1 * l1 + far * far - l2 * l2) / (2 * far); q = (pole - d * pole.dot(d)).normalized(); mid = p + d * k + q * math.sqrt(max(l1 * l1 - k * k, 0)); end = p + d * far
        self.put(a, p, self.at[b] - self.at[a], mid - p, side, pole); self.put(b, mid, self.at[c] - self.at[b], end - mid, side, pole); return end
    def pose(self, g):
        """Matrices of his bones in the frame of the machine at rest."""
        self.m = {}; o = V((0, SEAT_Y, SEAT_Z)); p = o + V(g['p'])
        for i, k in enumerate(CHAIN):
            lean, yaw = g['head'] if k == 'head' else (g['lean'][i], g['turn'] * i / 4); r = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(lean), 3, 'X')
            self.m[k] = Matrix.Translation(p) @ (r @ self.rest[k].to_3x3()).to_4x4()
            if i < 5: p = p + r @ (self.at[CHAIN[i + 1]] - self.at[k])
        for s, x in (('l', 1), ('r', -1)):
            w = lambda k: V((g[k + '_' + s][0] * x, *g[k + '_' + s][1:])); t, c, f, l, u, a, h = (n + '_' + s for n in ('thigh', 'calf', 'foot', 'clavicle', 'upperarm', 'lowerarm', 'hand'))
            self.m[t] = self.under(t, 'goblin'); self.m[l] = self.under(l, 'spine_03'); up = self.m[l].translation.copy(); self.m[l] = Matrix.Translation(up) @ Matrix.Rotation(math.radians(-x * g['shrug'][x < 0]), 4, 'Y') @ Matrix.Translation(-up) @ self.m[l]; self.m[u] = self.under(u, l)
            self.put(f, self.limb(t, c, f, o + w('foot'), w('knee'), V((0, -1, 0))), self.at['ball_' + s] - self.at[f], w('toe'), V((0, 0, -1)), w('sole'))
            self.put(h, self.limb(u, a, h, o + w('hand'), w('elbow'), V((0, 1, 0))), V((x, 0, 0)), w('finger'), V((0, 0, -1)), w('palm'))
        return self.m
    def wrist(self, m, s):
        """Degrees his hand is turned against the forearm, from how both rest."""
        a, h = ((m[k + s] @ self.rest[k + s].inverted()).to_3x3() for k in ('lowerarm_', 'hand_')); return math.degrees((a.normalized().inverted() @ h.normalized()).to_quaternion().angle)


if __name__ == '__main__' and '--' in sys.argv and sys.argv[-1].endswith('goblin.blend'):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); b = bpy.data.objects['Armature'].data.bones
    json.dump({k: [[round(x, 6) for x in r] for r in b['pelvis' if k == 'goblin' else k].matrix_local] for k in GOBLIN + ['ball_l', 'ball_r']}, open(FILE, 'w'), indent=0)
    print('REST', len(GOBLIN), {k: [round(x * SIZE, 2) for x in b[k].head_local] for k in ('pelvis', 'head', 'upperarm_l', 'hand_l', 'foot_l')})
