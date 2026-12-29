"""Key the clips of the Dwarf Lord after the WBC2 unit ADGX (T219).

blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body v002: dwarf-lord.blend, grip.json> <out dir>
Walk and Jog take body and legs from motion capture; the other clips are tables of key
poses after the WBC2 frames, numbered in frames. Everything between is interpolated and
arms and legs are solved with IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  hold      the point of the haft at `r`, in the world (rides on the chest in Walk and Jog)
  up, edge  where the axe head points and where one of its blades looks
  r, l      where each hand is on the haft: metres from the grip of the rig (which is 77 cm
            above the end cap), + = towards the axe head. The hands slide.
  right, left   1 = that hand is on the haft, 0 = free along *u (upper arm) and *f
            (forearm), its thumb towards *t; these are (forward, outward, up)
  er, el    where the elbows point, (forward, outward, up)
  floor     1 = the poleaxe touches the ground with its lowest point
  shoulders left forward, right forward, left up, right up
How far each hand is turned round the haft is found, not keyed: the easiest angle for the wrist.
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools')]
from captured import Mocap, curve, plant
from humanoid_rig import BONES

FPS, FOOT_OUT, ANKLE, LEG = 24, 8, .095, .547                                     # LEG: hip to ankle, straight
BALL, DROP = .103, .066                                                          # from the ankle to the ball of the foot: ahead, down
HANG = dict(lu=(.10, .46, -.88), lf=(.36, .12, -.92), lt=(1, -.2, .2), ru=(.10, .46, -.88), rf=(.36, .12, -.92), rt=(1, -.2, .2))
# As WBC2 holds it, standing and walking: across the belly in both hands, the head to his left and a little up
REST = dict(pelvis=(0, 0, -.014), hips=(0, 0, 0), chest=(0, 3, 0), head=(0, 1, 0), foot_l=(.03, .175, ANKLE, 0), foot_r=(-.04, -.175, ANKLE, 0),
            hold=(.265, -.235, .765), up=(.06, .97, .22), edge=(0, -.22, 1), r=(-.45,), l=(-.02,), right=(1,), left=(1,), er=(-.8, .7, -.2), el=(-.6, .8, -.3), floor=(0,), shoulders=(8, 8, 0, 0), **HANG)


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# The motion of the Dwarf Infantry and the Dwarven Smith (same skeleton, same balance speed), with the head level (T196)
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=24, reach=1.05, sway=1.4, lift=1.7, head=4)
WALK.start = WALK.n * 5 / 6                                                    # begins where sheet w begins
JOG = Mocap(LEG, 'angry-run', 'swing-shoulders-run', mix=.5, frames=15, reach=1.06, sway=1.2, lift=1.1, head=6)
# The Sprint of the Dwarf Runner with a stride for his own speed in the match (T324)
SPRINT = Mocap(LEG, 'long-run', frames=20, reach=.86, roll=1.18, bob=.7, start=3, head=6, upright=10, calm=.6)
STEP = dict(foot_l=(.15, .180, ANKLE, 0))
HIT = dict(pelvis=(.050, 0, -.120), hips=(2, 20, 0), chest=(3, 34, 0), head=(0, 19, 0), foot_r=heel(-.04, -.175, 16), **STEP,
           hold=(.505, -.03, .72), up=(.97, .02, -.22), edge=(-.22, 0, -.97), r=(-.70,), l=(-.56,), er=(-.3, .9, -.3), el=(-.3, .9, -.3), shoulders=(30, 20, 0, 0))
OVER = dict(pelvis=(-.030, 0, -.030), hips=(4, -4, 0), chest=(12, -10, 0), head=(2, 6, 6), foot_l=(.12, .180, .115, -5), hold=(.15, .085, 1.405), up=(-.88, .30, -.12), edge=(-.12, 0, 1),
            r=(-.70,), l=(-.56,), er=(.5, .9, .1), el=(.4, .9, .1), shoulders=(10, 14, 26, 30))
LEAN = dict(pelvis=(.010, -.022, -.024), hips=(-3, 3, 2), chest=(-10, 8, 5), head=(8, 3, 2), hold=(.36, -.335, 1.07), up=(-.09, .02, 1), edge=(0, -1, .02), r=(.30,), l=(.45,), left=(0,), er=(-.4, .8, -.6), floor=(1,), shoulders=(0, 22, 0, 8))
FACE = dict(pelvis=(.24, 0, -.500), hips=(4, 90, 0), chest=(2, 4, 0), head=(-14, 76, 0), foot_l=(-.47, .17, .105, 134), foot_r=(-.46, -.18, .105, 134), shoulders=(0, 0, 10, 10), left=(0,), right=(0,), floor=(1,),
            hold=(1.30, -.26, .03), up=(.10, 1, 0), edge=(1, -.10, 0), lu=(.62, .76, -.50), lf=(.74, -.66, -.30), lt=(-.6, -.8, 0), ru=(.40, .88, -.50), rf=(.90, -.42, -.30), rt=(-.4, -.9, 0))
CLIPS = {
    # Sheet w: a heavy walk, the shoulders turn far with every step and take the poleaxe along.
    'Walk': dict(loop=True, source='w', mocap=WALK, twist=1.6, grip=.5, keys={1: {}, WALK.frames + 1: {}}),
    # The second way to move, at his balance speed (T189); WBC2 has only the walk.
    'Jog': dict(loop=True, source='w', mocap=JOG, twist=.5, grip=.25, keys={1: {}, JOG.frames + 1: {}}),
    # The faster way to move, at the speed the match gives him (T324)
    'Sprint': dict(loop=True, source='own', mocap=SPRINT, twist=.6, grip=.25, keys={1: {}, SPRINT.frames + 1: {}}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={
        1: {}, 31: dict(pelvis=(0, .005, -.020), chest=(0, 5, 0), head=(0, 0, 0), hold=(.270, -.235, .757), up=(.06, .97, .21), shoulders=(8, 8, 1.5, 1.5)), 61: {}}),
    # Sheet f: turns the poleaxe back past his left shoulder, lifts it over his head until it hangs behind him, holds, and brings it down in front with a bent back.
    'Attack': dict(loop=False, source='f', hit=24, keys={
        1: {},
        5: dict(pelvis=(-.015, 0, -.030), hips=(14, 0, 0), chest=(26, 2, 0), head=(6, 2, 0), hold=(.31, -.10, .86), up=(-.42, .86, .30), edge=(.14, -.26, .95), r=(-.50,), l=(-.10,), shoulders=(4, 16, 0, 4)),
        9: dict(pelvis=(-.025, 0, -.030), hips=(12, -2, 0), chest=(24, -4, 0), head=(4, 3, 0), foot_l=(.07, .178, .125, -5), hold=(.27, .06, 1.13), up=(-.68, .62, .40), edge=(.30, -.25, .92), r=(-.55,), l=(-.26,), er=(.1, .9, -.2), el=(-.1, .9, -.1), shoulders=(6, 18, 12, 16)),
        13: OVER, 18: {**OVER, 'pelvis': (-.035, 0, -.034), 'chest': (12, -12, 0), 'up': (-.86, .30, -.24), 'edge': (-.24, 0, .96), 'foot_l': (.15, .180, ANKLE, 0)},
        20.3: dict(pelvis=(0, 0, -.045), hips=(4, 4, 0), chest=(8, 3, 0), head=(0, 6, 5), foot_r=heel(-.04, -.175, 6), **STEP, hold=(.29, .06, 1.34), up=(-.40, .16, .90), edge=(.91, 0, .40), r=(-.70,), l=(-.56,), er=(.3, .9, 0), el=(.3, .9, 0), shoulders=(14, 18, 22, 24)),
        22.3: dict(pelvis=(.030, 0, -.085), hips=(3, 14, 0), chest=(5, 20, 0), head=(0, 12, 2), foot_r=heel(-.04, -.175, 12), **STEP, hold=(.48, -.02, 1.03), up=(.66, .06, .75), edge=(.75, 0, -.66), r=(-.70,), l=(-.56,), er=(0, .9, -.2), el=(0, .9, -.2), shoulders=(18, 22, 8, 8)),
        24: HIT, 26: {**HIT, 'pelvis': (.055, 0, -.130), 'chest': (3, 38, 0), 'head': (0, 27, 0), 'hold': (.51, -.03, .68), 'up': (.95, .02, -.31), 'edge': (-.31, 0, -.95)},
        28: {**HIT, 'pelvis': (.052, 0, -.122), 'chest': (3, 35, 0), 'hold': (.515, -.03, .72), 'up': (.96, .02, -.26), 'edge': (-.26, 0, -.96)},
        34: dict(pelvis=(.030, 0, -.070), hips=(4, 9, 0), chest=(8, 17, 0), head=(0, 12, 0), foot_r=heel(-.04, -.175, 5), **STEP, hold=(.36, -.16, .79), up=(.40, .66, .62), edge=(.60, -.30, -.10), r=(-.53,), l=(-.27,), er=(-.6, .8, -.2), el=(-.5, .8, -.3), shoulders=(24, 14, 0, 0)),
        39: dict(pelvis=(.012, 0, -.035), hips=(1, 3, 0), chest=(2, 7, 0), head=(0, 5, 0), foot_l=(.09, .178, .120, -4), hold=(.30, -.21, .775), up=(.24, .87, .40), edge=(.50, -.30, .75), r=(-.47,), l=(-.08,), shoulders=(10, 10, 0, 0)),
        45: {}}),
    # Sheet a: now and then he lets the poleaxe slide through his right hand until it stands on the ground, leans on it, the left hand free, and takes it up again.
    'IdleLean': dict(loop=False, source='a', keys={
        1: {},
        8: dict(chest=(-3, 4, 0), hips=(-1, 1, 0), head=(-6, 8, 0), hold=(.335, -.255, .86), up=(.10, .62, .78), edge=(0, -.78, .62), r=(-.40,), l=(.02,), shoulders=(10, 12, 0, 2)),
        13: dict(chest=(-6, 5, 0), hips=(-2, 1, 0), head=(-8, 9, 0), hold=(.355, -.300, .97), up=(-.01, .16, 1), edge=(0, -1, .16), r=(-.10,), l=(.16,), left=(0,), er=(-.5, .8, -.5), lu=(.45, .50, -.74), lf=(.84, .10, -.10), lt=(0, -.3, 1), shoulders=(6, 18, 0, 5)),
        17: {**LEAN, 'pelvis': (0, -.010, -.016), 'head': (-6, 8, 0), 'lu': (.22, .52, -.82), 'lf': (.60, .16, -.76)}, 23: LEAN, 33: {**LEAN, 'head': (24, 2, 2), 'chest': (-8, 8, 5)}, 46: {**LEAN, 'head': (-16, 3, 2), 'chest': (-11, 9, 5)},
        54: {**LEAN, 'pelvis': (0, -.010, -.016), 'head': (-6, 8, 0), 'lu': (.22, .52, -.82), 'lf': (.60, .16, -.76)},
        58: dict(chest=(-6, 5, 0), hips=(-2, 1, 0), head=(-8, 9, 0), hold=(.355, -.300, .97), up=(-.01, .16, 1), edge=(0, -1, .16), r=(-.10,), l=(.16,), left=(0,), er=(-.5, .8, -.5), lu=(.45, .50, -.74), lf=(.84, .10, -.10), lt=(0, -.3, 1), shoulders=(6, 18, 0, 5)),
        67: dict(chest=(-3, 4, 0), hips=(-1, 1, 0), head=(-6, 8, 0), hold=(.335, -.255, .86), up=(.10, .62, .78), edge=(0, -.78, .62), r=(-.40,), l=(.02,), shoulders=(10, 12, 0, 2)),
        76: {}}),
    # Sheet c, while he converts (T615): the left hand lets go, the right one lifts the poleaxe upright before his chest, leans it far to his right, holds, and brings it back over the middle and down.
    'Convert': dict(loop=True, source='c', keys={
        1: {},
        8: dict(chest=(1, 3, 0), head=(4, 2, 0), hold=(.31, -.17, .85), up=(.14, .80, .58), edge=(0, -.58, .80), left=(0,), lu=(.25, .50, -.82), lf=(.62, .16, -.76), shoulders=(4, 14, 0, 2)),
        15: dict(chest=(4, 2, 0), head=(6, -1, 0), hold=(.36, -.07, .95), up=(.12, .40, .91), edge=(.10, -.91, .40), left=(0,), er=(-.4, .9, -.2), shoulders=(2, 20, 0, 5)),
        21: dict(chest=(2, 1, 0), head=(0, -3, 0), hold=(.38, -.13, 1.03), up=(.10, .02, 1), edge=(.25, -1, 0), left=(0,), er=(-.3, 1, -.1), shoulders=(2, 20, 0, 8)),
        28: dict(pelvis=(0, -.008, -.016), chest=(-6, 0, 2), head=(-10, -2, 0), hold=(.34, -.32, 1.03), up=(.06, -.46, .89), edge=(.55, -.80, -.40), left=(0,), er=(-.3, 1, -.2), shoulders=(4, 14, 0, 8)),
        37: dict(pelvis=(0, -.014, -.020), chest=(-10, 0, 4), head=(-20, -2, 0), hold=(.30, -.43, 1.00), up=(.04, -.72, .70), edge=(.65, -.60, -.60), left=(0,), er=(-.4, 1, -.3), shoulders=(4, 10, 2, 8)),
        41: dict(pelvis=(0, -.010, -.018), chest=(-8, 0, 3), head=(-16, -2, 0), hold=(.32, -.38, 1.01), up=(.05, -.62, .78), edge=(.60, -.70, -.50), left=(0,), er=(-.4, 1, -.3), shoulders=(4, 12, 2, 8)),
        47: dict(chest=(2, 1, 0), head=(0, -2, 0), hold=(.38, -.13, 1.03), up=(.10, .02, 1), edge=(.25, -1, 0), left=(0,), er=(-.3, 1, -.1), shoulders=(2, 20, 0, 8)),
        54: dict(chest=(6, 2, 0), head=(12, -1, 0), hold=(.36, -.05, .95), up=(.12, .55, .82), edge=(.08, -.82, .55), left=(0,), er=(-.4, .9, -.2), shoulders=(2, 22, 0, 5)),
        64: dict(chest=(2, 3, 0), head=(7, 1, 0), hold=(.31, -.17, .84), up=(.12, .84, .50), edge=(0, -.50, .84), left=(0,), lu=(.25, .50, -.82), lf=(.62, .16, -.76), shoulders=(5, 14, 0, 2)),
        73: {}}),
    # Sheet d: struck, his arms fly up and the poleaxe leaves them, he drops on his knees, leans back and falls on his face. The poleaxe lands flat in front of him.
    'Death': dict(loop=False, source='d', settle=28, keys={
        1: {},
        4: dict(pelvis=(-.03, 0, -.035), hips=(3, -5, 0), chest=(4, -6, 0), head=(3, -10, 3), hold=(.36, -.24, .83), up=(.02, .98, .20), edge=(.25, -.20, .94), shoulders=(20, 20, 6, 6)),
        7: dict(pelvis=(-.02, 0, -.055), hips=(3, -7, 0), chest=(4, -10, 0), head=(2, -16, 2), hold=(.50, -.25, .90), up=(.02, .98, .20), edge=(.42, -.18, .88), left=(0,), right=(0,), lu=(.80, .50, .30), lf=(.62, .10, .78), lt=(-.7, -.3, .6), ru=(.85, .40, .20), rf=(.75, .10, .65), rt=(-.6, -.3, .7), shoulders=(14, 14, 14, 14)),
        9: dict(pelvis=(.02, 0, -.080), hips=(4, -8, 0), chest=(4, -14, 0), head=(2, -22, 0), foot_l=(.03, .175, .100, 4), foot_r=heel(-.04, -.175, 14), hold=(.70, -.26, .93), up=(.03, .98, .18), edge=(.64, -.14, .75), left=(0,), right=(0,), lu=(.45, .62, .64), lf=(.25, -.05, .97), lt=(-.8, -.5, .1), ru=(.62, .55, .55), rf=(.42, -.05, .90), rt=(-.8, -.5, .2), shoulders=(4, 4, 24, 24)),
        12: dict(pelvis=(.06, 0, -.160), hips=(3, -5, 0), chest=(3, -14, 0), head=(1, -22, 0), foot_l=(-.04, .170, .135, 34), foot_r=(-.09, -.170, .145, 42), hold=(.86, -.26, .85), up=(.05, .98, .14), edge=(.80, -.10, .58), left=(0,), right=(0,), lu=(.38, .62, .68), lf=(.20, -.05, .98), lt=(-.8, -.5, .1), ru=(.55, .55, .62), rf=(.35, -.05, .94), rt=(-.8, -.5, .2), shoulders=(2, 2, 24, 24)),
        15: dict(pelvis=(.10, 0, -.250), hips=(2, -1, 0), chest=(2, -11, 0), head=(0, -17, 0), foot_l=(-.13, .165, .165, 72), foot_r=(-.17, -.165, .165, 78), hold=(1.02, -.26, .62), up=(.06, .99, .10), edge=(.92, -.08, .38), left=(0,), right=(0,), lu=(.42, .66, .55), lf=(.30, -.02, .95), lt=(-.8, -.5, .1), ru=(.60, .56, .46), rf=(.45, -.02, .88), rt=(-.8, -.5, .2), shoulders=(2, 2, 20, 20)),
        17: dict(pelvis=(.115, 0, -.295), hips=(2, 1, 0), chest=(2, -7, 0), head=(0, -9, 0), foot_l=(-.20, .165, .14, 108), foot_r=(-.22, -.165, .14, 110), hold=(1.13, -.26, .385), up=(.07, .99, .06), edge=(.97, -.08, .22), left=(0,), right=(0,), lu=(.52, .72, .36), lf=(.52, 0, .84), lt=(-.8, -.5, .2), ru=(.68, .62, .30), rf=(.62, 0, .76), rt=(-.7, -.5, .3), shoulders=(4, 4, 16, 16)),
        19: dict(pelvis=(.13, 0, -.325), hips=(2, 6, 0), chest=(2, -2, 0), head=(0, 1, 0), foot_l=(-.24, .165, .13, 124), foot_r=(-.25, -.165, .13, 124), hold=(1.23, -.26, .08), up=(.09, 1, .01), edge=(1, -.09, .05), left=(0,), right=(0,), lu=(.66, .70, .15), lf=(.75, -.05, .55), lt=(-.6, -.6, .4), ru=(.76, .62, .10), rf=(.80, -.05, .50), rt=(-.5, -.6, .4), floor=(.3,), shoulders=(6, 6, 12, 12)),
        24: {**FACE, 'pelvis': (.19, 0, -.400), 'hips': (3, 50, 0), 'chest': (2, 6, 0), 'head': (-5, 38, 0), 'foot_l': (-.30, .168, .115, 138), 'foot_r': (-.31, -.170, .115, 138), 'lu': (.78, .60, -.05), 'lf': (.90, -.40, .10), 'ru': (.70, .70, -.10), 'rf': (.92, -.28, .10), 'hold': (1.29, -.26, .03), 'shoulders': (6, 6, 10, 10)},
        29: FACE, 31: {**FACE, 'pelvis': (.24, 0, -.487), 'head': (-14, 72, 0)}, 34: FACE, 46: FACE}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def basis(a, b):
    a = Vector(a).normalized(); b = Vector(b); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def path(keys, xs, value):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; only = sys.argv[sys.argv.index('--') + 3:]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-lord.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['DwarfLord']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 helm, 2 poleaxe
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] < 2 and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    limbs = np.array([part[v.index] == 0 and share(v, 'thigh', 'calf', 'lowerarm', 'hand') > .5 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; info = {}
    g = grip['axe']; axe0 = basis(g['front'], g['edge']).inverted(); home = Vector(g['at']); own = rest['weapon_r']
    wood = [axe0 @ (v.co - home) for v in mesh.data.vertices if part[v.index] == 2]                      # the poleaxe, seen from the grip
    held = {s: basis(grip[s[1]]['along'], grip[s[1]]['away']).inverted() for s, _ in SIDES}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def body():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    def limb(a, target, la, lb, pole):
        """Two bones from a to the target, bending towards pole: middle joint, end, hinge."""
        v = target - a; n = min(max(v.length, abs(la - lb) + .10), (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized()
        c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); return k, a + v * n, q.cross(v)

    def legs(R, P, s, ank, pole):
        a = P['thigh' + s]; k, e, hinge = limb(a, ank, *((H[y + s] - H[x + s]).length for x, y in (('thigh', 'calf'), ('calf', 'foot'))), pole)
        for b, ch, d in (('thigh', 'calf', k - a), ('calf', 'foot', e - k)):
            r = (H[ch + s] - H[b + s]).normalized(); R[b + s] = basis(d, hinge) @ basis(r, W(1, 0, 0).cross(r)).transposed()

    def arm(P, s, o, piece, goal, pole, deg):
        """The arm whose hand closes round the haft at goal, turned deg round it. Turns, how far it is out of reach, bend of the wrist, twist of the forearm."""
        a_ = math.radians(deg); hand = piece @ Matrix.Rotation(a_, 3, 'X') @ held[s]; u, f, h = 'upperarm' + s, 'lowerarm' + s, 'hand' + s; a, b = H[f] - H[u], H[h] - H[f]
        to = goal - hand @ (Vector(grip[s[1]]['at']) - H[h]); k, e, _ = limb(P[u], to, a.length, b.length, pole); du, df = k - P[u], e - k; hinge = du.cross(df).normalized(); s0 = Vector((0, 0, -o))
        fore = basis(df, hinge) @ basis(b, s0).inverted(); q = (hand @ fore.inverted()).to_quaternion(); x = df.normalized(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        return {u: Matrix.Rotation(tw * .15, 3, du.normalized()) @ basis(du, hinge) @ basis(a, s0).inverted(), f: Matrix.Rotation(tw * .6, 3, x) @ fore, h: hand}, (to - e).length, math.degrees((hand @ b).angle(df)), abs(math.degrees(tw))

    STEPS = range(0, 360, 6); first = {}

    def easiest(costs, loop, start=None, end=None):
        """The angle round the haft on every frame: easy for the wrist, and changing slowly."""
        n = len(costs); c = np.array(costs); 
        if loop: c = np.concatenate([c[:-1]] * 3 + [c[:1]])
        d = np.abs(np.subtract.outer(range(len(STEPS)), range(len(STEPS)))); d = np.minimum(d, len(STEPS) - d); move = 12. * d ** 2; best, back = c[0].copy(), []
        if start is not None: best = np.where(np.arange(len(STEPS)) == start, 0, 1e9)
        for i in range(1, len(c)): t = best[:, None] + move; back.append(t.argmin(0)); best = t.min(0) + c[i]
        i = end if end is not None else int(best.argmin()); way = [i]
        for b in reversed(back): i = int(b[i]); way.append(i)
        way = np.unwrap(np.array(way[::-1]) * STEPS.step, period=360).astype(float)
        for _ in range(4): way[1:-1] = .25 * way[:-2] + .5 * way[1:-1] + .25 * way[2:]
        if loop: way = way[n - 1:2 * n - 1]; way[-1] = way[0]
        return way

    for name, clip in sorted(CLIPS.items(), key=lambda c: c[0] != 'Idle'):
        if only and name not in only and name != 'Idle': continue
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, prev, worst, angle = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        side = lambda v, o: Vector((v[1] * o, -v[0], v[2]))                      # (forward, outward, up) to Blender
        aimed = path(keys, xs, lambda k: basis(W(*k['up']), W(*k['edge'])))
        free = {b + s: path(keys, xs, lambda k, c=s[1] + c, t=s[1] + 't', o=o: basis(side(k[c], o), side(k[t], o)) @ basis(Vector((o, 0, 0)), W(1, 0, 0)).transposed()) for s, o in SIDES for b, c in (('upperarm', 'u'), ('lowerarm', 'f'))}
        yaw = lambda m, b='spine_03': (lambda y: math.atan2(y.x, -y.y))(m[b] @ W(1, 0, 0)); level = sum(yaw(source(f)[0]) for f in range(1, last)) / (last - 1) if source else 0

        def solve(f, lift=0):
            """Everything but the arms: turns, joints, the values of the keys, the poleaxe and the hands that hold it."""
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift)); R['pelvis'] = turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            if m:
                R.update({b: m[b].to_matrix() for b in MIDDLE}); more = (yaw(m) - level) * clip['twist'] - level
                for b, w in (('spine_01', 1 / 3), ('spine_02', 2 / 3), ('spine_03', 1), ('neck_01', .5)): R[b] = Matrix.Rotation(more * w, 3, 'Z') @ R[b]
            for b in MIDDLE[1:]: put(b)
            hold, piece = W(*k['hold']), aimed(f)
            if m: ride = Matrix.Rotation(yaw(R), 3, 'Z'); hold = P['spine_03'] + ride @ (hold - H['spine_03']); piece = ride @ piece
            axis = piece.col[0].copy(); at = hold - axis * k['r'][0]              # the grip of the rig on the haft
            low = min((piece @ v).z for v in wood) + at.z; touch = min(max(k['floor'][0], 0), 1); at.z += -low * touch if low > 0 else -low
            for (s, o), ahead, high in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * ahead), 3, 'Z') @ Matrix.Rotation(math.radians(-o * high), 3, 'Y')
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s); w = math.radians(FOOT_OUT * o); fa, fl, fu, fp = k['foot' + s]
                if m:
                    legs(R, P, s, H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), m['thigh' + s] @ W(1, 0, 0))
                    for b in ('foot' + s, 'ball' + s): R[b] = m[b].to_matrix()
                else:
                    bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.28 - fu) / .04, 0), 1)       # toes stay flat while the heel is up
                    if fp > 45: a, t = math.radians(fp), math.radians(fp - bend); fu = max(fu, BALL * math.sin(a) + DROP * math.cos(a) + .075 * math.sin(t) + .032 * max(math.cos(t), 0))        # never in the ground
                    pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                    legs(R, P, s, W(fa, fl, fu), pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1)))          # knees point down once he kneels
                    for b, a in (('foot', fp), ('ball', fp - bend)): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X')
            ride = R['spine_03'] if m else Matrix.Identity(3)
            hands = {s: (min(max(k[n][0], 0), 1), piece, at + axis * k[s[1]][0], ride @ side(k['e' + s[1]], o)) for (s, o), n in zip(SIDES, ('left', 'right'))}
            return R, P, k, piece, at, hands

        def key(f, lift=0):
            R, P, k, piece, at, hands = solve(f, lift)
            for s, o in SIDES:
                on, *how = hands[s]; R.update({b + s: free[b + s](f) for b in ('upperarm', 'lowerarm')}); R['hand' + s] = R['lowerarm' + s]
                if on:
                    got, *bad = arm(P, s, o, *how, angle[s][f - 1])
                    for b in got: R[b] = R[b].to_quaternion().slerp(got[b].to_quaternion(), on).to_matrix()
                    if on == 1:
                        for n, v in zip(('miss', 'wrist', 'twist'), bad): worst[n + s] = max(worst.get(n + s, (0, 0)), (round(v, 3), f))
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)
            # the poleaxe, seen from the hand it hangs on
            joint = P['upperarm_r'] + R['upperarm_r'] @ (H['lowerarm_r'] - H['upperarm_r']) + R['lowerarm_r'] @ (H['hand_r'] - H['lowerarm_r']); back = own.inverted() @ R['hand_r'].inverted()
            p = rig.pose.bones['weapon_r']; q = (back @ piece @ axe0 @ own).to_quaternion(); p.location = back @ (at - joint - R['hand_r'] @ (home - H['hand_r']))
            if 'weapon_r' in prev and q.dot(prev['weapon_r']) < 0: q.negate()
            prev['weapon_r'] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)

        poses = [solve(f) for f in range(1, last + 1)]
        for s, o in SIDES:
            costs = []
            for R, P, k, piece, at, hands in poses:
                on, *how = hands[s]; row = [arm(P, s, o, *how, d)[1:] for d in STEPS] if on else [(0, 0, 0)] * len(STEPS); costs.append([on * (3e4 * miss + (w / 6) ** 2 + (t / 14) ** 2) for miss, w, t in row])
            if name == 'Idle': costs = [costs[0]] * len(costs); first[s] = int(np.argmin(costs[0]))
            angle[s] = [first[s] * STEPS.step] * last if name == 'Idle' else easiest(costs, True) if source else easiest(costs, False, first[s], None if name == 'Death' else first[s])
            if not source: angle[s] = np.array(angle[s]) - 360 * round((angle[s][0] - first[s] * STEPS.step) / 360)
        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                key(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, True, source.stride, clip.get('grip', .35)))
        worst.clear()
        for f in range(1, last + 1):
            key(f)
            if 'settle' not in clip: continue
            for _ in range(3):                                                   # he comes to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); sc.frame_set(f); co = body(); low = co[trunk, 2].min() + .025 * w; low = min(low, co[limbs, 2].min() + .01 + .015 * w) if co[limbs, 2].min() < -.01 else low
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                key(f, lifts.get(f, 0))
        turned = max(abs(np.diff(angle[s])).max() for s, _ in SIDES); print('CLIP', name, last, worst, f'hands turn round the haft {turned:.0f} deg a frame at most')
        n = {'w': 16, 'f': 16, 'a': 16, 'd': 16, 'c': 32, 'stand': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if name == 'Attack': x = [1, 3, 5, 7, 9, 11, 13, 15, 17, 18, 20, 22, 24, 26, 34, 39]; info[name].update(wbc2Frames=x, events={'hit': clip['hit']})
        if name == 'Death': info[name]['wbc2Frames'] = [1, 4, 6, 8, 10, 12, 15, 17, 20, 24, 27, 29, 32, 35, 38, 41]
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump({c: info[c] for c in CLIPS if c in info}, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-lord-clips.blend'), compress=True)


main()
