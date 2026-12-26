"""In a window-less -game run of a match (T381): a mine beside the first start, in the game camera.
  LOOK_CHECK=check_mine.py LOOK_MAP="/Game/Warlords/Maps/L_Match?Computers=3?Hero=none?Fog=none" LOOK_PART=... scripts/capture_look.sh <out-dir> "" <frames>
  LOOK_PART=looks   nobody's, blue, red, the largest one of its kind on the map, and dry, from near and as a match is played
  LOOK_PART=stages  one picture for each number of BUILD_AT (progress), from the ruin on
  LOOK_PART=film    LOOK_FILM frames, 15 a second: held, razed, and its return FASTER times as fast
  LOOK_PART=walk    Dwarves are sent through it and must go round
Several parts in one run: LOOK_PART="walk looks stages". MINE_KIND is metal unless told: gold, crystal, stone. MINE_LEVEL is 1 unless told: 2 or 3."""
import json
import math
import os

import unreal

OUT, PART = os.environ["LOOK_OUT"], os.environ.get("LOOK_PART", "looks").split()
PART.sort(key=lambda part: part == "looks")  # last: it leaves the mine dry, and a dry one that is razed is gone for good
KIND = os.environ.get("MINE_KIND", "metal")
LEVEL = int(os.environ.get("MINE_LEVEL", "1"))
MODEL = dict(gold="GoldMine", metal="OreMine", crystal="CrystalMine", stone="Quarry")[KIND] + (str(LEVEL) if LEVEL > 1 else "")
with open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "..", "content", "mechanics", "building-scale.json")) as file:
    SCALE = next(p["default"] for p in json.load(file)["parameters"] if p["id"] == "cell-cm") / 200  # mines are smaller than their exports (T420); units are not
PLOT = (5 if LEVEL == 1 else 6) * SCALE  # m from the middle to the edge: "Cells across" in content/mechanics/mine.json
FILM = int(os.environ.get("LOOK_FILM", "0") or 0)
FASTER = 4
AT = [float(x) for x in os.environ.get("BUILD_AT", "0.3 0.45 0.56 0.68 0.8 1").split()]
RIGHT, UP = (float(x) for x in os.environ.get("MINE_AT", "-52 -30").split())
NEAR, FAR = 3300 if KIND == "crystal" else 2500 if LEVEL == 1 else 2900, 4600  # cm across the view
LIFT = 3.8 if KIND == "crystal" else 1  # m up the view: its stone is tall
if (KIND, LEVEL) == ("gold", 3):  # and its tower even more
    NEAR, FAR, LIFT = 3900, 5200, 5.5
elif (KIND, LEVEL) == ("gold", 2):
    NEAR, FAR, LIFT = 3500, 4900, 4
# What stands out of the round plot (cm of Unreal), and how near units may come to its middle (m): walked round too.
PROP = {("metal", 1): (-455, -209, 1), ("crystal", 1): (485, -20, 1), ("gold", 2): (-130, 340, 2.6), ("gold", 3): (-160, 380, 2.7)}.get((KIND, LEVEL))
NEAR, LIFT = NEAR * (.1 + SCALE), LIFT * SCALE
if PROP:
    PROP = PROP[0] * SCALE, PROP[1] * SCALE, PROP[2] * SCALE
s = {"n": 0}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def in_play(kind):
    return [c for c in unreal.ObjectIterator(kind) if c.get_world() and not c.get_name().startswith("Default__")]


def player():
    return next(p for p in in_play(unreal.PlayerController) if p.get_controlled_pawn())


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def here(text):
    at = spot(RIGHT, UP)
    command(f"warlords.MineSet {at.x:.0f} {at.y:.0f} {text}")


