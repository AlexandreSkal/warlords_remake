"""The shape and the colours that make a Giant Bat of the Firebat (T671). Both have one skeleton and one mesh (shared-parts.json, "Bats").

Points are those of the rigged Firebat (dwarves/aafb rig/body v002): metres, facing -Y, +X its left, middle of the body at z .153.
`body` and `wing` move points; `paint` gives the colour of every pixel from its place, its part and the picture of the Firebat.
WBC2 (art/concepts/orcs/giant-bat/wbc2-details.md): slim dark brown spindle without stripes, one stripe of the team colour, ochre wings.
"""
import numpy as np

AXIS = .160                                                                       # height of the line the body gets slimmer round
#            y     half width of the Firebat, of the Giant Bat
WIDTH = np.array([(-.20, .102, .102), (-.12, .127, .117), (-.02, .145, .116), (.08, .157, .110), (.18, .160, .100), (.28, .155, .086),
                  (.38, .137, .067), (.45, .116, .054), (.50, .080, .044), (.52, .050, .036), (.54, .030, .024)])


def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def halves(y): return np.interp(y, WIDTH[:, 0], WIDTH[:, 1]), np.interp(y, WIDTH[:, 0], WIDTH[:, 2])


def body(p):
    p = np.array(p, float); a, b = halves(p[..., 1]); k = np.where(p[..., 1] < WIDTH[0, 0], 1, b / a)
    p[..., 0] *= k; p[..., 2] = AXIS + (p[..., 2] - AXIS) * k; return p


def wing(p):
    """The skin follows the side of the slimmer body; nothing moves farther out than .55 m."""
    p = np.array(p, float); a, b = halves(p[..., 1]); s = np.where(p[..., 0] < 0, -1, 1)
    pull = np.where(p[..., 1] < WIDTH[0, 0], 0, a - b) * (1 - smooth(abs(p[..., 0]), .14, .55)); p[..., 0] -= s * pull; return p


# ---- colours

def noise(p, scale, seed):
    """Smooth noise, -1 to 1, of points p stretched by scale (cycles a metre for each axis)."""
    n = 64; g = np.random.default_rng(seed).uniform(-1, 1, (n, n, n)).astype('f4'); q = p * np.asarray(scale, 'f4') + 1000; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); res = 0
    for d in np.ndindex(2, 2, 2): w = np.prod([f[..., a] if d[a] else 1 - f[..., a] for a in range(3)], 0); res = res + w * g[tuple((i[..., a] + d[a]) % n for a in range(3))]
    return res


def lerp(a, b, t): return a + (np.asarray(b, 'f4') - a) * np.asarray(t)[..., None]
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], 'f4') / 255
EARTH, BLACK, TAN, OCHRE, RUST, BONE, BLUE, STUB, EYE, GUM = map(rgb, ('4a3322', '1d1612', '9a7147', 'bd8526', '6e3b16', '2a221d', '2b5698', '4a2a20', '3a0d0a', '5a1814'))
EYES = (.0585, -.4415, .1580)                                                      # middle of the left eye


def matt_eyes(orm, pos):
    """The eyes of the Firebat are wet and shine white; here they are dull. orm: its picture, roughness in green."""
    d = np.sqrt((abs(pos[..., 0]) - EYES[0]) ** 2 + (pos[..., 1] - EYES[1]) ** 2 + (pos[..., 2] - EYES[2]) ** 2); t = 1 - smooth(d, .020, .028); orm[..., 1] = np.maximum(orm[..., 1], t * .92); return orm


