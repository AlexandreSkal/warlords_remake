"""In a window-less -game run: drive the screen of the match with real clicks
and keys through the console command War.Hud, and take pictures of it (T256).
Started by check_hud.sh. Each step is a word of War.Hud; a number waits frames."""
import math
import os
import time

import unreal

OUT = os.environ["HUD_OUT"]
# The pointer goes to the middle first: at an edge it scrolls the view.
STEPS = f"""
move 960 500
scene 990 -7210
150
shot {OUT}/01-start.png
10
press 500 250
move 1000 500
move 1700 740
3
shot {OUT}/02-box.png
5
release 1700 740
15
key LeftControl+One
shot {OUT}/03-group.png
10
tap tile-5-1
10
expect selected 3
tap group-1
10
expect 6 units
expect ^C
on dwarven-smith
10
expect selected 1 'Dwarven Smith'
key B
15
expect dialog 1
shot {OUT}/04-build.png
5
tap citadel
10
expect placing citadel
click 1400 700 right
5
expect placing None
key B
5
key C
5
move 1250 420
10
shot {OUT}/05-ghost.png
10
key R
move 860 220
10
shot {OUT}/06-ghost-bad.png
10
click 1250 420 right
key W
5
key T
5
spot
10
shot {OUT}/06b-tower.png
10
expect Tower: click
click here
10
expect Building
250
shot {OUT}/06c-site.png
10
key Tab
key Tab
20
expect selected 1 'Armory'
tap produce
15
expect dialog 3
hover dwarf-infantry
5
shot {OUT}/07-produce.png
10
tap dwarf-infantry
15
key LeftControl+I
10
shot {OUT}/07b-repeat.png
10
key Escape
5
click 1250 420 right
5
expect status ''
look runelord
40
on runelord
10
key S
10
expect dialog 4
shot {OUT}/07c-spells.png
10
key Escape
key J
10
expect dialog 5
shot {OUT}/07d-attitudes.png
10
key Escape
key V
10
look mine
40
on mine
15
expect Gold Mine
shot {OUT}/08-mine.png
10
key Escape
15
expect menu 1
shot {OUT}/09-menu.png
10
click 1157 445
click 960 363
10
expect menu 0
tap sheet
10
expect sheet 1
shot {OUT}/09b-sheet.png
10
tap close-sheet
5
expect sheet 0
key One
5
click 1700 900
30
shot {OUT}/10-map-click.png
10
click 1760 940 right
15
key H
expect Moving
key A
10
expect Attack:
shot {OUT}/11-aim.png
5
click 960 300
5
expect status ''
look runelord
40
build trading-post 960 330
20
on trading-post
10
expect selected 1 'Trading Post'
shot {OUT}/11b-post.png
10
stock 500 400 800 300
tap trade
10
expect dialog 6
tap from-crystal
tap for-metal
tap amount-200
5
shot {OUT}/11c-trade.png
5
tap do-trade
10
expect metal 500 crystal 600 stone 300
key E
key S
key X
key T
10
expect metal 550 crystal 600 stone 200
stock 500 990 800 300
15
shot {OUT}/11d-trade-near-limit.png
5
key T
10
expect metal 1000 crystal 800 stone 280
key T
10
expect metal 1000 crystal 800 stone 280
shot {OUT}/11e-trade-full.png
10
key Escape
5
expect dialog 0
lose 2
30
shot {OUT}/12-victory.png
10
key Enter
300
expect selected 0
key H
10
shot {OUT}/13-again.png
10
"""
if os.environ.get("HUD_MATCH"):  # on L_Match, by play_match.sh --hands: a building near each start, then play again
    STEPS = f"""
move 960 500
60
shot {OUT}/1-start.png
10
key Period
10
expect selected 1 'Dwarven Smith'
key B
15
tap citadel
10
expect placing citadel
spot
10
shot {OUT}/2-ghost.png
10
click here
1200
key Tab
10
expect selected 1 'Citadel'
shot {OUT}/3-citadel.png
10
key Period
10
expect selected 1 'Dwarven Smith'
click 1828 880
20
shot {OUT}/4-other-start.png
10
key B
15
key A
10
expect placing armory
spot
10
shot {OUT}/5-ghost.png
10
click here
10
expect Building
600
shot {OUT}/6-other-start.png
10
teach 300
lose 2
30
shot {OUT}/7-victory.png
10
key One
10
key One
10
shot {OUT}/7-hero.png
10
key One
10
key Enter
200
shot {OUT}/8-again.png
10
expect selected 0
key Period
10
expect selected 1 'Dwarven Smith'
key Tab
10
expect selected 1 'Dwarven Smith'
key H
10
expect Hero
shot {OUT}/9-hero-again.png
10
"""
elif os.environ.get("HUD_MENU"):  # by play_match.sh --menu: the start menu, a test in which all comes at one click, and back
    STEPS = f"""
move 960 100
60
shot {OUT}/1-menu.png
10
key Two
10
shot {OUT}/2-build-freely.png
10
key Enter
240
on dwarven-smith
10
expect 'Dwarven Smith'
key B
10
key C
5
spot
click here
10
expect placing None
shot {OUT}/3-citadel.png
10
key B
10
shot {OUT}/4-cards.png
10
key A
5
spot
click here
10
key Tab
10
expect 'Citadel'
key Tab
10
expect 'Armory'
shot {OUT}/5-base.png
10
key Escape
10
shot {OUT}/6-pause.png
10
expect menu 1
key F
5
key Escape
10
key Escape
5
click 952 864
240
expect layout 'Match' map 'Green Valley'
tap start-name
5
key M
type My base
5
expect map 'Green Valley'
shot {OUT}/7-name.png
10
tap start-save
10
expect layout 'My base'
shot {OUT}/8-saved.png
10
tap start-forget
10
expect layouts 5
key Three
10
key Enter
240
shot {OUT}/9-units.png
10
key Escape
10
click 952 864
240
key Two
5
key M
5
expect map 'Westeros'
key Enter
400
shot {OUT}/10-westeros.png
10
key Escape
10
click 952 864
240
key Four
10
expect layout 'Army against army'
shot {OUT}/11-bench-menu.png
10
key Enter
300
tap bench-name-1
5
type Fifty B
5
shot {OUT}/12-bench-name.png
10
tap bench-save-1
10
tap bench-save-2
10
shot {OUT}/13-bench-saved.png
10
tap bench-clear
30
shot {OUT}/14-bench-clear.png
10
key F6
30
shot {OUT}/15-bench-taken.png
10
tap bench-saved-2
20
shot {OUT}/16-bench-list.png
10
key Escape
10
"""
elif os.environ.get("HUD_CAMPAIGN"):  # by play_match.sh --campaign: the map of Etheria, a battle that is won and one that is lost (T659)
    STEPS = f"""
move 960 1000
60
shot {OUT}/1-menu.png
10
tap campaign
30
expect Dwarves hold 1, chosen none
shot {OUT}/2-map.png
10
tap province-broken-columns
10
expect chosen broken-columns
move 300 1000
10
shot {OUT}/3-chosen.png
10
tap campaign-nearer
tap campaign-nearer
tap campaign-view
10
expect near 2.2
tap view-1
tap view-5
20
shot {OUT}/4-near.png
10
tap view-1
tap view-5
key V
key Zero
tap realm-1
20
shot {OUT}/5-realm.png
10
tap realm-1
tap campaign-attack
240
expect layouts 0
key Six
60
key H
10
expect Hero
expect campaign 'The battle for
key Escape
10
shot {OUT}/6-pause.png
10
key Escape
10
lose 2
30
expect is yours
shot {OUT}/7-victory.png
10
key Enter
200
expect Dwarves hold 2
shot {OUT}/8-planting.png
60
shot {OUT}/9-after.png
10
tap province-colis-tarn
10
expect chosen colis-tarn
key Enter
240
key Six
60
expect campaign 'The battle for
lose 1
30
expect was not taken
shot {OUT}/10-defeat.png
10
tap end-go
260
expect Dwarves hold 2
shot {OUT}/11-after-defeat.png
10
key N
key N
10
expect Dwarves hold 1
key Escape
10
expect campaign '' status
expect layout 'Match'
"""
elif os.environ.get("HUD_LEVEL"):  # on L_Match, by play_match.sh --level: a click chooses the level of the computer
    STEPS = f"""
move 960 200
60
shot {OUT}/1-question.png
10
click 960 604
30
shot {OUT}/2-chosen.png
10
key H
10
expect Hero
lose 2
30
shot {OUT}/3-victory.png
10
key Enter
200
shot {OUT}/4-again.png
10
key Escape
10
shot {OUT}/5-menu.png
10
key Escape
10
key Six
10
key H
10
expect Hero
"""
elif os.environ.get("HUD_FOG"):  # on a match map, by play_match.sh --fog: what the player sees, and where his clicks go (T327)
    X, Y = map(float, os.environ["HUD_FOG"].split())  # metres from the first builder, over the open ground of the base
    STEPS = f"""
move 960 500
60
shot {OUT}/1-start.png
10
bring armory 2 {X} {Y}
bring dwarf-crossbow 2 {X * 0.9 + Y * 0.2} {Y * 0.9 - X * 0.2}
look dwarf-crossbow
40
on dwarf-crossbow
10
expect selected 0
on armory
10
expect selected 0
shot {OUT}/2-unseen.png
10
bring dwarf-runner 1 {X * 0.75} {Y * 0.75}
40
on dwarf-crossbow
10
expect selected 1 'Dwarf Crossbow'
shot {OUT}/3-seen.png
10
bring dwarf-runner 1 3 0
40
expect selected 0
on dwarf-crossbow
10
expect selected 0
on armory
10
expect selected 1 'Armory' doing 'As it was last seen'
shot {OUT}/4-remembered.png
10
wide 230
look dwarven-smith
40
shot {OUT}/5-whole.png
10
lose 2
60
shot {OUT}/6-over.png
10
"""
elif os.environ.get("HUD_ARMY"):  # what the screen costs with a large army, instead
    STEPS = f"""
move 960 500
scene 990 -7210
5
army {os.environ["HUD_ARMY"]}
150
look dwarf-hero
60
press 200 60
move 1900 760
release 1900 760
30
shot {OUT}/army.png
30
measure with the screen
measure with the screen again
hide
30
measure without it
measure without it again
"""
if os.environ.get("HUD_BUILD"):  # on L_Match, by play_match.sh --build: a building in the hands of a player, from the key to the finished house (T380)
    TYPE, *KEYS = os.environ["HUD_BUILD"].split()  # "tower W T": its id and the keys that take it in hand
    WIDE = os.environ.get("BUILD_WIDE", "38")  # metres across the view
    SPOT = os.environ.get("BUILD_SPOT", "1160 600")  # where on the screen: open ground of the first base
    NEEDS, _, AT_LEVEL = os.environ.get("BUILD_NEEDS", "").partition(" ")  # what must stand first, as "citadel" or, of a higher level, "citadel 2": below the view, where it is in nobody's way
    RUNNER = os.environ.get("BUILD_RUNNER", "4 0")  # where the runner comes who tells the origin of "bring"
    FIRST = f"bring {NEEDS} 1 21 -21" + "\n10\nwork 1 1 upgrade\n20" * (int(AT_LEVEL or 1) - 1) + "\nstock 1000 1000 1000 1000" if NEEDS else "1"
    HERO = os.environ.get("BUILD_HERO")  # where on the screen the hero goes first, so that he does not stand in the work
    AWAY = f"key H\n5\nclick {HERO} right\n120" if HERO else "1"
    NEAR = "\n".join(f"beside {kind} 1 {right} {up}" for kind, right, up in (
        ("dwarf-infantry", -9, -4), ("dwarf-crossbow", -10.5, -5.5), ("dwarf-lord", 3.5, -5.5), ("runelord", 5.5, -7.5), ("dwarf-runner", 1.8, -8.5)))
    STEPS = f"""
move 960 500
60
stock 1000 1000 1000 1000
bring dwarf-runner 1 {RUNNER}
{FIRST}
5
anchor
{AWAY}
key Period
10
expect selected 1 'Dwarven Smith'
key {KEYS[0]}
15
key {KEYS[1]}
10
expect placing {TYPE}
move {SPOT}
10
shot {OUT}/1-ghost.png
10
click {SPOT}
10
expect placing None
until 0.004
look house
wide {WIDE}
{NEAR}
10
move 960 500
reel 5
until 0.15
photo {OUT}/stage-015.png
until 0.30
photo {OUT}/stage-030.png
until 0.56
photo {OUT}/stage-056.png
until 0.80
photo {OUT}/stage-080.png
until 1
50
reel 0
on house
15
expect selected 1 '{os.environ.get('BUILD_NAME', 'Dwarven Tower')}'
shot {OUT}/in-match.png
10
photo {OUT}/stage-100.png
10
wide {float(WIDE) * 2.4}
20
photo {OUT}/far.png
10
wide {WIDE}
look house
beside {TYPE} 2 {os.environ.get('BUILD_OTHER', '9 3')}
wide {os.environ.get('BUILD_WIDE_BOTH', WIDE)}
4
photo {OUT}/sides.png
10
"""
if os.environ.get("HUD_RAISE"):  # by play_match.sh --raise: the Citadel of a player from level to level, by its key and by its button, one of them cancelled each time (T436); RAISE_TYPE=eyrie RAISE_NAME=Eyrie for another building (T467)
    WIDE = os.environ.get("BUILD_WIDE", "46")
    QUICK = os.environ.get("RAISE_QUICK")  # only the pictures: the work is moved on in the match
    TYPE, NAME = os.environ.get("RAISE_TYPE", "citadel"), os.environ.get("RAISE_NAME", "Citadel")
    OTHER = TYPE != "citadel"
    MESH = lambda n: f"SM_{NAME}{n if n > 1 else ''}{'' if OTHER else 'Wbc2'}"  # noqa: E731
    BASE = "bring citadel 1 21 -21\n10\n" + "work 1 1 upgrade\n20\n" * 4 if OTHER else ""  # what its levels need, below the view
    NEAR = [("dwarf-infantry", -10, -7), ("dwarf-crossbow", -12, -5.5), ("dwarf-lord", 4.5, -9.5), ("runelord", 7, -10.5), ("dwarf-runner", 1.8, -11.5)]
    if OTHER:  # it is smaller, so they stand closer
        NEAR = [("dwarf-infantry", -8.5, -3.5), ("dwarf-crossbow", -9.5, -1), ("dwarf-lord", 7.5, -4.5), ("runelord", 9, -2.5), ("eagle", 7, 4)]
    TOP = int(os.environ.get("RAISE_TO", 3 if OTHER else 5))
    STEPS = f"""
move 960 500
60
stock 9000 9000 9000 9000
bring dwarf-runner 1 {os.environ.get("BUILD_RUNNER", "4 0")}
5
anchor
key H
5
click {os.environ.get("BUILD_HERO", "560 620")} right
60
{BASE}bring {TYPE} 1 {os.environ.get("RAISE_AT", "-7 2")}
5
house {NAME}
look house
wide {WIDE}
""" + "\n".join(f"beside {k} 1 {x} {y}" for k, x, y in NEAR)
    FROM = int(os.environ.get("RAISE_FROM", 2))  # the levels below it are there at once
    STEPS += "\n" + "work 1 1 upgrade\n20\n" * (FROM - 2)
    for n in range(FROM, TOP + 1):
        ask, off = ("key K\n5\nkey U", "key Delete") if n % 2 == 0 else ("tap produce\n5\ntap upgrade", "tap queue-1")
        on = lambda p: f"work 1 {p}\n" if QUICK else ""  # noqa: E731
        STEPS += f"""
stock 9000 9000 9000 9000
wide {WIDE}
on house
15
expect {NAME}
{ask}
5
expect queue 1
work 1 .28
raised .30
look house
stands {MESH(n)}Raise
{'shot ' + OUT + f'/level-{n}-work.png'}
10
{off}
5
expect queue 0
{'reel 4' if not QUICK else '1'}
lowered .15
photo {OUT}/level-{n}-back.png
lowered 0
10
reel 0
stands {MESH(n - 1)}
name level-{n}
on house
15
{ask}
5
expect queue 1
{'reel 5' if not QUICK else '1'}
""" + "".join(f"{on(p - .01)}raised {p}\nphoto {OUT}/level-{n}-stage-{round(p * 100):03d}.png\n" for p in (.12, .30, .50, .72, .90)) + f"""{on(.995)}finished
stands {MESH(n)}
30
reel 0
10
name back-{n + 1}
on house
15
expect {NAME}
shot {OUT}/level-{n}-in-match.png
10
photo {OUT}/level-{n}-in-game.png
10
"""
    STEPS += f"bring {TYPE} 2 {os.environ.get('RAISE_OTHER', '-6 -14')}\n10\n" + ("bring citadel 2 40 -40\n10\n" if OTHER else "") + "work 2 1 upgrade\n20\n" * (TOP - 1 + 4 * OTHER) + f"wide {float(WIDE) * 1.5}\n20\nphoto {OUT}/sides.png\n10\n"  # both sides at that level
