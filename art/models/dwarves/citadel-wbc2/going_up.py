"""The clay Citadel going up, level 1 (T413): every piece of the work and its hours. Plain numpy, on raising.py.

Stage 1 is p = 0.30 and stage 2 is p = 0.56: there the approved stages themselves stand, piece by piece. Before, between
and after them the clay rises layer by layer on the faces of the finished building.

    works = everything(<dir with places-1.pickle>)      from `make_light.py ... places`, then align_places.py
    co = works.at(p)                                    the corners at that progress; what is away lies deep under the ground
"""
import math
import pickle
from pathlib import Path

import numpy as np

import raising as r
from raising import AFTER, MAIN, UP, chart, dome, main_r, outward, rise, sequence

STAGES = {1: .30, 2: .56}
CYCLE = .13
FIRST = STAGES[1] - (1 + r.Crane.AT) * CYCLE
DOOR, HEAD = .76, 3.12
ONE, TWO = .290, .540             # the approved stages take over; from there on the next layers are laid on them
READY = {"body": .706, "wing-left": .606, "wing-right": .610, "gate": .640}
CLOSED = .768                     # the floor of the roof lies: nobody sees the inside any more
PLATES = FIRST + 4 * CYCLE        # the last load of the crane


def doorway(G, radius):
    def gap(i):
        a = (G.angle[i] + math.pi) % math.tau - math.pi
        x = abs(radius * math.sin(a))
        return HEAD * max(0, 1 - x / DOOR) ** (1 / 2.2) if x < DOOR - 1e-4 and abs(a) < math.pi / 2 else 0.0
    return gap


def inside_main(v):
    """What stands inside the main wall below its top is not built."""
    return v[2] < 5.2 and math.hypot(v[0] - MAIN[0], v[1] - MAIN[1]) < main_r(v[2]) - .30


def top_of(pieces, G):
    """Height of an approved wall under work at each column, from the outer edge of its top."""
    rows = []
    for p in pieces:
        for v in p["co"]:
            c = G.centre(v[2])
            i = int(np.argmin(abs((G.angle - math.atan2(v[0] - c[0], c[1] - v[1]) + math.pi) % math.tau - math.pi)))
            if np.hypot(*(v[:2] - c)) > np.hypot(*(G.at(i, v[2])[0][:2] - c)) - .10 and v[2] > .3:
                rows.append((math.atan2(v[0] - c[0], c[1] - v[1]), v[2]))
    rows = np.array(sorted(rows))
    a = (G.angle + math.pi) % math.tau - math.pi
    return np.interp(a, rows[:, 0], rows[:, 1], period=math.tau)