def paint(src, pos, part):
    """src: h x w x 3 picture of the Firebat, 0 to 1 as shown; pos: place of each pixel on the FIREBAT; part: 0 body, 1 and 2 wings."""
    x, y, z = np.moveaxis(pos, -1, 0); ax = abs(x); v = src.max(-1); light = src.mean(-1); red = src[..., 0] - src[..., 1:].max(-1)
    # body and head: fur along the body, dark below, tan muzzle
    fur = noise(pos, (170, 26, 170), 1) * .6 + noise(pos, (360, 60, 360), 2) * .5; patch = noise(pos, (13, 8, 13), 3)
    q = body(pos); a, b = halves(y); up = np.clip((q[..., 2] - AXIS) / b, -1, 1)
    c = np.broadcast_to(EARTH, src.shape).copy(); c = lerp(c, BLACK, smooth(-up, -.15, .75) * .85); c = lerp(c, BLACK, smooth(patch, .1, .9) * .45)
    c = lerp(c, BLACK, smooth(y, -.33, -.26) * (1 - smooth(y, -.22, -.12)) * .35); c = lerp(c, STUB, smooth(y, .47, .515))
    head = 1 - smooth(y, -.385, -.31); old = np.clip(light / .30, 0, 1.6)                                  # the drawing of the face: eyes, nostrils and lips stay dark
    tip = (1 - smooth(y, -.500, -.462)) * (1 - smooth(z, .116, .150)) * (1 - .85 * smooth(ax, .014, .044))             # bare tan only at the end of the muzzle, fur everywhere else
    face = lerp(np.broadcast_to(EARTH * 1.15, src.shape), TAN, tip) * (np.clip(old, .30, 1.15) ** .7)[..., None]; c = lerp(c, face, head)
    crown = head * smooth(z, .165, .200); c = lerp(c, EARTH * .72, crown * .8)                                                  # a dark crown
    lid = np.exp(-((ax - EYES[0]) / .020) ** 2 - ((z - EYES[2] - .011) / .010) ** 2) * (y > -.475) * (part == 0); c = c * (1 - .50 * head * lid)[..., None]      # the fur hangs over the upper edge of the eye, a soft shadow
    ear = smooth(z + .55 * ax, .245, .262) * (y < -.30) * (part == 0); inner = smooth(red, .20, .62)
    c = lerp(c, lerp(np.broadcast_to(EARTH * 1.05, src.shape), TAN * 1.05, inner) * np.clip(v / (.42 + .30 * inner), .35, 1.25)[..., None], ear)
    c = c * (1 + .30 * fur * (1 - .75 * ear) * (1 - .6 * head))[..., None]
    eye = np.sqrt((ax - EYES[0]) ** 2 + (y - EYES[1]) ** 2 + (z - EYES[2]) ** 2); c = lerp(lerp(lerp(c, BLACK * .5, 1 - smooth(eye, .0100, .0145)), EYE, 1 - smooth(eye, .0070, .0095)), BLACK * .3, 1 - smooth(eye, .0024, .0046))
    # the one stripe, a spindle from the shoulders to near the rear end
    half = .036 * np.clip(smooth(y, -.215, -.02), 0, 1) * (1 - smooth(y, .18, .47)); edge = abs(q[..., 0]) + .004 * fur
    c = lerp(c, BLUE[None, None] * (1 + .22 * fur[..., None]), (part == 0) * (1 - smooth(edge, half - .003, half + .003)) * (up > .1) * (half > .002))
    # wings: the leather keeps its veins and creases, red becomes ochre with rust; bones and rims go from grey to black brown
    tone = np.clip(v / .90, .25, 1.12) ** 1.25; tone = np.where(red > .22, 1 - (1 - tone) * .62, tone);                      # calm leather: the creases of the Firebat stay, but faint
    streak = noise(pos, (9, 3.5, 9), 5) * .6 + noise(pos, (28, 9, 28), 6) * .5
    skin = np.broadcast_to(OCHRE, src.shape); skin = lerp(skin, RUST, smooth(streak, .10, .75) * .75); skin = lerp(skin, RUST * .8, smooth(1 - tone, .10, .7) * .8) * (tone * (1 + .10 * noise(pos, (60, 60, 60), 7)))[..., None]
    bone = BONE * (np.clip(light / .26, .25, 1.9))[..., None]; w = lerp(bone, skin, smooth(red, .22, .38))
    under = abs(ax - (.712 - .10 * smooth(y, -.15, .36))) < .034; w = np.where((under & (y > -.17) & (v < .55))[..., None], BONE * np.clip(v / .30, .4, 1.7)[..., None], w)   # the finger seen from below was drawn dark red
    thumb = (abs(ax - .715) < .085) * smooth(-y, .160, .174) * smooth(red + .6 * (light > .55), .15, .30); horn = lerp(TAN * np.clip(light / .42, .45, 1.15)[..., None], BLACK * 1.5, smooth(-y, .265, .30)); w = lerp(w, horn, thumb)
    return np.clip(np.where((part > 0)[..., None], w, c), 0, 1)