def look(right, up, width):
    command("War.Hud move 960 500")  # a pointer at the edge scrolls the view
    pawn = player().get_controlled_pawn()
    to = spot(right, up)
    to.z = pawn.get_actor_location().z
    pawn.set_actor_location(to, False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def picture(name, size="1920x1080"):
    command(f'HighResShot {size} filename="{OUT}/{name}.png"')


def bring(kind, right, up, side=1, goal=None):
    at = spot(RIGHT + right, UP + up)
    yaw = math.degrees(math.atan2(-at.y + spot(RIGHT, UP).y, -at.x + spot(RIGHT, UP).x)) + 150  # half turned away from the mine
    command(f"warlords.Guest {kind} {side} {at.x:.0f} {at.y:.0f} {yaw:.0f}" + (f" {goal.x:.0f} {goal.y:.0f}" if goal else ""))


def start():
    at = spot(RIGHT, UP)
    for one in in_play(unreal.WarBuilding):  # the towers of a start stand somewhere else in each match
        if flat(one.get_owner().get_actor_location(), at) < 13:
            one.get_owner().destroy_actor()
    like = lambda m: (m.get_editor_property("finished") or m).get_name() == f"SM_{MODEL}"
    of_kind = in_play(unreal.WarMineSite)
    big = max([m for m in of_kind if like(m)] or of_kind, key=lambda m: m.get_actor_scale3d().x).get_actor_location()
    a = math.radians(135)
    x, y = big.x / 100, big.y / 100
    s["largest"] = -x * math.sin(a) + y * math.cos(a) - RIGHT, x * math.cos(a) + y * math.sin(a) - UP
    command(f"warlords.Mine {KIND} {LEVEL} 0 {at.x:.0f} {at.y:.0f}")
    s["mine"] = min(in_play(unreal.WarMineSite), key=lambda m: flat(m.get_actor_location(), at))
    if flat(s["mine"].get_actor_location(), at) > 1 or s["mine"].get_actor_location().z > 300:
        raise RuntimeError(f"no mine on the ground there: {s['mine'].get_actor_location()}")
    command("r.ScreenPercentage 100")
    look(RIGHT, UP + LIFT, NEAR)
    s["first"] = 60 if PART[0] == "walk" else 220  # grass takes its time to grow


def company():
    old = set(in_play(unreal.Character))
    for kind, right, up in (("dwarf-infantry", -6.5, -4), ("dwarf-infantry", -5, -5.2), ("dwarf-crossbow", 5.5, -5), ("dwarven-smith", 7.2, -2.5),
                            ("runelord", 0, -8), ("dwarf-lord", -8, 0.5), ("dwarf-runner", 3, -7.6)):
        bring(kind, right * (.1 + SCALE), up * (.1 + SCALE))
    s["company"] = set(in_play(unreal.Character)) - old


def looks(n):
    steps = [("nobody", "0", 0, LIFT, NEAR), ("blue", "1", 0, LIFT, NEAR), ("match", "1", 6, 6, FAR), ("red", "2", 0, LIFT - 1, NEAR), ("largest", "0", *s["largest"], NEAR * 1.4), ("dry", "dry", 0, LIFT, NEAR)]
    i, k = divmod(n, 80)
    if i == len(steps):
        return True
    name, side, right, up, width = steps[i]
    if k == 0:
        if name == "red":  # the company is blue: it razes an enemy mine before the picture
            for unit in s.pop("company"):
                unit.destroy_actor()
        here(side)
        look(RIGHT + right, UP + up, width)
    elif k == 50:
        picture(name)
        if name == "match":
            command(f"War.Hud shot {OUT}/match-screen.png")
    return False


def back_at(p):
    ruin = s["mine"].get_editor_property("ruin")
    left = s["mine"].get_editor_property("build_seconds") * (1 - p)
    here(f"raze {max(left, .001):.3f}" if ruin < p + 1e-6 else "raze")


def stages(n):
    i, k = divmod(n, 60)
    if i == len(AT):
        return True
    if k in (0, 40):
        back_at(AT[i])
    if k == 41:
        picture(f"stage-{round(AT[i] * 100):03d}")
        got = s["mine"].get_editor_property("progress")
        print(f"LOOK {'ok  ' if abs(got - AT[i]) < .01 else 'FAIL'} progress {got:.3f}, asked for {AT[i]:.2f}")
    return False


def film(n):
    """30 steps a second; the return is shown faster, the rest as it is."""
    if n == 0:
        here("1")
        s["shot"], s["next"] = 0, 60  # the ring of the colour change is over
    if n == 60 + 45:
        here("raze 62")
    if n == s["next"]:
        picture(f"film_{s['shot']:04d}", "1280x720")
        s["shot"] += 1
        back = n > 60 + 45 + 60 and s["mine"].get_editor_property("progress") < 1
        s["next"] += 2 * FASTER if back else 2
        if s["shot"] == FILM:
            done = s["mine"].get_editor_property("progress")
            print(f"LOOK {'ok  ' if done >= 1 else 'FAIL'} it stands again: {done:.2f}")
            return True
    return False


def walk(n):
    at = s["mine"].get_actor_location()
    if n == 0:
        s["units"] = []
        for kind, a, b in (("dwarf-infantry", (-9, 0), (9, 0)), ("dwarf-runner", (0, -9), (0, 9)), ("dwarven-smith", (8, 5), (-8, -5))):
            old = set(in_play(unreal.Character))
            goal = spot(RIGHT + b[0], UP + b[1])
            bring(kind, *a, goal=goal)
            unit = next(iter(set(in_play(unreal.Character)) - old))
            s["units"].append([kind, unit, goal, 1e9, 1e9])
        return False
    prop = at + unreal.Vector(*(PROP or (0, 0))[:2], 0)
    for one in s["units"]:
        one[3] = min(one[3], flat(one[1].get_actor_location(), at))
        one[4] = min(one[4], flat(one[1].get_actor_location(), prop))
    if n < 900:
        return False
    for kind, unit, goal, near, near_prop in s["units"]:
        left = flat(unit.get_actor_location(), goal)
        print(f"LOOK {'ok  ' if left < 2 and near > PLOT - .2 and (not PROP or near_prop > PROP[2]) else 'FAIL'} {kind} ends {left:.1f} m from the goal; {near:.1f} m from the middle at the nearest, {near_prop:.1f} from what stands out")
    return True


def tick(_):
    s["n"] += 1
    try:
        if s["n"] == 200:
            start()
            s["since"] = s["n"] + s["first"]
            if PART[0] != "walk":
                company()
        if "since" not in s or s["n"] < s["since"] or not {"looks": looks, "stages": stages, "film": film, "walk": walk}[PART[0]](s["n"] - s["since"]):
            return
        if PART.pop(0) == "walk":
            for _, unit, _, _, _ in s["units"]:
                unit.destroy_actor()
            company()
        if PART:
            s["since"] = s["n"] + 90
            look(RIGHT, UP + LIFT, NEAR)
            return
        print("LOOK DONE")
    except Exception as err:
        print("LOOK FAILED", repr(err))
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