def clay(w, data):
    S, raw = data["stages"], r.Raw(data)
    part = lambda s, name: [p for p in S[s] if p["part"] == name and p["group"] == "wall"]  # noqa: E731
    walls = (("body", "body", .70, ((.066, .284, 4), (.326, .532, 10), (.586, .698, 4)), 5.0),
             ("wing-left", "wing", .50, ((.074, .280, 3), (.334, .505, 7), (.580, .600, 1)), 0),
             ("wing-right", "wing", .50, ((.078, .282, 3), (.338, .510, 7), (.584, .604, 1)), 0),
             ("gate", "tower", .36, ((.070, .276, 4), (.330, .528, 10), (.590, .632, 2)), 1.2))
    for name, kind, thick, hours, door in walls:
        whole = next(p for p in part(3, name) if chart(p) == kind)
        G = r.Round(whole)
        extra = []
        if door:
            extra = [math.asin(s * x / door) for s in (-1, 1) for x in (.22, .5, .68, DOOR)] + [0.0]
        if name == "body":
            extra += [math.radians(d + e) for d in (96, 180, 264) for e in (-.3, .3)]
        G = G.with_columns(extra)
        c = r.Clay(w, raw, G, thick, None if name == "body" else inside_main, doorway(G, door) if door else None)
        tops = {s: [p for p in part(s, name) if "-top-" in str(p["chart"])] for s in (1, 2)}
        t1, t2 = (np.maximum(top_of(tops[s], G), 0) for s in (1, 2))
        c.raise_(G.z[:, 0], t1, hours[0], ONE, lambda i: ONE, ONE)
        c.raise_(t1, t2, hours[1], TWO, lambda i: TWO, TWO)
        done = READY[name]
        c.raise_(t2, G.z[:, -1], hours[2], done, lambda i, done=done, name=name: CLOSED if name == "body" else done + .03, CLOSED)
        for s, a, b, cover in ((1, ONE, TWO, .345), (2, TWO, done, hours[2][0] + .012 if name != "body" else .612)):
            for p in part(s, name):
                n = str(p["chart"])
                if chart(p) == kind:
                    w.piece(p, a, b, (0, 0, 0), leaves=False)
                elif "-top-" in n or "-step-" in n:
                    w.piece(p, a, cover, (0, 0, 0), leaves=False)
                elif n.endswith(("-inside", "-arch")):
                    w.piece(p, a, b if s == 1 else CLOSED, (0, 0, 0), leaves=False)
        w.piece(whole, done, AFTER, (0, 0, 0))
    # The brick red line along the foot; behind the main wall it is only laid with the finished building.
    for name, t in (("body", .060), ("wing-left", .068), ("wing-right", .072), ("gate", .064)):
        foot = next(p for p in part(3, name) if chart(p) == "foot")
        if name == "body":
            w.piece(foot, t, AFTER, rise(foot), dur=.02)
        else:
            low = next(p for p in part(1, name) if chart(p) == "foot")
            w.piece(low, t, READY[name], rise(low), dur=.02, leaves=False)
            w.piece(foot, READY[name], AFTER, (0, 0, 0))
    return part


def parts(w, S, part):
    """Frames, iron, roof and door."""
    find = lambda name, kind: next(p for p in part(3, name) if chart(p) == kind)  # noqa: E731
    for i, p in enumerate(p for p in part(3, "body") if chart(p) == "arch"):
        w.piece(p, .508 + .006 * i, AFTER, outward(p, .5), dur=.012)
    door = part(3, "door")
    hung = [p for p in door if chart(p) in ("brick", "ball", "torus")]
    lying = [p for p in S[2] if p["part"] == "stock" and (p["mat"] == "door" or chart(p) in ("ball", "torus"))]
    assert len(hung) == len(lying) == 10
    for p, t in ((find("door", "porch"), .500), (find("door", "arch"), .508), (find("door", "plate"), .524)):
        w.piece(p, t, AFTER, (0, -.5, .1), dur=.012)
    for i, (p, q) in enumerate(zip(hung, lying)):
        w.piece(q, .452 + .003 * i, .740 + .0016 * i, (0, 0, .4), dur=.008)
        w.piece(p, .748 + .0018 * i, AFTER, (0, -.6, 0), dur=.009)
    # Domes: they were fitted together on the ground; now they go up plate by plate.
    waits = [p for p in S[2] if p["part"] == "stock" and chart(p) == "dome"]
    up = [find("wing-left", "dome"), find("wing-right", "dome"), find("gate", "dome"), find("roof", "dome")]
    plan = (((.440, .468), (.640, .712), 8, 3), ((.452, .480), (.652, .722), 8, 3), ((.476, .492), (.682, .716), 7, 2), ((.490, .502), (.806, .828), 11, 1))
    for q, p, (come, go, sectors, rows) in zip(waits, up, plan):
        dome(w, q, *come, sectors=sectors, rows=rows, end=2.0)
        taken = w.rows[-sectors * rows:]
        for i, row in enumerate(taken):  # the last plate that was fitted is the first one taken
            row["end"][:] = go[0] - .006 + (go[1] - go[0]) * (len(taken) - 1 - i) / len(taken)
            row["final"][:] = False
        dome(w, p, *go, sectors=sectors, rows=rows)
    r.stack_of_plates(w, up[1], 10, PLATES, PLATES + .56 * CYCLE)
    for name, t in (("wing-left", READY["wing-left"] + .012), ("wing-right", READY["wing-right"] + .012), ("gate", READY["gate"] + .012)):
        w.piece(find(name, "rim"), t, AFTER, (0, 0, .3), dur=.010)
    # Roof: pale rim, blue ring in eight pieces, floor, then the clay disc.
    w.piece(find("roof", "rim"), .710, AFTER, (0, 0, .3), dur=.010)
    ring = find("roof", "ring")
    c = np.array([ring["co"][list(f)].mean(0) for f in ring["faces"]])
    eighth = (np.arctan2(c[:, 0], c[:, 1] - MAIN[1]) / math.tau % 1 * 8).astype(int)
    for i in range(8):
        w.piece(ring, .722 + .0045 * i, AFTER, outward(ring, .5) + (0, 0, .25), use=eighth == i, dur=.010)
    arcs = [p for p in S[2] if p["part"] == "stock" and (p["chart"] == "ring" or str(p["chart"]).startswith("arc") or chart(p) == "arc end")]
    assert len(arcs) == 24
    for i in range(6):
        for p in arcs[4 * i:4 * i + 4]:
            w.piece(p, .500 + .004 * i, .750 - .006 * i, (0, 0, .4), dur=.009)
    floor = find("roof", "floor")
    w.piece(floor, CLOSED - .012, AFTER, (0, 0, .25), dur=.010)
    for kind, t in (("disc-side", .772), ("disc", .772)):
        w.piece(find("roof", kind), t, AFTER, (0, 0, -.46), dur=.030)


