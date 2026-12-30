"""Places and sizes of the Gobshooter in metres, shared by its solid, its light model and its bones (T675).
Front -Y, +X its own left, ground 0. WBC2 (ASGS) gives the parts, the approved views the proportions."""
import math
from mathutils import Vector as V

R = .47                                                                                           # wheel
WHEEL_Y, WHEEL_IN, WHEEL_OUT, AXLE, PLANKS = -1.30, .47, .80, .40, 12
NOSE, TAIL, LOW, TOP = -1.86, 1.66, .50, .86                                                      # beam
BEAM, GROOVE, RAIL, FLOOR = .185, .085, .030, .74                                                  # half widths; the rail stands on the beam; floor of the groove
LOZENGES = (-.62, -.08, .46)
LOZENGE = [(-.235, .015), (-.120, .135), (.035, .165), (.150, .105), (.230, .025), (.185, -.070), (.055, -.160), (-.130, -.130)]      # outline of a plate: long, no two sides alike
PLATES = [[(a * k * m, b * n) for a, b in LOZENGE][::1 if m * n > 0 else -1] for k, m, n in ((1.04, 1, 1), (.92, -1, 1), (1.0, 1, -1))]                   # each of the three laid another way
GRIP = .094                                                                                       # half side of the square grip of the bow
BOW_Y, BOW_Z = -1.76, .985
LIMB = [(0, BOW_Y, BOW_Z, .082), (.22, BOW_Y + .004, BOW_Z, .086), (.52, -1.70, BOW_Z + .006, .084), (.82, -1.57, BOW_Z + .025, .074), (1.06, -1.37, BOW_Z + .055, .062), (1.20, -1.17, BOW_Z + .085, .052), (1.245, -1.06, BOW_Z + .100, .050)]
BOUND = (.25, .74)                                                                                # where the rope rings are
BALL = .108
KNOB = V((1.268, -.985, BOW_Z + .110))                                                            # ball at the tip
SEAT_Y, SEAT_Z = .56, .955                                                                        # middle and floor of the seat
SEAT_W, SEAT_F, SEAT_B, BACK_H = .265, -.34, .27, .56                                              # half width; front and back edge from the middle; height of the back
BACK_TOP = (SEAT_Y + SEAT_B + .10, SEAT_Z + BACK_H)                                                # y, z of its upper edge
RING = V((.335, SEAT_Y + .20, SEAT_Z + .075))                                                      # where the string holds the seat
TIP = KNOB + (RING - KNOB).normalized() * (BALL - .01)
STRING = .021
TOW_Z = TOP + .070
WINCH = (1.36, 1.07)                                                                              # y, z of its axle
CHEEK, GEAR_X, GEAR_R, TEETH, CRANK_X = .205, .272, .245, 16, .45
CHEEKS = [(1.02, .56), (1.02, .90), (1.20, 1.14), (1.27, 1.22), (1.45, 1.22), (1.53, 1.12), (1.70, 1.10), (1.72, .90), (1.70, .54), (1.40, .48)]
LEG = [(1.42, .62), (1.74, .62), (1.69, .02), (1.50, .02)]


def gear(teeth, outer):
    """Outline of a gear wheel, blunt teeth .86 deep, as those of the Ore Mine."""
    out, inner = [], .86 * outer
    for k in range(teeth):
        for f, r in ((.02, inner), (.20, outer), (.52, outer), (.70, inner)): a = 2 * math.pi * (k + f) / teeth; out.append((r * math.cos(a), r * math.sin(a)))
    return out


def spline(points, steps):
    """Smooth curve through points of any size (Catmull-Rom)."""
    p = [tuple(points[0])] + [tuple(q) for q in points] + [tuple(points[-1])]; out = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p[i - 1], p[i], p[i + 1], p[i + 2])))
    return out + [p[-2]]


# Side line of the seat, from the front lip to the top of the back: y, z, half width, then y, z of the edge of its side wall
SECTION = [(SEAT_F, .035, .240, SEAT_F - .012, .070), (-.20, 0, .258, -.215, .108), (.06, 0, .268, -.045, .180), (SEAT_B - .04, .045, .272, .090, .300), (SEAT_B + .045, .29, .262, .212, .445), (SEAT_B + .10, BACK_H, .238, SEAT_B + .085, BACK_H + .020)]


def seat_shell(n, m):
    """Rows of points of the bent leather shell; the sides stand up and rise to the back."""
    line = spline(SECTION, 8); rows = []
    for i in range(2 * n + 1):
        q = i / (2 * n) * (len(line) - 1); k = min(int(q), len(line) - 2); y, z, w, ty, tz = (a + (b - a) * (q - k) for a, b in zip(line[k], line[k + 1]))
        dip = max(0, 1 - q / 7)                                                                   # the front lip rolls forward and hangs in the middle
        rows.append([(x * w, SEAT_Y + y + (ty - y) * h - .035 * dip * max(0, 1 - x * x), SEAT_Z + z + (tz - z) * h - .020 * dip * max(0, 1 - x * x)) for x, h in ((-1.10, 1), (-1.05, .5), (-.93, .06), (-.5, 0), (0, 0), (.5, 0), (.93, .06), (1.05, .5), (1.10, 1))])
    return rows


def seat_rim(n, m):
    """Points round the edge of the shell."""
    g = seat_shell(n, m); return [r[0] for r in g] + list(g[-1])[1:] + [r[-1] for r in g[:-1]][::-1] + list(g[0])[::-1][1:]


def cloth_sheet(cols, rows):
    """The blue cloth over the back of the seat: a short flap in front, the long one behind."""
    y, z = BACK_TOP; line = [(-.055, -.13), (-.035, -.04), (-.005, .035), (.03, .050), (.040, .005), (-.001, -.12), (-.030, -.25), (-.057, -.38), (-.100, -.49)]; out = []
    for i in range(rows):
        dy, dz = line[i]; out.append([(-.235 + .47 * j / (cols - 1), y + dy + (.012 * math.sin(j * 1.9 + i * .7) if i > 4 else 0), z + dz - (.018 * abs(math.sin(j * 2.3)) if i == rows - 1 else 0)) for j in range(cols)])
    return out
