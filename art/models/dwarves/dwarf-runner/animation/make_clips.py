"""Key the clips of the Dwarf Runner after the WBC2 unit ADSX (T172).

blender -b -P make_clips.py -- <dwarf-runner.blend from rig.py> <out dir>
Each clip is a table of key poses, one per WBC2 sprite frame that matters; all
between is interpolated and solved with two-bone IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis  offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
          left (right shoulder forward), pitch + leans forward; chest adds to hips
  head    (yaw, pitch) in the world
  foot_*  ankle position and pitch (+ = toes down); its outward turn is constant
  hand_*  wrist from its shoulder, (forward, outward, up), turned with the chest
          by the clip's `arm_yaw` (1 unless given); pole_* = side the elbow points to, same axes
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../../pipeline/tools'))
from captured import Mocap, curve, plant
from humanoid_rig import BONES

FPS, FOOT_OUT, FIST = 24, 9, .055                                               # FIST: lowest wrist, the hand on the ground
REST = dict(pelvis=(0, 0, -.022), hips=(0, 0, 0), chest=(0, 3, 0), head=(0, 3), foot_l=(-.035, .150, .125, 0), foot_r=(-.035, -.150, .125, 0),
            hand_l=(.07, .13, -.405), hand_r=(.07, .13, -.405), pole_l=(-1, .35, 0), pole_r=(-1, .35, 0))


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + .125 - (.125 * math.cos(a) - .09 * math.sin(a)), left, .035 + .125 * math.sin(a) + .09 * math.cos(a), pitch


LEG = .514                                                                       # hip to ankle of this body, straight
# Captured: a calm walk, head up, for when he is slowed (T196); and 400 cm/s, his balance speed (T191).
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=28, reach=1.12, lift=1.3, head=3, open=14)
SPRINT = Mocap(LEG, 'long-run', frames=20, reach=.946, roll=1.18, bob=.7, start=3)


S16 = lambda k, step: 1 + round((k - 1) * step)
GUARD = dict(hand_l=(.27, -.02, -.03), pole_l=(-.3, .7, -.9), hand_r=(.17, -.03, -.13), pole_r=(-.5, .8, -.7))
CLIPS = {
    # A walk and a run, both captured; the walk took the place of the run keyed after WBC2 sheet w.
    'Walk': dict(loop=True, source='own', mocap=WALK, keys={1: {}, WALK.frames + 1: {}}, wbc2={}),
    'Sprint': dict(loop=True, source='own', mocap=SPRINT, keys={1: {}, SPRINT.frames + 1: {}}, wbc2={}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='base', keys={
        1: {}, 25: dict(pelvis=(0, .004, -.028), chest=(0, 5, 0), head=(0, 2), hand_l=(.075, .14, -.398), hand_r=(.075, .14, -.398)), 49: {}}, wbc2={0: 1}),
    # WBC2 sheet f: guard, step in with the right foot, straight right, left arm swings out as the right comes back.
    'Attack': dict(loop=False, source='f', hit=14, arm_yaw=.15, step=1.55, keys={
        1: {},
        2: dict(chest=(4, 4, 0), hand_l=(.24, .06, -.17), hand_r=(.13, .08, -.33)),
        4: dict(pelvis=(0, 0, -.035), chest=(-4, 6, 0), **GUARD),
        5: dict(pelvis=(-.02, .01, -.045), hips=(-6, 2, 0), chest=(-16, 5, 0), hand_l=(.29, -.01, -.02), hand_r=(.10, .03, -.15), pole_l=(-.3, .7, -.9), pole_r=(-1, .6, -.3)),
        6: dict(pelvis=(.06, 0, -.060), hips=(2, 5, 0), chest=(-4, 7, 0), foot_r=(.10, -.140, .185, -8), foot_l=heel(-.035, .150, 5), hand_l=(.22, .05, -.04), hand_r=(.18, .02, -.12), pole_l=(-.7, .8, -.5), pole_r=(-1, .5, -.4)),
        7: dict(pelvis=(.13, -.01, -.095), hips=(18, 7, 0), chest=(18, 9, 0), foot_r=(.235, -.135, .125, 0), foot_l=heel(-.035, .150, 22), hand_l=(.10, .14, -.08), hand_r=(.36, -.03, -.06), pole_l=(-1, .7, -.2), pole_r=(-.3, .8, -.8)),
        8: dict(pelvis=(.165, -.01, -.110), hips=(24, 8, 0), chest=(28, 10, 0), head=(0, 6), foot_r=(.235, -.135, .125, 0), foot_l=heel(-.035, .150, 32), hand_l=(.05, .15, -.10), hand_r=(.445, -.045, -.055), pole_l=(-1, .7, -.1), pole_r=(-.2, .8, -.8)),
        9.6: dict(pelvis=(.170, -.01, -.110), hips=(25, 8, 0), chest=(29, 10, 0), head=(0, 6), foot_r=(.235, -.135, .125, 0), foot_l=heel(-.035, .150, 32), hand_l=(.05, .15, -.10), hand_r=(.447, -.045, -.060), pole_l=(-1, .7, -.1), pole_r=(-.2, .8, -.8)),
        11.2: dict(pelvis=(.14, .0, -.100), hips=(4, 6, 0), chest=(-16, 8, 0), head=(0, 5), foot_r=(.235, -.135, .125, 0), foot_l=heel(-.035, .150, 20), hand_l=(.35, .16, -.03), hand_r=(.17, .06, -.27), pole_l=(-.3, .6, -.9), pole_r=(-1, .7, -.1)),
        13: dict(pelvis=(.12, .0, -.085), hips=(0, 5, 0), chest=(-18, 7, 0), head=(0, 5), foot_r=(.235, -.135, .125, 0), foot_l=heel(-.035, .150, 9), hand_l=(.33, .19, -.10), hand_r=(.13, .10, -.32), pole_l=(-.4, .6, -.8)),
        14.6: dict(pelvis=(.08, .0, -.065), hips=(0, 3, 0), chest=(-9, 5, 0), foot_r=(.20, -.137, .150, -5), foot_l=heel(-.035, .150, 2), hand_l=(.22, .16, -.28), hand_r=(.09, .12, -.38)),
        16: dict(pelvis=(.03, .0, -.040), chest=(-3, 4, 0), foot_r=(.07, -.145, .165, -3), hand_l=(.12, .14, -.37)),
        17.8: {}}, wbc2=None),
    # WBC2 sheet a: now and then he stretches like a sprinter, both hands on the ground, left leg far back.
    'IdleStretch': dict(loop=False, source='a', step=4.8, keys={
        1: {},
        2: dict(pelvis=(-.03, 0, -.13), hips=(0, 20, 0), chest=(0, 48, 0), head=(0, 45), foot_l=(-.14, .13, .165, 30), hand_l=(.22, .02, -.38), hand_r=(.20, .02, -.39), pole_l=(-.6, 1, 0), pole_r=(-.6, 1, 0)),
        3: dict(pelvis=(-.04, 0, -.230), hips=(0, 32, 0), chest=(0, 54, 0), head=(0, 42), foot_r=(.13, -.115, .145, -4), foot_l=(-.38, .12, .235, 58), hand_l=(.16, .05, -.41), hand_r=(.15, .06, -.41), pole_l=(-.5, 1, 0), pole_r=(-.5, 1, 0)),
        4.5: dict(pelvis=(-.02, 0, -.355), hips=(0, 40, 0), chest=(0, 58, 0), head=(0, 28), foot_r=(.20, -.115, .125, 0), foot_l=heel(-.70, .12, 62), hand_l=(.09, .10, -.47), hand_r=(.02, .12, -.47), pole_l=(-.5, 1, 0), pole_r=(-.5, 1, 0)),
        6.5: dict(pelvis=(-.01, 0, -.370), hips=(0, 42, 0), chest=(0, 62, 0), head=(0, 36), foot_r=(.20, -.115, .125, 0), foot_l=heel(-.70, .12, 64), hand_l=(.09, .11, -.47), hand_r=(.02, .13, -.47), pole_l=(-.5, 1, 0), pole_r=(-.5, 1, 0)),
        8.5: dict(pelvis=(-.02, 0, -.355), hips=(0, 40, 0), chest=(0, 58, 0), head=(0, 28), foot_r=(.20, -.115, .125, 0), foot_l=heel(-.70, .12, 62), hand_l=(.09, .10, -.47), hand_r=(.02, .12, -.47), pole_l=(-.5, 1, 0), pole_r=(-.5, 1, 0)),
        10.5: dict(pelvis=(-.01, 0, -.370), hips=(0, 42, 0), chest=(0, 62, 0), head=(0, 36), foot_r=(.20, -.115, .125, 0), foot_l=heel(-.70, .12, 64), hand_l=(.09, .11, -.47), hand_r=(.02, .13, -.47), pole_l=(-.5, 1, 0), pole_r=(-.5, 1, 0)),
        12: dict(pelvis=(-.03, 0, -.235), hips=(0, 24, 0), chest=(0, 42, 0), head=(0, 28), foot_r=(.20, -.115, .125, 0), foot_l=(-.44, .12, .235, 58), hand_l=(.12, .06, -.40), hand_r=(.16, .03, -.38), pole_l=(-.6, 1, 0), pole_r=(-.6, 1, 0)),
        13.5: dict(pelvis=(.0, 0, -.145), hips=(0, 20, 0), chest=(0, 22, 0), head=(0, 16), foot_r=(.19, -.125, .125, 0), foot_l=(-.28, .135, .215, 42), hand_r=(.20, .04, -.36), hand_l=(.12, .10, -.40)),
        15: dict(pelvis=(.02, 0, -.065), hips=(0, 6, 0), chest=(0, 10, 0), foot_r=(.09, -.14, .15, 0), foot_l=(-.12, .145, .165, 20)),
        16.2: {}}, wbc2=None),
    # WBC2 sheet d: struck from behind, thrown up and forward, lands on the knees, falls on his face.
    'Death': dict(loop=False, source='d', step=1.75, settle=8.6, keys={
        1: {},
        2: dict(pelvis=(.03, 0, -.035), hips=(0, -6, 0), chest=(0, -6, 0), head=(0, -14), hand_l=(.27, .10, -.26), hand_r=(.20, .12, -.33), pole_l=(-.3, .8, -.6), pole_r=(-.3, .8, -.6)),
        3: dict(pelvis=(.06, 0, -.02), hips=(0, -10, 0), chest=(0, -10, 0), head=(0, -20), foot_l=(-.02, .14, .150, 25), foot_r=(-.03, -.14, .145, 22), hand_l=(.40, .10, .02), hand_r=(.40, .10, -.08), pole_l=(-.2, .8, -.8), pole_r=(-.2, .8, -.8)),
        4: dict(pelvis=(.10, 0, .065), hips=(0, -4, 0), chest=(0, -14, 0), head=(0, -22), foot_l=(-.17, .13, .33, 62), foot_r=(-.13, -.13, .28, 55), hand_l=(.36, .10, .20), hand_r=(.42, .12, .05), pole_l=(-.1, .9, -.5), pole_r=(-.2, .9, -.6)),
        5: dict(pelvis=(.15, 0, .100), hips=(0, 4, 0), chest=(0, -16, 0), head=(0, -20), foot_l=(-.27, .12, .47, 85), foot_r=(-.25, -.12, .44, 80), hand_l=(.20, .12, .36), hand_r=(.36, .14, .20), pole_l=(.1, 1, -.2), pole_r=(-.1, 1, -.4)),
        6: dict(pelvis=(.18, 0, -.02), hips=(0, 4, 0), chest=(0, -10, 0), head=(0, -14), foot_l=(-.23, .12, .36, 92), foot_r=(-.22, -.12, .34, 90), hand_l=(.24, .13, .33), hand_r=(.38, .14, .17), pole_l=(.1, 1, -.2), pole_r=(-.1, 1, -.4)),
        7: dict(pelvis=(.20, 0, -.245), hips=(0, 6, 0), chest=(0, 2, 0), head=(0, -4), foot_l=(-.20, .12, .16, 112), foot_r=(-.20, -.12, .16, 112), hand_l=(.30, .14, .26), hand_r=(.40, .14, .10), pole_l=(0, 1, -.3), pole_r=(-.1, 1, -.4)),
        8: dict(pelvis=(.22, 0, -.315), hips=(0, 24, 0), chest=(0, 20, 0), head=(0, 26), foot_l=(-.21, .12, .12, 128), foot_r=(-.21, -.12, .12, 128), hand_l=(.38, .10, -.02), hand_r=(.38, .10, -.16), pole_l=(-.2, 1, -.2), pole_r=(-.2, 1, -.3)),
        9: dict(pelvis=(.24, 0, -.390), hips=(0, 52, 0), chest=(0, 20, 0), head=(0, 48), foot_l=(-.23, .12, .11, 138), foot_r=(-.23, -.12, .11, 138), hand_l=(.24, .13, -.25), hand_r=(.20, .13, -.28), pole_l=(-.2, 1, 0), pole_r=(-.2, 1, 0)),
        10: dict(pelvis=(.26, 0, -.460), hips=(0, 74, 0), chest=(0, 10, 0), head=(0, 72), foot_l=(-.31, .12, .10, 150), foot_r=(-.31, -.12, .10, 150), hand_l=(.24, .16, -.15), hand_r=(.13, .20, -.14), pole_l=(.1, 1, .5), pole_r=(-.3, 1, .4)),
        11: dict(pelvis=(.27, 0, -.500), hips=(4, 87, 0), chest=(6, 5, 0), head=(28, 86), foot_l=(-.42, .13, .10, 138), foot_r=(-.42, -.13, .10, 138), hand_l=(.32, .12, -.30), hand_r=(-.02, .26, -.30), pole_l=(.2, 1, .3), pole_r=(.2, 1, .3)),
        13: dict(pelvis=(.27, 0, -.500), hips=(4, 88, 0), chest=(6, 7, 0), head=(34, 88), foot_l=(-.46, .14, .095, 134), foot_r=(-.46, -.14, .095, 134), hand_l=(.32, .12, -.30), hand_r=(-.02, .26, -.30), pole_l=(.2, 1, .3), pole_r=(.2, 1, .3)),
        16: dict(pelvis=(.27, 0, -.500), hips=(4, 88, 0), chest=(6, 7, 0), head=(34, 88), foot_l=(-.44, .22, .095, 134), foot_r=(-.45, -.20, .095, 134), hand_l=(.32, .12, -.30), hand_r=(-.02, .26, -.30), pole_l=(.2, 1, .3), pole_r=(.2, 1, .3))}, wbc2=None),
    # Ours, WBC2 has none: from where Death ends back to his feet, for the test keys (T180). Keyed from standing down
    # to lying and written backwards, so it settles on the ground just as Death does.
    'GetUp': dict(loop=False, source='own', step=1.2, settle=32, reverse=True, keys={
        1: {},
        6: dict(pelvis=(.03, 0, -.170), hips=(0, 16, 0), chest=(0, 26, 0), head=(0, 18), foot_r=(.17, -.135, .125, 0), foot_l=heel(-.20, .13, 40), hand_r=(.20, .03, -.33), hand_l=(.16, .08, -.38)),
        12: dict(pelvis=(.03, 0, -.415), hips=(0, 14, 0), chest=(0, 22, 0), head=(0, 16), foot_r=(.24, -.130, .125, 0), foot_l=(-.22, .12, .13, 100), hand_r=(.30, -.01, -.20), hand_l=(.18, .08, -.34), pole_r=(-.6, 1, 0)),
        18: dict(pelvis=(.08, 0, -.425), hips=(0, 46, 0), chest=(0, 26, 0), head=(0, 34), foot_r=(-.12, -.120, .150, 112), foot_l=(-.28, .12, .11, 132), hand_l=(.20, .08, -.42), hand_r=(.20, .08, -.42), pole_l=(-.4, 1, 0), pole_r=(-.4, 1, 0)),
        24: dict(pelvis=(.18, 0, -.430), hips=(0, 72, 0), chest=(0, 2, 0), head=(6, 52), foot_l=(-.36, .13, .10, 138), foot_r=(-.34, -.13, .10, 138), hand_l=(.18, .14, -.40), hand_r=(.12, .16, -.40), pole_l=(-.3, 1, .3), pole_r=(-.3, 1, .3)),
        32: dict(pelvis=(.27, 0, -.500), hips=(4, 88, 0), chest=(6, 7, 0), head=(34, 88), foot_l=(-.44, .22, .095, 134), foot_r=(-.45, -.20, .095, 134), hand_l=(.32, .12, -.30), hand_r=(-.02, .26, -.30), pole_l=(.2, 1, .3), pole_r=(.2, 1, .3)),
        34: dict(pelvis=(.27, 0, -.500), hips=(4, 88, 0), chest=(6, 7, 0), head=(34, 88), foot_l=(-.44, .22, .095, 134), foot_r=(-.45, -.20, .095, 134), hand_l=(.32, .12, -.30), hand_r=(-.02, .26, -.30), pole_l=(.2, 1, .3), pole_r=(.2, 1, .3))}, wbc2=None),
}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=src); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['DwarfRunner']; sc = bpy.context.scene; sc.render.fps = FPS
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}
    par = {b['name']: b['parent'] for b in BONES}
    W = lambda f, l, u: Vector((l, -f, u))                                       # (forward, left, up) to Blender
    def turn(yaw, pitch, roll=0):                                                # yaw + = right shoulder forward = counterclockwise from above
        return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')
    def frame(d, h):                                                             # h = hinge of the limb, the same for its two bones
        d = d.normalized(); return Matrix((d, h, d.cross(h))).transposed()
    rest_frame = lambda d, pole: frame(d, pole.cross(d).normalized())
    def limb(a, target, la, lb, pole):
        """Directions of the two bones from a to the target, bending towards pole."""
        v = target - a; n = min(v.length, (la + lb) * .9985); v = v.normalized(); p = (pole - v * pole.dot(v)).normalized()
        c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + p * la * math.sqrt(max(1 - c * c, 0)); return k, a + v * n, p.cross(v)
    len_ = lambda a, b: (H[b] - H[a]).length
    acts = {}; info = {}; arm_ = {g.index for g in mesh.vertex_groups if g.name.startswith(('clavicle', 'upperarm', 'lowerarm', 'hand'))}
    part = np.zeros(len(mesh.data.vertices), int); near = [[] for _ in part]
    for e in mesh.data.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
    for i in range(len(part)):                                                   # number the loose pieces: the biggest is the body
        if part[i]: continue
        todo = [i]; part[i] = i + 1
        while todo:
            for j in near[todo.pop()]:
                if not part[j]: part[j] = i + 1; todo.append(j)
    body = part == np.bincount(part).argmax()
    trunk = np.array([body[v.index] and sum(g.weight for g in v.groups if g.group in arm_) < .4 for v in mesh.data.vertices])
    names = {g.index: g.name for g in mesh.vertex_groups}; sole = {s: np.array([any(names[g.group] in ('foot' + s, 'ball' + s) and g.weight > .5 for g in v.groups) for v in mesh.data.vertices]) for s in ('_l', '_r')}
    for name, clip in CLIPS.items():
        step = clip.get('step'); keys = {(1 + (k - 1) * step if step else k): {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = round(xs[-1])
        xs[-1] = last; keys = dict(zip(xs, [keys[x] for x in sorted(keys)]))
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; acts[name] = act; prev = {}; lifts = {}
        for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
        source, soles = clip.get('mocap'), {}
        def solve(f, lift=0):
            if source: return captured(f)
            at = last + 1 - f if clip.get('reverse') else f
            g = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}
            R, P = {}, {}
            hips = turn(*g['hips']); R['root'] = Matrix.Identity(3); R['pelvis'] = hips; P['pelvis'] = H['pelvis'] + W(*g['pelvis']) + Vector((0, 0, lift))
            cy, cp, cr = g['chest']
            for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')):
                k = (i + 1) / 3; R[b] = turn(g['hips'][0] + cy * k, g['hips'][1] + cp * k, g['hips'][2] + cr * k)
            put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            for b in ('spine_01', 'spine_02', 'spine_03'): put(b)
            head = turn(*g['head']); qn = R['spine_03'].to_quaternion().slerp(head.to_quaternion(), .5)
            put('neck_01'); R['neck_01'] = qn.to_matrix(); put('head'); R['head'] = head
            arms = Matrix.Rotation(math.radians((g['hips'][0] + cy) * clip.get('arm_yaw', 1)), 3, 'Z')
            for s, o in (('_l', 1), ('_r', -1)):
                # legs
                put('thigh' + s); fa, fl, fu, fp = g['foot' + s]
                bend = max(min(fp, 60), 0) if fu < .24 and fp < 80 else 0         # toes stay flat while the heel is up
                if clip.get('reverse'):                                          # the foot rolls over its toes: they straighten bit by bit, and never enter the ground
                    bend = max(min(fp, 60), 0) * min(max((115 - fp) / 55, 0), 1); a, t = math.radians(fp), math.radians(fp - bend)
                    fu = max(fu, .125 * math.sin(a) + .09 * math.cos(a) + .08 * math.sin(t) + .035 * max(math.cos(t), 0))
                ank = W(fa, fl, fu); out_ = math.radians(FOOT_OUT * o)
                pole = Matrix.Rotation(math.radians(g['hips'][0] * .5), 3, 'Z') @ W(math.cos(out_), math.sin(out_), 0)
                pole = pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1))   # knees point down once he kneels
                k, e, hinge = limb(P['thigh' + s], ank, len_('thigh' + s, 'calf' + s), len_('calf' + s, 'foot' + s), pole)
                for b, c, d in (('thigh', 'calf', k - P['thigh' + s]), ('calf', 'foot', e - k)):
                    R[b + s] = frame(d, hinge) @ rest_frame(H[c + s] - H[b + s], W(1, 0, 0)).transposed()
                P['calf' + s], P['foot' + s] = k, e
                R['foot' + s] = Matrix.Rotation(out_ * .6, 3, 'Z') @ Matrix.Rotation(math.radians(fp), 3, 'X'); put('ball' + s)
                R['ball' + s] = Matrix.Rotation(out_ * .6, 3, 'Z') @ Matrix.Rotation(math.radians(fp - bend), 3, 'X')
                # arms
                put('clavicle' + s); R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-9 * o * min(max((g['hand' + s][2] + .1) / .3, -1), 1)), 3, 'Y'); put('upperarm' + s)
                hf, ho, hu = g['hand' + s]; pf, po, pu = g['pole' + s]
                pole = arms @ W(pf, po * o, pu); target = P['upperarm' + s] + arms @ W(hf, ho * o, hu); target.z = max(target.z, FIST + (.018 * min((last - f) / 3, 1) if clip.get('reverse') else 0))
                k, e, hinge = limb(P['upperarm' + s], target, len_('upperarm' + s, 'lowerarm' + s), len_('lowerarm' + s, 'hand' + s), pole)
                for b, c, d in (('upperarm', 'lowerarm', k - P['upperarm' + s]), ('lowerarm', 'hand', e - k)):
                    R[b + s] = frame(d, hinge) @ rest_frame(H[c + s] - H[b + s], W(-1, 0, 0)).transposed()
                d = (e - k).normalized(); flat = d.copy(); flat.z = max(d.z, (.035 - e.z) / .10)    # the hand bends rather than enter the ground
                R['hand' + s] = d.rotation_difference(flat).to_matrix() @ R['lowerarm' + s]; P['lowerarm' + s], P['hand' + s] = k, e
            key(R, P, at)
        def key(R, P, at):
            for b in BONES:
                n, pa = b['name'], b['parent']; world = R[n] @ rest[n]; p = rig.pose.bones[n]
                local = rest[n] if not pa else rest[pa].inverted() @ rest[n]
                q = (local.inverted() @ ((R[pa] @ rest[pa]).inverted() @ world if pa else world)).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=at)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=at)
        def captured(f):
            """Body and arms as captured; the legs reach for the captured feet, set on the ground."""
            m, move = source(f); R = {'root': Matrix.Identity(3), **{b: q.to_matrix() for b, q in m.items()}}; P = {'pelvis': H['pelvis'] + move['pelvis']}
            for s in ('_l', '_r'):
                hip = P['pelvis'] + R['pelvis'] @ (H['thigh' + s] - H['pelvis']); ank = H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0)))
                k, e, hinge = limb(hip, ank, len_('thigh' + s, 'calf' + s), len_('calf' + s, 'foot' + s), R['thigh' + s] @ W(1, 0, 0))
                for b, c, d in (('thigh', 'calf', k - hip), ('calf', 'foot', e - k)): R[b + s] = frame(d, hinge) @ rest_frame(H[c + s] - H[b + s], W(1, 0, 0)).transposed()
            key(R, P, f)
        if source:
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
                for s in ('_l', '_r'): feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, True, source.stride, clip.get('grip', .25)))
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(2):                                                   # trunk and legs (not the bag under him) rest on the ground, never in it
                w = min(max((f - 1 - (clip['settle'] - 1) * step + 3) / 3, 0), 1); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
                co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); low = co[2::3][trunk].min()
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1); solve(f, lifts[f])
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'])
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
        if source: info[name].update(strideMetres=round(source.stride, 3), motion=[d['credit'] for d in source.d], wbc2Frames=[]); continue
        n = 16
        info[name]['wbc2Frames'] = [clip['wbc2'][i] for i in sorted(clip['wbc2'])] if clip['wbc2'] else [min(last, S16(k, step)) for k in range(1, n + 1)]
    rig.animation_data.action = acts['Idle']; sc.frame_start, sc.frame_end = 1, 48; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-runner-clips.blend'), compress=True); print('CLIPS', {k: v['frames'][1] for k, v in info.items()})


main()