def props(w, S):
    """[WBC2] First the iron posts, then the rail; the banners come last."""
    mine = [p for p in S[3] if p["group"] == "props"]
    for side, late in (("ring-left", 0), ("ring-right", .006)):
        P = [p for p in mine if p["part"] == side]
        posts = [p for p in P if p["mat"] == "iron" and chart(p) != "torus"]
        posts.sort(key=lambda p: (round(math.atan2(*(r.middle(p)[:2] - (math.copysign(6.06, r.middle(p)[0]), -5.3))), 1), r.middle(p)[2]))
        sequence(w, posts, .190 + late, .262 + late, AFTER, AFTER)
        w.piece(next(p for p in P if chart(p) == "torus"), .486 + late, AFTER, (0, 0, .6), dur=.014)
        for p in P:
            if p["mat"] == "cap":
                w.piece(p, .868 + late, AFTER, (0, 0, .8), dur=.014)
            elif p["mat"] == "cloth":
                w.piece(p, .888 + late, AFTER, (p["co"] - (0, 0, p["co"][:, 2].max())) * (0, 0, -.97), dur=.024)
    sequence(w, [p for p in mine if p["part"] == "path"], .215, .270, AFTER, AFTER)


def climb(w, pieces, stops, end, turn=0):
    """Copies of a shutter, each coming from the place of the one before."""
    old = None
    for j, (t, dur, where) in enumerate(stops):
        for n, p in enumerate(pieces):
            co = where(p["co"])
            w.piece(p, t + (.008 * n / len(pieces) if j == 0 else 0), stops[j + 1][0] if j + 1 < len(stops) else end + .008 * (1 - n / len(pieces)),
                    (0, 0, .5) if old is None else old(p["co"]) - co, lambda _, co=co: co, dur=dur, leaves=False, turn=turn)
        old = where