if os.environ.get("HUD_TRAIL"):  # the mark of an order and the way of a chain of them, instead (T265)
    STEPS = f"""
move 960 500
scene 990 -7210
150
key H
10
click 1300 420 right
4
shot {OUT}/trail-1-mark.png
20
keydown LeftShift
2
click 760 160 right
5
click 420 330 right
5
click 560 700 right
5
key A
5
click 1200 640
5
move 960 60
12
shot {OUT}/trail-2-hero.png
10
keyup LeftShift
click 960 60 right
5
expect Moving
press 700 300
move 1000 420
move 1700 740
3
release 1700 740
10
click 500 600 right
5
keydown LeftShift
2
click 760 250 right
5
click 1300 250 right
12
shot {OUT}/trail-3-group.png
10
keyup LeftShift
10
shot {OUT}/trail-4-released.png
10
"""
if os.environ.get("HUD_VOICE"):  # what the units say, by check_voices.sh: a selection, an order that cuts, the hero, a new unit (T282)
    STEPS = """
move 640 360
scene 990 -7210
200
on dwarven-smith
100
click 700 300 right
100
on dwarven-smith
12
click 760 330 right
120
key H
100
click 640 420 right
200
"""
if os.environ.get("HUD_STEPS"):  # a file of steps of one's own, by play_match.sh --steps (T377)
    STEPS = open(os.environ["HUD_STEPS"]).read().replace("{OUT}", OUT)
