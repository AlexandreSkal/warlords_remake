"""The chain of the flail: links and ball hang from the grip and swing as it moves (T312).

A chain of six rods (five links, then the ball) from the end of the grip, with gravity, a heavy
ball, a little drag, the ground and round bodies for legs and trunk. Blender metres.
"""
import math
from mathutils import Matrix, Vector

NAMES = [f'chain_{i:02d}' for i in range(1, 7)]
STEPS, ITERATIONS, G = 12, 30, 9.81
BALL, LINK = .205, .045                                                          # radius against ground and body
LIGHT, HEAVY = 1, .04                                                            # 1 / mass
BODY = (('thigh_l', 'calf_l', .15), ('thigh_r', 'calf_r', .15), ('calf_l', 'foot_l', .12), ('calf_r', 'foot_r', .12), ('pelvis', 'spine_03', .31), ('spine_03', 'head', .24))


def swing(poses, last, loop, joints, H, start, guide, back=True, calm=1.2, fps=24, still=20):
    """World turns of the six bones for each frame, and where the ball is.
    poses[f] = (turns, heads) of the body with weapon_r; joints: at rest, the last one is the ball;
    start: turns at frame 1 (and at the last one if back); calm: drag of a loop; guide: where the ball is pulled to at some frames;
    still: without back, the frame from which all comes to rest, over six frames."""
    size = [(b - a).length for a, b in zip(joints, joints[1:])]; rest = [(b - a).normalized() for a, b in zip(joints, joints[1:])]; free = [0] + [LIGHT] * 5 + [HEAVY]; dt = 1 / fps / STEPS

    def at(x):
        """Grip and body between two frames."""
        i = min(int(x), last - 1) if last > 1 else 1; w = x - i; (R, P), (S, Q) = poses[i], poses[i + 1]
        r = R['weapon_r'].to_quaternion().slerp(S['weapon_r'].to_quaternion(), w).to_matrix(); p = P['weapon_r'].lerp(Q['weapon_r'], w)
        return r, p + r @ (joints[0] - H['weapon_r']), [(P[a].lerp(Q[a], w), P[b].lerp(Q[b], w), k) for a, b, k in BODY]

    def out(p, r, bodies):
        for a, b, k in bodies:
            d = b - a; q = a + d * min(max((p - a).dot(d) / d.length_squared, 0), 1); v = p - q
            if v.length < r + k: p = q + v.normalized() * (r + k)
        if p.z < r: p = Vector((p.x, p.y, r))
        return p

    r, a, bodies = at(1); p = [a]
    for i in range(6): p.append(p[-1] + ((start[i] @ rest[i]) if start else Vector((0, 0, -1))) * size[i])
    old, turns, result, balls = [v.copy() for v in p], [m.copy() for m in start] if start else None, {}, {}

    def orient(r):
        """Each bone turns with its link, and slowly untwists towards the one it hangs from."""
        nonlocal turns
        new, up = [], r
        for i in range(6):
            to = (p[i + 1] - p[i]).normalized(); was = up @ rest[i]; aim = was.rotation_difference(to).to_matrix() @ up
            if turns: q = turns[i]; q = (q @ rest[i]).rotation_difference(to).to_matrix() @ q; aim = q.to_quaternion().slerp(aim.to_quaternion(), .12).to_matrix(); aim = (aim @ rest[i]).rotation_difference(to).to_matrix() @ aim
            new.append(aim); up = aim
        turns = new

    if not start or loop: orient(r)
    for lap in range(8 if loop else 1):
        for f in range(1, last + 1):
            if not (f == 1 and start and not loop and lap == 0) and not (f == 1 and lap == 0): orient(at(f)[0])
            result[f], balls[f] = [m.copy() for m in turns], p[6].copy()
            if f == last: break
            for s in range(1, STEPS + 1):
                x = f + s / STEPS; r, a, bodies = at(x); drag = calm if loop else .6 + (5 if back and x > last - 20 else 0) + (5 if not back and x > still - 4 else 0)
                keep = math.exp(-drag * dt); go = [(v - o) * keep for v, o in zip(p, old)]; old = [v.copy() for v in p]; p = [v + g + Vector((0, 0, -G * dt * dt)) for v, g in zip(p, go)]
                if guide:
                    i = int(x); w = x - i
                    if i in guide and i + 1 in guide: k = min((x - min(guide)) / 6, (max(guide) - x) / 5, 1); p[6] = p[6].lerp(guide[i].lerp(guide[i + 1], w), .10 * max(k, 0))
                p[0] = a
                for _ in range(ITERATIONS):
                    for i in range(6):
                        d = p[i + 1] - p[i]; n = d.length; c = d * ((n - size[i]) / n / (free[i] + free[i + 1])); p[i] = p[i] + c * free[i]; p[i + 1] = p[i + 1] - c * free[i + 1]
                    for i in range(5):                                           # two links never fold flat on each other
                        d = p[i + 2] - p[i]; n = d.length; least = .72 * (size[i] + size[i + 1])
                        if 1e-6 < n < least: c = d * ((n - least) / n / (free[i] + free[i + 2])); p[i] = p[i] + c * free[i]; p[i + 2] = p[i + 2] - c * free[i + 2]
                    p[0] = a
                    for i in range(1, 7): p[i].z = max(p[i].z, BALL if i == 6 else LINK)
                for i in range(1, 7):                                            # what touches stops going in, and rubs, most on the ground
                    q = out(p[i], BALL if i == 6 else LINK, bodies); ground = q.z <= (BALL if i == 6 else LINK) + 1e-4
                    if ground or (q - p[i]).length > 1e-6:
                        n = Vector((0, 0, 1)) if ground else (q - p[i]).normalized(); go = q - old[i]; go -= n * min(go.dot(n), 0); p[i] = q; old[i] = q - go * (.6 if ground else .85)
    if loop:                                                                     # what is left between the last lap and the next goes over the whole loop
        for i in range(6):
            miss = result[1][i].to_quaternion() @ result[last][i].to_quaternion().inverted()
            for f in range(1, last + 1): result[f][i] = miss.__class__().slerp(miss, (f - 1) / (last - 1)).to_matrix() @ result[f][i]
    elif back:
        for f in range(last - 9, last + 1):
            w = (f - last + 9) / 9; w = w * w * (3 - 2 * w); result[f] = [m.to_quaternion().slerp(s.to_quaternion(), w).to_matrix() for m, s in zip(result[f], start)]
    else:                                                                        # it has come to rest: nothing creeps on under it
        for f in range(still, last + 1):
            w = min((f - still) / 6, 1); result[f] = [m.to_quaternion().slerp(s.to_quaternion(), w).to_matrix() for m, s in zip(result[f], result[still + 6])] if f < still + 6 else result[still + 6]
    return result, balls