def site(w, data):
    S, T = data["stages"], r.Timber(data)
    w.pic_now = r.SITE
    one, two = S[1], S[2]
    for i in range(3):
        w.piece(one[i], .045, TWO, (one[i]["co"] - r.middle(one[i])) * (-.98, -.98, 0), dur=.03, leaves=False)
        w.piece(two[i], TWO, CLOSED, (0, 0, 0), leaves=False)
    w.piece(one[3], .100, TWO, rise(one[3]), dur=.02, leaves=False)
    w.piece(two[3], TWO, AFTER - 1.24, (0, 0, 0), leaves=False)
    # Stage 1: two shutters, beams across the walls, boards on them, a ladder.
    sequence(w, one[4:38], .262, .280, .312, .322)
    sequence(w, one[38:72], .266, .284, .314, .324)
    sequence(w, [*one[72:76], *one[76:80], *one[80:86]], .268, .284, .3125, .322)
    sequence(w, one[86:95], .240, .250, .322, .330)
    # Stage 2: scaffold behind, decks under the windows, boards on wings and gate, an upper floor, a gangway.
    sequence(w, two[4:8], .372, .380, .922, .930)
    sequence(w, [*two[43:47], *two[8:43]], .382, .424, .905, .922)
    sequence(w, two[47:63], .424, .434, .900, .905)
    for deck, ladder, boards in ((two[63:76], two[76:85], two[85:88]), (two[88:101], two[101:110], two[110:113])):
        sequence(w, deck, .432, .452, .582, .590)
        sequence(w, ladder, .452, .460, .578, .582)
        sequence(w, boards, .520, .532, .573, .578)
    sequence(w, two[113:118], .534, .542, .576, .584)
    sequence(w, two[186:193], .476, .488, .584, .592)
    sequence(w, [*two[193:198], *two[198:212]], .470, .506, CLOSED, CLOSED, leaves=False)
    sequence(w, two[198:212], .588, .606, CLOSED, CLOSED, lambda c: r.turned(c, 180, MAIN) + (0, 0, .004), turn=180, leaves=False)
    sequence(w, [*two[214:220], *two[212:214]], .528, .542, .572, .582)
    # Shutters climb with the main wall, in two pairs; one pair waits at stage 2.
    t0, t1, n = .326, .532, 10
    dt = (t1 - t0) / n
    for deg, pieces in ((48, two[118:152]), (214, two[152:186])):
        top = 5.25 if deg == 48 else 5.59

        def where(z, turn=0, top=top):
            k = main_r(z) / main_r(top)
            mid = np.array((*MAIN, 0))
            return lambda c: r.turned((c - mid) * (k, k, 1) + mid, turn, MAIN) + (0, 0, z - top)
        for turn, late in ((0, 0), (90, .5)):
            low = [(t0 + dt * (2 * j + late - .30) - (0 if j else .006), dt * .34, where(1.6 + (top - 1.6) * 2 * j / n, turn)) for j in range(1, n // 2)]
            if turn == 0:
                climb(w, pieces, [*low, (.520, .008, where(top))], .566)
                climb(w, pieces, [(.574, .008, where(top)), (.612, .010, where(top + .72)), (.652, .010, where(top + 1.25))], .704)
            else:
                climb(w, pieces, low, .512, turn=90)
                climb(w, pieces, [(.600, .010, where(top + .40, 90)), (.640, .010, where(top + 1.10, 90))], .704, turn=90)
    # After stage 2: a deck higher up at the back, and scaffolds at both sides of the gate tower.
    closer = lambda c: (c - (0, 2, 0)) * (.93, .93, 1) + (0, 2, 1.95)  # noqa: E731
    sequence(w, two[4:8], .578, .584, .892, .900, closer)
    sequence(w, [*two[43:47], *two[8:19], *two[20:30], *two[31:42]], .586, .612, .880, .892, closer)
    for s, t in ((-1, .592), (1, .598)):
        sets = T.ring(MAIN, main_r, 5.75, [s * d for d in (20, 35, 50)], (3.1, 5.55))
        r.scaffold(w, sets, (t, t + .014, t + .034), (.898, .914))
        w.pic_now = r.SITE
        a = math.radians(s * 28)
        d = np.array((math.sin(a), -math.cos(a), 0))
        foot = np.array((*MAIN, 0))
        sequence(w, T.ladder(foot + d * 6.75, foot + d * 5.92 + (0, 0, 3.9), (d[1], -d[0], 0)), t + .024, t + .034, .904, .910)
        sequence(w, T.ladder(foot + d * 5.25 + (0, 0, 3.1), foot + d * 5.05 + (0, 0, 6.4), (d[1], -d[0], 0)), t + .058, t + .066, .890, .896)
    r.crane_pieces(w, one[95:220], .022, .776, PLATES - .008, PLATES + CYCLE - .012)
    stock(w, S)
    w.pic_now = r.NEW


def stock(w, S):
    w.pic_now = r.SITE
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: rise(p) * .97  # noqa: E731
    w.piece(one[0], .012, .800, flat(one[0]), dur=.05)
    for i, p in enumerate(one[1:7]):
        w.piece(p, .026 + .001 * i, .790 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    beams, boards = one[7:22], one[24:40]
    for rows, high, few, sleepers, short, t, gone in ((beams, 3, two[7:13], one[22:24], two[13:15], .018, .600), (boards, 4, two[15:23], one[40:42], two[23:25], .024, .592)):
        for p in sleepers:
            w.piece(p, t - .004, .470, (0, 0, .4), leaves=False)
        for p in short:
            w.piece(p, .470, gone + .040, (0, 0, 0), leaves=False)
        kept = len(few) // 2
        for n, p in enumerate(rows):
            j, k = divmod(n, high)
            stays = j < kept and k < 2
            w.piece(p, t + .0010 * j + .006 * k, .468 if stays else .350 + .012 * (high - 1 - k) + .007 * (4 - j), (0, 0, .4), leaves=not stays)
            if stays:
                q = few[j * 2 + k]
                w.piece(q, .468, gone + .012 * (1 - k) + .003 * (kept - 1 - j), p["co"] - q["co"], dur=.012, leaves=False)
    blocks = ((one[42:66], one[66:68], 12), (one[68:80], one[80:82], 12))
    for rows, cross, row in blocks:
        for n, p in enumerate(rows):
            k, i = divmod(n, row)
            w.piece(p, .026 + .0010 * i + .008 * k, .400 + .0024 * (row - 1 - i) + .028 * (1 - k), (0, 0, .4))
        for p in cross:
            w.piece(p, .022, .464, (0, 0, .4))
    rest = [p for p in two[25:] if p["mat"] == "post"]
    assert len(rest) == 30
    sequence(w, rest[:10], .438, .450, .764, .772, path=(0, 0, .4))
    for i in range(6):
        for p in rest[10 + 2 * i:12 + 2 * i]:
            w.piece(p, .490 + .004 * i, .764 - .006 * i, (0, 0, .3), dur=.008)
    for i, (t, e) in enumerate(((.430, .726), (.442, .736), (.466, .730), (.480, .838))):
        for p in rest[22 + 2 * i:24 + 2 * i]:
            w.piece(p, t, e, (0, 0, .3), dur=.008)


def crane():
    return r.Crane(FIRST, CYCLE, 5, (1.2, 3.07, 5.6, 9.52, 6.0), (2.6, 3.7, 6.3, 10.0, 6.8))


def everything(folder):
    data = pickle.load(open(Path(folder) / "places-1.pickle", "rb"))
    w = r.Works(crane())
    part = clay(w, data)
    parts(w, data["stages"], part)
    props(w, data["stages"])
    site(w, data)
    w.pic_now = r.NEW
    w.close()
    w.stages, w.loads = STAGES, (.44, .82)
    return w


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((tri[w.there(p)].sum(), round(p, 2)) for p in np.linspace(0, 1, 201)))
