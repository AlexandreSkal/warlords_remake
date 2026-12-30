"""Key the clips of the Axe Woman (T609): those of the Dwarf Hero (T588, after the WBC2 unit ADHX) for her body, axe and cape.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body v001: axe-woman.blend, grip.json> <out dir> [<clip> ...]
Walk, Run and Attack take body and legs from motion capture, Attack the right arm too; the other clips are tables of key poses, numbered in frames.
Everything between is interpolated, arms and legs are solved with IK on every frame, and the cloth of the standard is
simulated (banner_sim.py of the Dwarf Hero) from the way the pole moves, her half cape (cape_sim.py) from the way she moves.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  hammer, hup, hface     the right hand on the axe, where its head points, where its blade looks
  slide     how far up the haft from the grip of the rig the right hand holds it 
  arm, wrist   Attack: degrees the captured right arm is taken further down and to the right, and the wrist further down and to the left
  move      Attack: metres the captured right hand is moved, (forward, left, up): the lower end of the haft passes beside his hip
  spike, sup, sface      the lower end of the standard, where its top points, where the front of the banner looks
  grab      how far up the pole the left hand holds it (0.84 = as in the rig)
  right, left   1 = that hand is on its piece, 0 = free along *u (upper arm) and *f
            (forearm), its thumb towards *t; these are (forward, outward, up)
  er, el    where the elbows point, (forward, outward, up)
  hdown, sdown   1 = the axe / the standard touches the ground with its lowest point
  shoulders left forward, right forward, left up, right up
In Walk and Run both pieces ride on the chest. How far each hand is turned round the haft is found, not keyed.
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../dwarf-hero/animation'), os.path.join(HERE, '../../../../pipeline/tools')]
import banner_sim, cape_sim
from captured import Mocap, curve, plant
from humanoid_rig import BONES

SIDE_ARM = ('upperarm_r', 'lowerarm_r', 'hand_r')
FPS, FOOT_OUT, ANKLE, LEG = 24, 8, .105, .537                                     # LEG: hip to ankle, straight
BALL, DROP, HOLD = .124, .074, .84                                               # from the ankle to the ball of the foot: ahead, down; the grip on the pole
HANG = dict(lu=(.10, .52, -.85), lf=(.36, .14, -.92), lt=(1, -.2, .2), ru=(.10, .52, -.85), rf=(.36, .14, -.92), rt=(1, -.2, .2))
# Standing: the standard planted at his left and leaning out, clear of his face; the axe up at his right
REST = dict(pelvis=(0, 0, -.014), hips=(0, 0, 0), chest=(0, 2, 0), head=(0, 1, 0), foot_l=(.02, .175, ANKLE, 0), foot_r=(-.05, -.175, ANKLE, 0),
            hammer=(.08, -.450, .720), hup=(.92, -.08, -.38), hface=(-.38, 0, -.92), slide=(.20,), arm=(0, 0), wrist=(0, 0), move=(0, 0, 0), spike=(.22, .40, 0), sup=(-.02, .15, 1), sface=(1, .20, 0), grab=(HOLD,), right=(1,), left=(1,),
            er=(-1, .35, -.1), el=(-1, .3, -.2), hdown=(0,), sdown=(0,), shoulders=(0, 0, 0, 0), **HANG)


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


def raised(hand, up):
    """The standard off the ground, by the place of the hand that holds it and where its top points."""
    n = math.sqrt(sum(x * x for x in up)); return dict(spike=tuple(h - HOLD * x / n for h, x in zip(hand, up)), sup=up)


WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=24, reach=1.12, sway=1.3, lift=1.7, head=3); WALK.start = WALK.n * 5 / 6
RUN = Mocap(LEG, 'long-run', frames=18, reach=.88, roll=1.24, bob=.75, start=3, head=5, upright=8, calm=.45)       # the speed of the match, faster than the Lord: his Speed grows with his level
# The blow is captured too: a man felling a tree with one hand, his feet planted. From frame 9 of the capture he pulls back, on frames 23 to 27, stretched here to seven, he strikes.
CHOP = Mocap(LEG, 'one-hand-chop', times=((1, 11), (6, 14), (12, 20.5), (16, 23), (17.8, 24), (19.2, 25), (20.7, 26), (22.4, 27), (26, 30), (31, 32.5), (43, 36)))
FACE = dict(pelvis=(.24, 0, -.500), hips=(4, 90, 0), chest=(2, 4, 0), head=(-14, 76, 0), foot_l=(-.44, .20, .110, 134), foot_r=(-.43, -.21, .110, 134), shoulders=(0, 0, 10, 10), left=(0,), right=(0,), hdown=(1,), sdown=(1,),
            hammer=(.42, -.78, .10), hup=(.85, -.52, .0), hface=(.52, .85, 0), spike=(.12, .52, 0), sup=(.10, 1, .016), sface=(0, 0, 1), lu=(.62, .76, -.50), lf=(.74, -.66, -.30), lt=(-.6, -.8, 0), ru=(.40, .88, -.50), rf=(.90, -.42, -.30), rt=(-.4, -.9, 0))
CLIPS = {
    # Standing: he breathes, shifts his grip a little and the wind plays with the banner.
    'Idle': dict(loop=True, source='stand', wind=(2.2, .8), keys={
        1: {}, 25: dict(pelvis=(0, .004, -.018), chest=(0, 4, 0), head=(3, 0, 0), hammer=(.085, -.452, .715), sup=(-.02, .160, 1), shoulders=(0, 0, 1.5, 1.5)), 49: dict(pelvis=(0, -.003, -.016), chest=(0, 3, 0), head=(-4, 1, 0), hammer=(.08, -.450, .718), sup=(-.03, .145, 1), shoulders=(0, 0, .8, .8)), 73: {}}),
    # Sheet w: a heavy walk, the standard carried upright and leaning out, the axe ahead at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, twist=.5, swing=.8, grip=.5, wind=(.4, .6), keys={1: dict(hammer=(.08, -.480, .705), hup=(.94, -.08, -.30), hface=(-.30, 0, -.94), spike=(.27, .40, .10), sup=(-.10, .10, 1)), WALK.frames + 1: dict(hammer=(.08, -.480, .705), hup=(.94, -.08, -.30), hface=(-.30, 0, -.94), spike=(.27, .40, .10), sup=(-.10, .10, 1))}),
    # The run at the speed of the match; WBC2 has only the walk. The standard leans back and streams.
    'Run': dict(loop=True, source='own', mocap=RUN, twist=.35, swing=.5, grip=.25, wind=(0, .6), keys={1: dict(hammer=(.11, -.485, .76), hup=(.98, -.10, -.10), hface=(-.10, 0, -.98), spike=(.33, .33, .10), sup=(-.18, .16, 1)), RUN.frames + 1: dict(hammer=(.11, -.485, .76), hup=(.98, -.10, -.10), hface=(-.10, 0, -.98), spike=(.33, .33, .10), sup=(-.18, .16, 1))}),
    # Sheet f: swings the axe back over his right shoulder and brings it down in front with a bent back, the hand sliding down the haft as it goes up. The standard stays planted and gives with him.
    'Attack': dict(loop=False, source='f', act=CHOP, on=(1, 9, 29, 42), free=(25, 35), hit=24, wind=(2.2, .8), keys={
        1: {}, 17: {}, 20: dict(arm=(6, 4), wrist=(16, 14), move=(0, -.16, 0)), 22: dict(arm=(11, 8), wrist=(34, 38), move=(0, -.34, -.02)), 24: dict(arm=(14, 10), wrist=(46, 26), move=(0, -.47, -.05)), 26: dict(arm=(14, 10), wrist=(46, 26), move=(0, -.47, -.05)), 30: dict(arm=(10, 10), wrist=(30, 26), move=(0, -.36, -.03)), 35: {}, 43: {}}),
    # Sheet c: she converts. She lifts the standard off the ground, leans it over her head to her right, sweeps it across to her left at arm's length and plants it again; it repeats as long as she converts.
    'Convert': dict(loop=True, source='c', wind=(2.2, .8), keys={
        1: {}, 6: dict(pelvis=(.005, .012, -.045), hips=(0, 4, 0), chest=(-4, 5, 2), head=(4, 3, 0), spike=(.21, .37, .01), sup=(0, .12, 1), shoulders=(4, 0, -3, 0)),
        15: dict(pelvis=(0, .006, -.012), hips=(0, -1, 0), chest=(2, -4, -2), head=(3, -6, 0), **raised((.22, .43, 1.41), (.02, -.10, 1)), shoulders=(4, 0, 16, 0), el=(-.4, 1, -.5)),
        24: dict(pelvis=(0, -.030, -.020), hips=(-3, -1, 3), chest=(-6, -4, 5), head=(-4, -6, 2), hammer=(.09, -.455, .765), **raised((.25, .43, 1.45), (.05, -.60, .80)), shoulders=(8, 0, 22, 0), el=(-.2, 1, -.4)),
        29: dict(pelvis=(0, -.030, -.022), hips=(-3, -1, 3), chest=(-6, -4, 5), head=(-4, -5, 2), hammer=(.09, -.455, .765), **raised((.25, .42, 1.45), (.05, -.64, .77)), shoulders=(8, 0, 22, 0), el=(-.2, 1, -.4)),
        35: dict(pelvis=(0, .010, -.022), hips=(1, 0, 0), chest=(4, -2, -1), head=(3, -4, 0), **raised((.25, .50, 1.38), (-.06, .04, 1)), shoulders=(4, 0, 16, 0), el=(-.4, 1, -.5)),
        42: dict(pelvis=(0, .040, -.030), hips=(4, 1, -3), chest=(9, 0, -6), head=(9, -2, -2), **raised((.25, .54, 1.22), (-.27, .60, .78)), shoulders=(-2, 0, 8, 0), el=(-.6, .6, -.6)),
        49: dict(pelvis=(0, .042, -.032), hips=(4, 1, -3), chest=(9, 1, -6), head=(8, -1, -2), **raised((.25, .54, 1.17), (-.30, .65, .73)), shoulders=(-2, 0, 6, 0), el=(-.6, .6, -.6)),
        59: dict(pelvis=(0, .016, -.026), hips=(1, 1, -1), chest=(3, 3, -2), head=(3, 2, 0), **raised((.21, .49, .97), (-.12, .26, 1)), shoulders=(0, 0, 3, 0), el=(-.9, .4, -.3)),
        66: dict(pelvis=(0, .004, -.032), hips=(0, 1, 0), chest=(0, 4, 0), head=(0, 2, 0)), 73: {}}),
    # Sheet d: struck, the axe leaves his hand, he drops on his knees and falls on his face; the standard topples to his left, front up, and the cloth settles last.
    'Death': dict(loop=False, source='d', settle=28, wind=(2.2, .8), keys={
        1: {},
        4: dict(pelvis=(-.03, 0, -.035), hips=(3, -5, 0), chest=(4, -6, 0), head=(3, -10, 3), hammer=(.24, -.50, .92), hup=(.40, -.24, .88), hface=(.88, 0, -.40), shoulders=(8, 8, 6, 6)),
        7: dict(pelvis=(-.02, 0, -.055), hips=(3, -7, 0), chest=(4, -10, 0), head=(2, -16, 2), hammer=(.34, -.60, .92), hup=(.55, -.35, .76), hface=(.80, .1, -.50), sup=(-.02, .12, 1), left=(0,), right=(0,), lu=(.60, .62, -.10), lf=(.55, .10, .78), lt=(-.7, -.3, .6), ru=(.85, .40, .20), rf=(.75, .10, .65), rt=(-.6, -.3, .7), shoulders=(14, 14, 14, 14)),
        9: dict(pelvis=(.02, 0, -.080), hips=(4, -8, 0), chest=(4, -14, 0), head=(2, -22, 0), foot_l=(.03, .175, .110, 4), foot_r=heel(-.04, -.175, 14), hammer=(.38, -.67, .84), hup=(.68, -.42, .58), hface=(.72, .3, -.50), sup=(-.02, .15, 1), left=(0,), right=(0,), lu=(.45, .62, .54), lf=(.25, -.05, .97), lt=(-.8, -.5, .1), ru=(.62, .55, .55), rf=(.42, -.05, .90), rt=(-.8, -.5, .2), shoulders=(4, 4, 20, 20)),
        12: dict(pelvis=(.06, 0, -.160), hips=(3, -5, 0), chest=(3, -14, 0), head=(1, -22, 0), foot_l=(-.04, .175, .145, 34), foot_r=(-.09, -.175, .155, 42), hammer=(.41, -.73, .58), hup=(.80, -.48, .30), hface=(.60, .6, -.35), sup=(-.01, .24, 1), sface=(1, .15, .10), left=(0,), right=(0,), lu=(.38, .62, .60), lf=(.20, -.05, .98), lt=(-.8, -.5, .1), ru=(.55, .55, .62), rf=(.35, -.05, .94), rt=(-.8, -.5, .2), shoulders=(2, 2, 20, 20)),
        15: dict(pelvis=(.10, 0, -.250), hips=(2, -1, 0), chest=(2, -11, 0), head=(0, -17, 0), foot_l=(-.13, .175, .200, 72), foot_r=(-.17, -.175, .205, 78), hammer=(.42, -.77, .22), hup=(.85, -.52, .10), hface=(.52, .80, -.15), hdown=(.6,), sup=(0, .38, .92), sface=(1, .1, .25), left=(0,), right=(0,), lu=(.42, .66, .50), lf=(.30, -.02, .95), lt=(-.8, -.5, .1), ru=(.60, .56, .46), rf=(.45, -.02, .88), rt=(-.8, -.5, .2), shoulders=(2, 2, 18, 18)),
        17: dict(pelvis=(.115, 0, -.295), hips=(2, 1, 0), chest=(2, -7, 0), head=(0, -9, 0), foot_l=(-.20, .175, .225, 108), foot_r=(-.22, -.175, .235, 110), hammer=(.42, -.78, .14), hup=(.85, -.52, .03), hface=(.52, .85, 0), hdown=(1,), sup=(.02, .54, .84), sface=(.9, 0, .45), left=(0,), right=(0,), lu=(.52, .72, .36), lf=(.52, 0, .84), lt=(-.8, -.5, .2), ru=(.68, .62, .30), rf=(.62, 0, .76), rt=(-.7, -.5, .3), shoulders=(4, 4, 16, 16)),
        19: dict(pelvis=(.13, 0, -.325), hips=(2, 6, 0), chest=(2, -2, 0), head=(0, 1, 0), foot_l=(-.24, .175, .205, 124), foot_r=(-.25, -.175, .210, 124), hammer=(.42, -.78, .10), hup=(.85, -.52, .0), hface=(.52, .85, 0), hdown=(1,), spike=(.17, .40, 0), sup=(.04, .72, .69), sface=(.7, -.1, .7), left=(0,), right=(0,), lu=(.66, .70, .15), lf=(.75, -.05, .55), lt=(-.6, -.6, .4), ru=(.76, .62, .10), rf=(.80, -.05, .50), rt=(-.5, -.6, .4), shoulders=(6, 6, 12, 12)),
        22: dict(pelvis=(.165, 0, -.365), hips=(3, 28, 0), chest=(2, 2, 0), head=(-2, 20, 0), foot_l=(-.27, .197, .160, 132), foot_r=(-.28, -.198, .160, 132), hammer=(.42, -.78, .10), hup=(.85, -.52, .0), hface=(.52, .85, 0), hdown=(1,), spike=(.14, .47, 0), sup=(.08, .95, .30), sface=(.25, -.2, 1), left=(0,), right=(0,), lu=(.74, .64, .05), lf=(.85, -.25, .30), lt=(-.6, -.7, .2), ru=(.74, .66, 0), rf=(.88, -.18, .30), rt=(-.5, -.7, .2), shoulders=(6, 6, 11, 11)),
        24: {**FACE, 'pelvis': (.19, 0, -.400), 'hips': (3, 50, 0), 'chest': (2, 6, 0), 'head': (-5, 38, 0), 'foot_l': (-.30, .198, .125, 138), 'foot_r': (-.31, -.200, .125, 138), 'lu': (.78, .60, -.05), 'lf': (.90, -.40, .10), 'ru': (.70, .70, -.10), 'rf': (.92, -.28, .10), 'sup': (.10, 1, .045), 'shoulders': (6, 6, 10, 10)},
        26: {**FACE, 'pelvis': (.215, 0, -.455), 'hips': (3, 72, 0), 'head': (-10, 58, 0), 'sup': (.10, 1, .040)},
        29: FACE, 31: {**FACE, 'pelvis': (.24, 0, -.487), 'head': (-14, 72, 0)}, 34: FACE, 52: FACE}),
}
RIDE = {'_r': .7, '_l': .2}                                                      # how much of the turn of the chest each piece follows in Walk and Run: the standard stays off his face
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
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'axe-woman.blend')); rig = bpy.data.objects['Armature']; mesh, axe = bpy.data.objects['AxeWoman'], bpy.data.objects['WarAxe']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 standard; the axe is an object of its own
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] == 0 and share(v, 'cape', 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    limbs = np.array([part[v.index] == 0 and share(v, 'thigh', 'calf', 'lowerarm', 'hand') > .5 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; info = {}
    # the two pieces, seen from the grip of the rig: column 0 to the head, column 1 to the front
    G = {'_r': grip['axe'], '_l': grip['standard']}; zero = {s: basis(g['front'], g['edge']).inverted() for s, g in G.items()}; home = {s: Vector(g['at']) for s, g in G.items()}; own = {s: rest['weapon' + s] for s in G}
    wood = {'_r': [zero['_r'] @ (axe.matrix_world @ v.co - home['_r']) for v in axe.data.vertices], '_l': [zero['_l'] @ (v.co - home['_l']) for v in mesh.data.vertices if part[v.index] == 1]}
    coat = np.array([part[v.index] == 0 and share(v, 'cape', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .3 for v in mesh.data.vertices]); cloth_ = np.array([d.value for d in mesh.data.attributes['cape'].data]) == 1; coat &= ~cloth_; shell = [tuple(p.vertices) for p in mesh.data.polygons if all(coat[i] for i in p.vertices)]
    CAPE = ('cape_01', 'cape_02', 'cape_03'); chain = [np.array(H[b]) for b in CAPE] + [np.array(rig.data.bones['cape_03'].tail_local)]; co0 = np.array([v.co for v in mesh.data.vertices]); cape_still = None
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

    STEPS = range(0, 360, 6); first = {}; still = None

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
        swing = lambda m: (lambda d: math.degrees(math.atan2(-d.y, -d.z)))(m['upperarm_r'] @ Vector((-1, 0, 0)))       # degrees the captured right arm is ahead of hanging
        aimed = {s: path(keys, xs, lambda k, a=a, b=b: basis(W(*k[a]), W(*k[b]))) for s, a, b in (('_r', 'hup', 'hface'), ('_l', 'sup', 'sface'))}
        free = {b + s: path(keys, xs, lambda k, c=s[1] + c, t=s[1] + 't', o=o: basis(side(k[c], o), side(k[t], o)) @ basis(Vector((o, 0, 0)), W(1, 0, 0)).transposed()) for s, o in SIDES for b, c in (('upperarm', 'u'), ('lowerarm', 'f'))}
        yaw = lambda m, b='spine_03': (lambda y: math.atan2(y.x, -y.y))(m[b] @ W(1, 0, 0)); level = sum(yaw(source(f)[0]) for f in range(1, last)) / (last - 1) if source else 0; hangs = sum(swing(source(f)[0]) for f in range(1, last)) / (last - 1) if source else 0

        def solve(f, lift=0):
            """Everything but the arms: turns, joints, the values of the keys, the axe and the hands that hold it."""
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {}); act, way, go = None, None, 0
            if 'act' in clip: act, way = clip['act'](f); a, b, c, d = clip['on']; ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1)); go = ease((f - a) / (b - a)) * ease((d - f) / (d - c))
            k['act'], k['w'] = act, go * (1 - ease((f - clip['free'][0]) / (clip['free'][1] - clip['free'][0]))) if act else 0
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift)); R['pelvis'] = turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            if m:
                R.update({b: m[b].to_matrix() for b in MIDDLE}); more = (yaw(m) - level) * clip['twist'] - level
                for b, w in (('spine_01', 1 / 3), ('spine_02', 2 / 3), ('spine_03', 1), ('neck_01', .5)): R[b] = Matrix.Rotation(more * w, 3, 'Z') @ R[b]
            if act:
                P['pelvis'] = P['pelvis'].lerp(H['pelvis'] + way['pelvis'], go)
                for b in MIDDLE: R[b] = R[b].to_quaternion().slerp(act[b], go).to_matrix()
            for b in MIDDLE[1:]: put(b)
            pieces = {}
            for s, n, down in (('_r', 'hammer', 'hdown'), ('_l', 'spike', 'sdown')):
                hold, piece = W(*k[n]), aimed[s](f)
                ride = Matrix.Rotation(yaw(R) * RIDE[s], 3, 'Z') if m else Matrix.Identity(3)
                if m: hold = P['spine_03'] + ride @ (hold - H['spine_03']); piece = ride @ piece
                if m and s == '_r':                                              # the arm swings from the shoulder with the captured one, the axe half as far
                    a = math.radians(clip['swing'] * (swing(m) - hangs)); joint = P['spine_03'] + ride @ (H['upperarm_r'] - H['spine_03']); axis = ride @ W(0, 1, 0)
                    hold = joint + Matrix.Rotation(-a, 3, axis) @ (hold - joint); piece = Matrix.Rotation(-a * .5, 3, axis) @ piece
                if act and s == '_l':                                            # the hand goes with the shoulder and takes the pole along, which turns on its spike
                    grab = hold + piece.col[0] * HOLD; goal = P['spine_03'] + Matrix.Rotation(yaw(R) * .45, 3, 'Z') @ (grab - H['spine_03']); piece = basis(grab.lerp(goal, go * .8) - hold, piece.col[1])
                at = hold + piece.col[0] * HOLD if n == 'spike' else hold - piece.col[0] * k['slide'][0]; low = min((piece @ v).z for v in wood[s]) + at.z; touch = min(max(k[down][0], 0), 1); at.z += -low * touch if low > 0 else -low; pieces[s] = piece, at
            for (s, o), ahead, high in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * ahead), 3, 'Z') @ Matrix.Rotation(math.radians(-o * high), 3, 'Y')
                
                if act: R['clavicle' + s] = R['clavicle' + s].to_quaternion().slerp(act['clavicle' + s], go * (1 if s == '_r' else .4)).to_matrix()
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s); w = math.radians(FOOT_OUT * o); fa, fl, fu, fp = k['foot' + s]
                if m:
                    legs(R, P, s, H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), m['thigh' + s] @ W(1, 0, 0))
                    for b in ('foot' + s, 'ball' + s): R[b] = m[b].to_matrix()
                else:
                    bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.28 - fu) / .04, 0), 1)       # toes stay flat while the heel is up
                    if fp > 45: a, t = math.radians(fp), math.radians(fp - bend); fu = max(fu, BALL * math.sin(a) + DROP * math.cos(a) + .075 * math.sin(t) + .032 * max(math.cos(t), 0))        # never in the ground
                    pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                    ankle = W(fa, fl, fu)
                    if act: pole = pole.lerp(act['thigh' + s] @ W(1, 0, 0), go); ankle = ankle.lerp(H['foot' + s] + way['foot' + s], go) + Vector((0, 0, .05 * math.sin(math.pi * go)))
                    legs(R, P, s, ankle, pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1)))          # knees point down once he kneels
                    for b, a in (('foot', fp), ('ball', fp - bend)): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X')
                    if act:
                        for b in ('foot' + s, 'ball' + s): R[b] = R[b].to_quaternion().slerp(act[b], go).to_matrix()
            ride = R['spine_03'] if m else Matrix.Identity(3)
            hands = {s: (min(max(k[n][0], 0), 1), pieces[s][0], pieces[s][1] + pieces[s][0].col[0] * ((k['grab'][0] - HOLD) if s == '_l' else k['slide'][0]), ride @ side(k['e' + s[1]], o)) for (s, o), n in zip(SIDES, ('left', 'right'))}
            return R, P, k, pieces, hands

        def key(f, lift=0):
            R, P, k, pieces, hands = solve(f, lift)
            for s, o in SIDES:
                on, *how = hands[s]; R.update({b + s: free[b + s](f) for b in ('upperarm', 'lowerarm')}); R['hand' + s] = R['lowerarm' + s]
                if on:
                    got, *bad = arm(P, s, o, *how, angle[s][f - 1])
                    for b in got: R[b] = R[b].to_quaternion().slerp(got[b].to_quaternion(), on).to_matrix()
                    if on == 1:
                        for n, v in zip(('miss', 'wrist', 'twist'), bad): worst[n + s] = max(worst.get(n + s, (0, 0)), (round(v, 3), f))
            if k['act']:                                                         # the captured arm, and the axe goes where the hand takes it
                u, l, h = SIDE_ARM; w, more = k['w'], Matrix.Rotation(-math.radians(k['arm'][1]), 3, 'Z') @ Matrix.Rotation(math.radians(k['arm'][0]), 3, 'X')
                for b in SIDE_ARM: R[b] = R[b].to_quaternion().slerp(k['act'][b], w).to_matrix(); R[b] = more @ R[b]
                R[h] = Matrix.Rotation(math.radians(k['wrist'][1]), 3, 'Z') @ Matrix.Rotation(math.radians(k['wrist'][0]), 3, 'X') @ R[h]; deg = (angle['_r'][f - 1] + 180) % 360 - 180
                piece = R[h] @ held['_r'].inverted() @ Matrix.Rotation(-math.radians(deg * (1 - w)), 3, 'X')
                la, lb = H[l] - H[u], H[h] - H[l]; knee = P[u] + R[u] @ la; to = knee + R[l] @ lb + W(*k['move'])
                knee, to, _ = limb(P[u], to, la.length, lb.length, knee - P[u])
                R[u] = (R[u] @ la).rotation_difference(knee - P[u]).to_matrix() @ R[u]; R[l] = (R[l] @ lb).rotation_difference(to - knee).to_matrix() @ R[l]
                joint = P[u] + R[u] @ la + R[l] @ lb; pieces['_r'] = piece, joint + R[h] @ (Vector(grip['r']['at']) - H[h]) - piece.col[0] * k['slide'][0]
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)
            for s, o in SIDES:                                                   # the pieces, seen from the hands they hang on
                u, l, h, w = ('upperarm' + s, 'lowerarm' + s, 'hand' + s, 'weapon' + s); joint = P[u] + R[u] @ (H[l] - H[u]) + R[l] @ (H[h] - H[l]); back = own[s].inverted() @ R[h].inverted(); piece, at = pieces[s]
                p = rig.pose.bones[w]; q = (back @ piece @ zero[s] @ own[s]).to_quaternion(); p.location = back @ (at - joint - R[h] @ (home[s] - H[h]))
                if w in prev and q.dot(prev[w]) < 0: q.negate()
                prev[w] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)

        poses = [solve(f) for f in range(1, last + 1)]
        for s, o in SIDES:
            costs = []
            for R, P, k, pieces, hands in poses:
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
        # --- the cloth, from the way the pole moves
        way = [(np.array(solve(f)[3]['_l'][0]), np.array(solve(f)[3]['_l'][1])) for f in range(1, last + 1)]; ahead = source.stride * FPS / (last - 1) if source else 0
        cloth = banner_sim.run(way, FPS, clip['loop'], clip['wind'], ahead, still)
        if name == 'Idle': still = cloth['start']
        for f, pose in enumerate(cloth['poses'], 1):
            for b, (loc, q) in pose.items():
                p = rig.pose.bones[b]; q = Quaternion(q); p.location = loc
                if b in prev and q.dot(prev[b]) < 0: q.negate()
                prev[b] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
        # --- the half cape, from the way her body moves
        seen = []
        for f in range(1, last + 1): sc.frame_set(f); T = rig.pose.bones['spine_03'].matrix; r = T.to_3x3() @ rest['spine_03'].inverted(); seen.append((r, T.translation + r @ (H['cape_01'] - H['spine_03']), body()))
        fall = cape_sim.run(seen, shell, chain, FPS, clip['loop'], clip['wind'], ahead, cape_still, co0)
        if name == 'Idle': cape_still = fall['start']
        for f, turns in enumerate(fall['turns'], 1):
            up = seen[f - 1][0]
            for b, r in zip(CAPE, turns):
                p = rig.pose.bones[b]; q = (rest[b].inverted() @ up.inverted() @ r @ rest[b]).to_quaternion(); up = r
                if b in prev and q.dot(prev[b]) < 0: q.negate()
                prev[b] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
        turned = max(abs(np.diff(angle[s])).max() for s, _ in SIDES); print('CLIP', name, last, worst, f'hands turn round the haft {turned:.0f} deg a frame at most')
        n = {'w': 16, 'f': 16, 'a': 16, 'd': 16, 'c': 31, 'stand': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if name == 'Attack': x = [1, 3, 6, 8, 11, 15, 19, 21, 24, 27, 30, 33, 35, 37, 40, 42]; info[name].update(wbc2Frames=x, events={'hit': clip['hit']})
        if name == 'Convert': info[name]['wbc2Frames'] = [round(float(np.interp(i, (1, 9, 12, 15, 20, 24, 31), (1, 24, 29, 35, 42, 49, 73)))) for i in range(1, 32)]
        if name == 'Death': info[name]['wbc2Frames'] = [1, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19, 20, 21, 23, 26, 29]
        if 'act' in clip: info[name]['motion'] = [d['credit'] for d in clip['act'].d]
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump({c: info[c] for c in CLIPS if c in info}, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'axe-woman-clips.blend'), compress=True)


main()
