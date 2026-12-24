"""In a window-less -game run: two groups of 50 trade places, walking through
each other (T170). Started like capture_look.py, with
LOOK_CHECK=check_crowd.py. Says how many units stand inside another one, how
many arrive and how far their feet are from the ground; then one unit is sent
into the other group and must interact with whom it finds, and at last all are
sent to one point and must come to rest. LOOK_CVARS takes console commands, comma separated."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
SIDE, ROWS, GAP, APART = 10, 5, 1.6, 16  # units across, rows, metres
s = {"n": 0, "goals": [], "inside": [], "deep": [], "feet": [], "acted": set()}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]


def command(text):
    player = next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())
    unreal.SystemLibrary.execute_console_command(player, text)


def groups():
    old = units()
    kinds = [unreal.load_class(None, path) for path in (
        "/Game/Warlords/DwarfInfantry/BP_DwarfUnit.BP_DwarfUnit_C", "/Game/Warlords/Skeleton2/BP_SkeletonUnit.BP_SkeletonUnit_C")]
    for i in range(2 * SIDE * ROWS):
        group, i = divmod(i, SIDE * ROWS)
        right = (group * 2 - 1) * (APART / 2 + i // SIDE * GAP)
        unreal.RTSBenchmark.spawn_unit(old[0], kinds[group], spot(right, -3 + (i % SIDE - 4.5) * GAP, 130), 135)
    for u in old:
        u.destroy_actor()
    for c in unreal.ObjectIterator(unreal.Character):
        if c.get_world() and c.get_class() in kinds and not c.get_name().startswith("Default__") and not c.get_controller():
            c.spawn_default_controller()


def go():
    for u in units():
        p = u.get_actor_location()
        right = (p.y * math.cos(math.radians(135)) - p.x * math.sin(math.radians(135))) / 100
        by = spot(-math.copysign(APART + (ROWS - 1) * GAP, right), 0)
        goal = unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + by.x, p.y + by.y, p.z), None, None, unreal.Vector(300, 300, 1000))
        s["goals"].append((u, goal))
        u.get_controller().move_to_location(goal, 30)


def look():
    at = [(u.get_actor_location(), u.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_radius()) for u, _ in s["goals"]]
    into = [min(math.hypot(p.x - q.x, p.y - q.y) / (r + t) for j, (q, t) in enumerate(at) if j != i) for i, (p, r) in enumerate(at)]
    s["inside"].append(sum(x < 0.9 for x in into))
    s["deep"].append(sum(x < 0.5 for x in into))


def feet():
    """Height of each unit's feet over the terrain, in cm."""
    for u, _ in s["goals"]:
        at = u.get_actor_location()
        hits = unreal.SystemLibrary.line_trace_multi_for_objects(
            u, at + unreal.Vector(0, 0, 500), at - unreal.Vector(0, 0, 500), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1],
            False, [], unreal.DrawDebugTrace.NONE, True) or []
        ground = [h.to_tuple()[4].z for h in hits if isinstance(h.to_tuple()[9], unreal.LandscapeProxy)]
        if ground:
            half = u.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_half_height()
            s["feet"].append(at.z - half - ground[0])


def meet():
    a, b = s["goals"][0][0], s["goals"][30][0]
    a.call_method("Move Unit To", (b.get_actor_location(), True, [a]))


def acted():
    for u, _ in s["goals"]:
        if u.get_component_by_class(unreal.SkeletalMeshComponent).get_animation_mode() == unreal.AnimationMode.ANIMATION_SINGLE_NODE:
            s["acted"].add(u.get_name())


def done():
    feet = sorted(s["feet"])
    print(f"LOOK feet over the ground: {feet[0]:.1f} to {feet[-1]:.1f} cm, middle {feet[len(feet) // 2]:.1f} ({len(feet)} looks)")
    off = sorted(math.hypot(u.get_actor_location().x - g.x, u.get_actor_location().y - g.y) / 100 for u, g in s["goals"])
    moving = sum(u.get_velocity().length() > 30 for u, _ in s["goals"])
    print(f"LOOK inside another unit (of {len(off)}): mean {sum(s['inside']) / len(s['inside']):.1f}, most {max(s['inside'])}, at the end {s['inside'][-1]}; "
          f"more than half inside: mean {sum(s['deep']) / len(s['deep']):.1f}, most {max(s['deep'])}")
    print(f"LOOK {sum(x < 1.5 for x in off)} of {len(off)} within 1.5 m of their goal, farthest {off[-1]:.1f} m, {moving} still moving")


def gather():
    others = [u for u, _ in s["goals"]]
    for u in others:
        u.call_method("Move Unit To", (spot(0, -3, 20), False, others))


def rest(first):
    at = [u.get_actor_location() for u, _ in s["goals"]]
    if first:
        s["rest"] = at
        return
    look()
    drift = [math.hypot(p.x - q.x, p.y - q.y) for p, q in zip(at, s["rest"])]
    far = sorted(math.hypot(p.x - spot(0, -3).x, p.y - spot(0, -3).y) / 100 for p in at)
    print(f"LOOK {'ok  ' if max(drift) < 5 else 'FAIL'} gathered: moved at most {max(drift):.1f} cm in the last 2 s, "
          f"half within {far[len(far) // 2]:.1f} m, {s['inside'][-1]} inside another")


def settings():
    for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
        command(text)


START, END = 300, 1000  # 23 s of game time
plan = {150: groups, 200: settings, START: go, END: done, END + 5: meet,
        END + 300: lambda: print(f"LOOK {'ok  ' if len(s['acted']) == 2 else 'FAIL'} {len(s['acted'])} of 2 interact on arrival"),
        END + 310: gather, END + 850: lambda: rest(True), END + 910: lambda: rest(False),
        END + 911: lambda: command(f'HighResShot 1280x720 filename="{OUT}/gathered.png"')}
for i in (60, 100, 140, 200, 680):
    plan[START + i] = lambda i=i: command(f'HighResShot 1280x720 filename="{OUT}/crowd_{i:03d}.png"')


def tick(_):
    s["n"] += 1
    try:
        if START < s["n"] <= END and s["n"] % 5 == 0:
            look()
        if START < s["n"] < END and s["n"] % 20 == 0:
            feet()
        if s["n"] > END + 10:
            acted()
        if s["n"] in plan:
            plan[s["n"]]()
        elif s["n"] == max(plan) + 20:
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
