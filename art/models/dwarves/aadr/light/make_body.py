"""High detail body of the Dragon, modelled in Blender on its approved drawings (T505).

blender -b --factory-startup -P make_body.py -- <views/body/v001> <out/body-high.glb> [voxel]

Tripo's file server refuses downloads on this PC, so the body is ours. The trunk has the outline of the left view and
the width of the top view; legs, horns, spikes and claws are round bars measured on the left, front and back views.
Units while building: 1 = snout to tail, x to the left of the dragon, u from the snout backwards, v down from the horn tips.
Written: front +X, up +Z, left +Y, 1 long, origin at u .40, v .09, the middle of the chest.
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *

T0 = time.time(); src, out = sys.argv[sys.argv.index('--') + 1:][:2]; S = float((sys.argv[sys.argv.index('--') + 1:] + ['.0008'])[2]); LEN = 1842; N = 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
pic = {v: read(os.path.join(src, v + '.png')) for v in ('left', 'top', 'bottom', 'front-large', 'back-large')}

# Trunk: top, bottom, half width and roundness along u. Legs, horns and spikes were taken out of the outlines by eye.
TOP = [(0, .0665), (.002, .0619), (.008, .0560), (.018, .0494), (.035, .0418), (.051, .0347), (.067, .0255), (.078, .0195), (.084, .0181), (.094, .0179), (.108, .0215), (.122, .0269), (.143, .0333), (.165, .0418), (.181, .0472), (.198, .0521), (.214, .0554), (.230, .0559), (.246, .0548), (.263, .0505), (.279, .0456), (.295, .0418), (.312, .0418), (.328, .0451), (.344, .0478), (.360, .0489), (.377, .0478), (.393, .0461), (.409, .0440), (.426, .0423), (.442, .0413), (.458, .0418), (.474, .0434), (.491, .0467), (.507, .0521), (.523, .0575), (.540, .0624), (.556, .0668), (.572, .0700), (.588, .0733), (.605, .0755), (.637, .0782), (.670, .0809), (.702, .0825), (.735, .0841), (.768, .0858), (.800, .0869), (.833, .0874), (.865, .0879), (.898, .0890), (.914, .0890), (.924, .0883), (.931, .0869), (.947, .0782), (.955, .0775), (.963, .0782), (.979, .0831), (1, .0893)]
LOW = [(0, .0690), (.002, .0722), (.010, .0728), (.018, .0727), (.035, .0706), (.051, .0700), (.067, .0711), (.084, .0733), (.100, .0711), (.116, .0700), (.132, .0711), (.149, .0765), (.165, .0847), (.181, .0934), (.198, .0999), (.214, .1053), (.230, .1102), (.246, .1135), (.263, .1190), (.280, .1265), (.300, .1325), (.328, .1357), (.344, .1384), (.360, .1406), (.377, .1417), (.393, .1422), (.409, .1406), (.426, .1368), (.442, .1330), (.458, .1300), (.490, .1255), (.520, .1200), (.556, .1156), (.588, .1135), (.621, .1124), (.654, .1102), (.686, .1091), (.719, .1075), (.751, .1059), (.784, .1042), (.817, .1026), (.849, .1010), (.882, .0988), (.898, .0977), (.914, .0972), (.924, .0980), (.931, .0993), (.947, .1064), (.955, .1064), (.963, .1053), (.979, .0977), (1, .0893)]
WIDE = [(0, .001), (.002, .0035), (.010, .0080), (.018, .0108), (.026, .0119), (.035, .0125), (.051, .0149), (.064, .0180), (.074, .0215), (.084, .0232), (.100, .0252), (.116, .0268), (.149, .0262), (.165, .0269), (.198, .0269), (.214, .0274), (.230, .0285), (.246, .0301), (.263, .0320), (.279, .0350), (.295, .0390), (.312, .0450), (.328, .0525), (.344, .0590), (.360, .0640), (.393, .0692), (.426, .0725), (.458, .0725), (.490, .0690), (.515, .0630), (.540, .0565), (.556, .0520), (.572, .0466), (.588, .0404), (.605, .0366), (.637, .0323), (.670, .0290), (.702, .0263), (.735, .0236), (.768, .0209), (.800, .0182), (.833, .0160), (.865, .0138), (.898, .0117), (.914, .0111), (.924, .0125), (.931, .0155), (.947, .0209), (.963, .0182), (.979, .0106), (1, .0004)]
ROUND = [(0, 2), (.03, 1.9), (.07, 2.1), (.12, 2.2), (.20, 2.1), (.40, 2.2), (.60, 2), (.92, 2), (.94, 1.45), (1, 1.4)]
f = Field((-S * 2, -.012, -.016), (.105, 1.012, .305), S); x, u, v = np.meshgrid(*f.axes, indexing='ij', sparse=True); u1 = u.ravel()


def line(rows, k):
    q = np.interp(u1, *zip(*rows)); w = np.hanning(2 * k + 3)[1:-1]; return np.where((u1 > .012) & (u1 < .99), np.convolve(np.pad(q, k, 'edge'), w / w.sum(), 'valid'), q)[None, :, None].astype(np.float32)


k = round(.007 / S); top, low, w, e = (line(q, k) for q in (TOP, LOW, WIDE, ROUND)); mid, h = (top + low) / 2, np.maximum((low - top) / 2, 5e-4)
a, b = np.abs(x) / w, np.abs(v - mid) / h; q = np.maximum((a ** e + b ** e) ** (1 / e), 1e-3); g = q ** (1 - e) * np.sqrt((a ** (e - 1) / w) ** 2 + (b ** (e - 1) / h) ** 2)
f.d[:] = (q - 1) / np.maximum(g, .2 / np.maximum(w, h)); f.d[:, (u1 < .0005) | (u1 > .9995)] = .05; del a, b, q, g

# Head, measured on the left and the top view four times enlarged: corner of the cut at 90, 740.
H = lambda *rows: [(lat / 7368, (X / 4 - 12) / LEN, (Y / 4 - 20) / LEN, r / 7368) for X, Y, lat, r in rows]
f.melt(f.bar(H((690, 520, 105, 80), (730, 535, 105, 85))), .012)                                                       # jaw muscle
f.melt(f.bar(H((270, 448, 55, 14), (340, 425, 66, 19), (420, 395, 86, 22), (500, 350, 118, 27), (590, 322, 134, 30))), .006)   # brow
f.melt(f.bar(H((560, 455, 118, 26), (470, 480, 100, 22), (360, 505, 80, 14))), .008)                                         # cheek bone
f.melt(f.bar(H((490, 398, 150, 30), (530, 396, 158, 30)), smooth=False), -.003)                                               # eye hollow
f.melt(f.bar(H((511, 396, 134, 27), (513, 396, 134, 27)), smooth=False), .0008)
f.melt(f.bar(H((495, 372, 138, 8), (520, 366, 146, 10), (560, 385, 146, 8))), .0025)                                         # lid
f.melt(f.bar(H((112, 528, 76, 20), (120, 522, 82, 19)), smooth=False), -.0015)                                                # nostril
MOUTH = np.array([(70, 600), (120, 590), (270, 548), (400, 514), (520, 492), (620, 496), (700, 488)], float); um, vm = (MOUTH[:, 0] / 4 - 12) / LEN, (MOUTH[:, 1] / 4 - 20) / LEN
f.d += (.0016 * np.exp(-((v - np.interp(u, um, vm)) / .0011) ** 2) * ((u > um[0]) & (u < um[-1])) * np.clip((um[-1] - u) / .01, 0, 1) * (x > .003)).astype(np.float32)
f.melt(f.bar(H((770, 425, 120, 56), (830, 424, 200, 50), (920, 425, 292, 38), (1020, 428, 392, 22), (1120, 432, 486, 3)), (1, 1, .8)), .008)      # cheek spike

# Legs, measured on the left view three times enlarged, corner at 560, 800; the sides come from the front and the back view.
G = lambda *rows: [(lat, (458 + X / 3) / LEN, (40 + Y / 3) / LEN, r / 3 / LEN) for X, Y, lat, r in rows]
only = np.full_like(f.d, .05)                                                                                          # distance to the legs alone, for the colours
horny = np.full_like(f.d, .05)


def leg(part, k):
    f.melt(part, k)
    if flesh is not None: cut = part[0]; flesh[cut] = np.minimum(flesh[cut], part[1])
    only[part[0]] = np.minimum(only[part[0]], part[1])
flesh = None
def horn(part, k):
    global flesh
    if flesh is None: flesh = f.d.copy()                                                                                # the legs that follow only touch their own claws
    f.melt(part, k); horny[part[0]] = np.minimum(horny[part[0]], part[1])


leg(f.bar(G((262, 255, .0360, 96), (274, 350, .0470, 122), (293, 480, .0525, 114), (312, 590, .0520, 104), (315, 690, .0512, 100), (305, 800, .0505, 74), (298, 900, .0500, 62), (292, 975, .0505, 62)), (.78, 1, 1)), .024)
leg(f.bar(G((372, 575, .0515, 42), (378, 620, .0515, 36))), .010)                                                      # elbow
for (X, lat), tip in zip(((195, .0405), (265, .0512), (335, .0618)), (1206, 1213, 1210)):
    leg(f.bar(G((292 + (X - 265) * .35, 955, .0508 + (lat - .0512) * .55, 34), (X + 8 + (265 - X) * .2, 1035, .0512 + (lat - .0512) * .85, 32), (X, 1082, lat, 31))), .0035)
    horn(f.bar(G((X - 4, 1088, lat, 25), (X - 12, 1125, lat + .0004, 23), (X - 12, 1165, lat + .0006, 14), (X, tip, lat, 2))), .0008)
leg(f.bar(G((1345, 290, .0420, 130), (1338, 420, .0570, 168), (1315, 560, .0620, 148), (1345, 660, .0622, 122), (1450, 755, .0612, 98), (1545, 830, .0600, 78)), (.78, 1, 1)), .026)
leg(f.bar(G((1545, 830, .0598, 76), (1588, 890, .0598, 68), (1588, 960, .0600, 61), (1583, 1050, .0600, 60), (1572, 1130, .0600, 64))), .008)
leg(f.bar(G((1610, 835, .0600, 44), (1614, 870, .0600, 42))), .010)                                                    # heel
for (X, Y, lat), way in zip(((1432, 1225, .0470), (1470, 1300, .0598), (1568, 1272, .0725)), ((1403, 1255, 1385, 1315, 1393, 1396), (1459, 1318, 1450, 1385, 1476, 1462), (1553, 1290, 1557, 1350, 1588, 1415))):
    leg(f.bar(G((1572 + (X - 1520) * .3, 1115, .0600 + (lat - .0600) * .5, 38), ((X + 1572) / 2 - 8, (Y + 1115) / 2 + 5, .0600 + (lat - .0600) * .85, 34), (X, Y, lat, 34))), .0035)
    horn(f.bar(G((*way[:2], lat, 27), (*way[2:4], lat + .0005, 22), (*way[4:], lat, 2))), .0008)
horn(f.bar(H((622, 318, 128, 28), (700, 297, 205, 38), (790, 284, 285, 42), (870, 258, 325, 40), (935, 218, 336, 38), (1010, 172, 316, 33), (1095, 133, 270, 25), (1185, 108, 205, 14), (1280, 100, 138, 3))), .0012)

d = f.d; n0 = int(np.argmin(np.abs(f.axes[0]))); half = d[n0:]; whole = np.concatenate([half[:0:-1], half]); f.lo[0] = -f.s * (len(half) - 1); co, quads = f.skin(whole)
side = np.stack([np.abs(co[:, 0]), co[:, 1], co[:, 2]], 1); f.lo[0] = f.axes[0][0]; print('shape', len(co), 'corners', round(time.time() - T0), 's', flush=True)
o = body('body_high', np.stack([.40 - co[:, 1], co[:, 0], .09 - co[:, 2]], 1), quads); me = o.data; m = o.modifiers.new('s', 'SMOOTH'); m.factor, m.iterations = .5, 2; bpy.ops.object.modifier_apply(modifier='s')
is_leg = np.clip(.5 - seams(f, only, side) / .008, 0, 1); is_horn = np.clip(.5 + (seams(f, flesh, side) - seams(f, horny, side)) / .0008, 0, 1)
p, no = points(me), points(me, 'vertices', 'normal'); X, U, V = p[:, 1], .40 - p[:, 0], .09 - p[:, 2]

# Colours. White, horn and claws are taken out of the skin and filled from around them; the eye and the teeth stay.
yy, xx = np.mgrid[0:N, 0:N]; skin, gold = {}, None
for name, a in pic.items():
    figure = shrink(a.min(-1) < .86, 4); bone = (a[..., 1] > a[..., 0] * .56) & (a[..., 0] > .30)
    if name == 'left':
        face = (xx < 90 + 700 / 4) & (yy > 740 + 340 / 4) & (yy < 740 + 620 / 4) & (xx > 95); gold = fill(a, figure & shrink(bone & ~face, 2)); gold = calm(gold, 6); bone &= ~face
    if name in ('front-large', 'back-large'): bone &= ~((np.abs(xx - 1024) < 200) & (yy > 340) & (yy < 640) & (name == 'front-large'))
    bone = shrink(bone, 2)                                                                                            # single bright scales are not bone
    for _ in range(10): bone = bone | np.roll(bone, 1, 0) | np.roll(bone, -1, 0) | np.roll(bone, 1, 1) | np.roll(bone, -1, 1)
    good = figure & ~bone
    if name == 'top': good &= ~((yy > 122) & (yy < 146) & (np.abs(xx - 1024) > 8) & (np.abs(xx - 1024) < 22))                       # nostrils: the side view has them
    if name == 'bottom':                                                                                             # the feet hide the belly: hide from between them
        plain, clean = a.copy(), good.copy()
        for r0, r1, way in ((655, 830, 170), (985, 1160, -165)):
            q = np.clip(np.minimum(yy - r0, r1 - yy) / 14, 0, 1) * np.clip((np.abs(xx - 1024) - 36) / 14, 0, 1); a = a * (1 - q[..., None]) + np.roll(plain, -way, 0) * q[..., None]; good = np.where(q > 0, np.roll(clean, -way, 0), good)
    skin[name] = fill(a, good)
c = lambda q: (102 + q * LEN) / N; big = (.5 + X * LEN / (321 / 1097) / N, (123 + (V + .0) * LEN / (321 / 1097)) / N); wide = 1097 / 321
frame = (123 + V * LEN * wide) / N
s4 = lambda q: np.maximum(q, 0) ** 4
nx, nu, nz = np.abs(no[:, 1]), -no[:, 0], no[:, 2]; limb = np.clip(is_leg, 0, 1); snout = np.clip((.022 - U) / .010, 0, 1); ahead = s4(-nu) * np.maximum(limb, snout); behind = s4(nu) * limb
under, above = s4(-nz) * (1 - limb), s4(nz) * (1 - limb); hide = 1 - is_horn; eye = np.hypot(U - (513 / 4 - 12) / LEN, V - (396 / 4 - 20) / LEN) < .0075; above[eye] = 0; under[eye] = 0
views = {'side': (skin['left'], c(U), (760 + V * LEN) / N, (nx ** 4 + 4e-3) * hide), 'above': (skin['top'], .5 - X * LEN / N, c(U), above * hide), 'under': (skin['bottom'], .5 + X * LEN / N, c(U), under * hide),
         'ahead': (skin['front-large'], .5 + X * LEN * wide / N, frame, ahead * hide), 'behind': (skin['back-large'], .5 - X * LEN * wide / N, frame, behind * hide), 'horn': (gold, c(U), (760 + V * LEN) / N, is_horn * 1.)}
print('colour', round(time.time() - T0), 's', flush=True)
dress(o, views, 4096, out, .62); print('done', round(time.time() - T0), 's', p.min(0).round(4), p.max(0).round(4))