s = {"n": 0, "next": 60, "film": None, "reel": 0, "frame": 0, "name": "back-" + os.environ.get("RAISE_FROM", "2") if os.environ.get("HUD_RAISE") else "film", "steps": [x.strip() for x in STEPS.split("\n") if x.strip()]}


def player():
    return next((p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn()), None)


def world():
    return player().get_world() if player() else None


def going_up():
    """The building of this check: a match begins with finished ones."""
    return next((b for b in unreal.ObjectIterator(unreal.RTSBuilding) if b.get_world() and not b.get_name().startswith("Default__") and b.get_editor_property("progress") < 1), None)


def photo(path, size="1920x1080"):
    """Without the screen of the match."""
    unreal.SystemLibrary.execute_console_command(world(), f'HighResShot {size} filename="{path}"')


class Spot:
    """A place that stands for a building in the steps that count from one."""
    def __init__(self, at):
        self.at = at

    def get_actor_location(self):
        return self.at


def land(used, low, high):
    """The nearest place 20 to 80 m from the last of used, and 20 from the others, whose ground is that steep over 5 m, with nothing on it."""
    near = used[-1]

    def height(x, y):
        hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, near.z + 5000), unreal.Vector(x, y, near.z - 5000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if hit is None:
            return None
        got = hit.to_tuple()
        actor = next((g for g in got if isinstance(g, unreal.Actor)), None)
        return got[4].z if isinstance(actor, unreal.LandscapeProxy) else None

    for far in range(2000, 8001, 300):
        for turn in range(0, 360, 12):
            x, y = near.x + far * math.cos(math.radians(turn)), near.y + far * math.sin(math.radians(turn))
            if any(math.hypot(x - u.x, y - u.y) < 2000 for u in used[:-1]):
                continue
            z = [height(x + 250 * i, y + 250 * j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            if None in z:
                continue
            rise = math.hypot(z[7] - z[1], z[5] - z[3]) / 500
            bent = max(abs(z[1] + z[7] - 2 * z[4]), abs(z[3] + z[5] - 2 * z[4]))
            if low <= math.degrees(math.atan(rise)) <= high and bent < 25:
                print(f"HUD ground {math.degrees(math.atan(rise)):.1f} degrees at {x:.0f} {y:.0f}")
                return unreal.Vector(x, y, z[4])
    raise RuntimeError(f"no ground between {low} and {high} degrees")


def smith():
    """Where War.Hud bring counts from: the first builder of the player, where he stood at the first call."""
    if "smith" not in s:
        s["smith"] = next((c.get_actor_location() for c in unreal.ObjectIterator(unreal.Character) if c.get_world() and any(n in c.get_class().get_name() for n in ("DwarvenSmith", "Peasant", "Kobold", "StandInUnit")) and not c.get_name().startswith("Default__")), None)
    return s["smith"]


def tick(_):
    s["n"] += 1
    if s["reel"] and s["n"] % s["reel"] == 0:
        photo(f"{OUT}/{s['name']}_{s['frame']:04d}.png", "1280x720")
        s["frame"] += 1
    if s["film"] and world():
        s["film"][1] += 1
        unreal.SystemLibrary.execute_console_command(world(), f"War.Hud shot {OUT}/{s['film'][0]}-{s['film'][1]:04d}.png")
    if s["n"] < s["next"]:
        return
    if not s["steps"]:
        print("HUD DONE")
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(world(), "quit")
        return
    if world() is None:
        s["next"] = s["n"] + 30
        return
    step = s["steps"].pop(0)
    if step.isdigit():
        s["next"] = s["n"] + int(step)
        return
    if step.startswith("measure "):
        s["clock"], s["what"], s["next"] = time.perf_counter(), step[8:], s["n"] + 150
        s["steps"].insert(0, "measured")
        return
    if step == "measured":
        print(f"HUD {(time.perf_counter() - s['clock']) / 150 * 1000:.2f} ms a frame {s['what']}")
        return
    if step.startswith("key "):  # a key, or one that is held for another
        keys = step[4:].split("+")
        s["steps"][:0] = [f"keydown {k}" for k in keys] + ["2"] + [f"keyup {k}" for k in reversed(keys)] + ["3"]
        return
    if step.startswith("look house "):  # "look house Right Up": the view goes so many metres from it, as seen on the screen (T675)
        a, (right, up), at, pawn = math.radians(135), map(float, step[11:].split()), s["house"].get_actor_location(), player().get_controlled_pawn()
        pawn.set_actor_location(unreal.Vector(at.x + 100 * (up * math.cos(a) - right * math.sin(a)), at.y + 100 * (up * math.sin(a) + right * math.cos(a)), pawn.get_actor_location().z), False, False)
        return
    if step in ("look house", "on house"):  # the building of this check, not the first of its type
        at = s["house"].get_actor_location()
        if step == "look house":  # a little up, so that a high one is in the middle
            player().get_controlled_pawn().set_actor_location(at + unreal.Vector(-350, 350, 0), False, False)
        else:
            pixel = player().project_world_location_to_screen(at + unreal.Vector(0, 0, 200))
            unreal.SystemLibrary.execute_console_command(world(), f"War.Hud click {pixel.x:.0f} {pixel.y:.0f}")
        return
    if step.startswith("until "):  # the building stands as far as this
        if "house" not in s:
            found = going_up()
            if not found:  # the builder is still on his way
                s["wait"] = s.get("wait", 0) + 1
                if s["wait"] > 1200:  # a minute of play
                    print("HUD FAIL nothing is being built")
                    s["steps"] = []
                    return
                s["steps"].insert(0, step)
                return
            s["house"] = found
        if s["house"].get_editor_property("progress") < float(step[6:]):
            s["steps"].insert(0, step)
        return
    if step.startswith("house "):  # a finished building of the player, told by the name of its class; the one closest to the last "at"
        some = [b for b in unreal.ObjectIterator(unreal.RTSBuilding) if b.get_world() and not b.get_name().startswith("Default__") and step[6:] in b.get_class().get_name()]
        s["house"] = min(some, key=lambda b: math.dist(s.get("spot", (0, 0)), (b.get_actor_location().x, b.get_actor_location().y))) if "spot" in s else some[0]
        return
    if step.startswith(("raised ", "lowered ")) or step == "finished":  # as far as the work for the next level is seen
        far, want = s["house"].get_editor_property("raised"), float(step.split()[1]) if " " in step else 0
        if far <= want if step.startswith("raised") else far > want:
            s["wait"] = s.get("wait", 0) + 1
            if s["wait"] > 3600:
                raise RuntimeError(f"waited in vain for '{step}': {far}")
            s["steps"].insert(0, step)
        else:
            s["wait"] = 0
        return
    if step.startswith("stands "):  # the mesh that is shown
        got = s["house"].get_component_by_class(unreal.StaticMeshComponent).get_editor_property("static_mesh").get_name()
        print("HUD ok   stands" if got == step[7:] else "HUD FAIL stands", got, "" if got == step[7:] else f"and not {step[7:]}")
        return
    if step.startswith("console "):  # any other command of the game, as "console warlords.HeroExperience 200"
        unreal.SystemLibrary.execute_console_command(world(), step[8:])
        return
    if step.startswith("name "):  # of the pictures of the next film
        s["name"], s["frame"] = step[5:], 0
        return
    if step.startswith("reel "):  # a picture without the screen every so many frames; 0 ends it
        s["reel"] = int(step[5:])
        return
    if step.startswith("photo "):
        photo(step[6:])
        s["next"] = s["n"] + 6
        return
    if step == "anchor":  # where War.Hud bring counts from: the runner just stood there, 4 m along X of it or as BUILD_RUNNER tells
        runner = next(c for c in unreal.ObjectIterator(unreal.Character) if c.get_world() and "DwarfRunner" in c.get_class().get_name() and not c.get_name().startswith("Default__"))
        s["smith"] = runner.get_actor_location() - unreal.Vector(*(float(v) * 100 for v in os.environ.get("BUILD_RUNNER", "4 0").split()), 0)
        return
    if step.startswith("at "):  # "at Type Side X Y": one of a type at a place of the map, in metres (T452)
        kind, side, x, y = step[3:].split()
        s["spot"] = float(x) * 100, float(y) * 100
        first = smith()
        unreal.SystemLibrary.execute_console_command(world(), f"War.Hud bring {kind} {side} {float(x) - first.x / 100:.2f} {float(y) - first.y / 100:.2f}")
        return
    if step.startswith("there "):  # "there X Y Z [right]": a click on what is seen at that place of the map, in metres
        x, y, z, *button = step[6:].split()
        pixel = player().project_world_location_to_screen(unreal.Vector(float(x) * 100, float(y) * 100, float(z) * 100))
        unreal.SystemLibrary.execute_console_command(world(), f"War.Hud click {pixel.x:.0f} {pixel.y:.0f} {' '.join(button)}")
        return
    if step.startswith("over "):  # "over X Y": the view goes to that place of the map
        x, y = (float(v) * 100 for v in step[5:].split())
        pawn = player().get_controlled_pawn()
        pawn.set_actor_location(unreal.Vector(x, y, pawn.get_actor_location().z), False, False)
        return
    if step.startswith("around "):  # "around DwarfRunner": "beside" counts from the first of these units and not from a building (T388)
        s["house"] = next(c for c in unreal.ObjectIterator(unreal.Character) if c.get_world() and step[7:] in c.get_class().get_name() and not c.get_name().startswith("Default__"))
        return
    if step.startswith("beside "):  # "beside Type Side Right Up": one of a type, so many metres from the building as seen on the screen
        kind, side, right, up = step[7:].split()
        a, right, up = math.radians(135), float(right), float(up)
        at, first = s["house"].get_actor_location(), smith()
        x, y = (at.x - first.x) / 100 + up * math.cos(a) - right * math.sin(a), (at.y - first.y) / 100 + up * math.sin(a) + right * math.cos(a)
        unreal.SystemLibrary.execute_console_command(world(), f"War.Hud bring {kind} {side} {x:.2f} {y:.2f}")
        return
    if step.startswith("guests "):  # "guests Type Side Yaw Right Up [Right Up ...]": new units of a type, each so many metres from the building as seen on the screen (T607)
        kind, side, yaw, *places = step[7:].split()
        a, at = math.radians(135), s["house"].get_actor_location()
        for right, up in zip(map(float, places[::2]), map(float, places[1::2])):
            x, y = at.x + 100 * (up * math.cos(a) - right * math.sin(a)), at.y + 100 * (up * math.sin(a) + right * math.cos(a))
            unreal.SystemLibrary.execute_console_command(world(), f"warlords.Guest {kind} {side} {x:.0f} {y:.0f} {yaw}")
        return
    if step.startswith("ground "):  # "ground MIN MAX": the nearest free land so steep, in degrees, 20 to 80 m from the "house" and 20 from those before; "beside", "guests" and "look house" count from it then (T679)
        s.setdefault("used", []).append(s["house"].get_actor_location())
        s["house"] = Spot(land(s["used"], *map(float, step[7:].split())))
        return
    if step.startswith("runs "):  # "runs Type Side Right Up Right Up": a new unit goes from one place to the other, counted as in "guests" (T679)
        kind, side, *places = step[5:].split()
        a, at = math.radians(135), s["house"].get_actor_location()
        (x, y), (u, v) = ((at.x + 100 * (up * math.cos(a) - right * math.sin(a)), at.y + 100 * (up * math.sin(a) + right * math.cos(a))) for right, up in zip(map(float, places[::2]), map(float, places[1::2])))
        unreal.SystemLibrary.execute_console_command(world(), f"warlords.Guest {kind} {side} {x:.0f} {y:.0f} {math.degrees(math.atan2(v - y, u - x)):.0f} {u:.0f} {v:.0f}")
        return
    if step.startswith("fall "):  # "fall Type": all of that type die now (T679)
        unreal.SystemLibrary.execute_console_command(world(), "warlords.Fall " + step[5:])
        return
    if step.startswith("teach "):  # experience for the hero, so that the end has all to show
        unreal.SystemLibrary.execute_console_command(world(), "warlords.HeroExperience " + step[6:])
        return
    if step.startswith("film "):  # a picture of every frame from here, "film off" ends it
        s["film"] = None if step == "film off" else [step[5:], 0]
        return
    if step.startswith("slow "):  # "slow 0.0001": a fight nearly stands still, to compare pictures; the zoom stands too (T722)
        unreal.GameplayStatics.set_global_time_dilation(world(), float(step[5:]))
        return
    if step.startswith("wide "):  # metres across the view
        player().get_controlled_pawn().get_component_by_class(unreal.CameraComponent).set_ortho_width(float(step[5:]) * 100)
        return
    unreal.SystemLibrary.execute_console_command(world(), "War.Hud " + step)
    s["next"] = s["n"] + 1


def safe_tick(dt):
    try:
        tick(dt)
    except Exception as err:
        print("HUD FAIL", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(safe_tick)
