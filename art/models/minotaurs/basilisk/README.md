# Basilisk: model, rig and clips (T670)

One stone lizard for the Basilisk of the Minotaurs and the Orcs. The mount of the Titan of the Orcs is the same animal: take this mesh, these bones and
these clips, and scale them ("Stone lizard" in `content/art/shared-parts.json`). Start each step with `agents/with-ram.py 1 --` (`2.2` for the high model).

| Step | Script | What it does |
|---|---|---|
| Mouth | `light/mouth.py` | from `model/body@v001` and `model/light@v001`: cuts between the lips, dark hollow, teeth behind the lips, slit pupils. The belly pays the triangles |
| Rig | `rig/rig.py`, `rig/lizard.py` | one mesh, one texture set (2048/1024/1024), 22 bones. `lizard.py` has the joints, weights and the words of a pose |
| Check | `rig/verify.py`, `rig/show.py` | limits, weights, stretch in the test poses; pictures |
| Clips | `animation/make_clips.py` | Idle, IdleLook, Walk, Run, Attack, Death; paws held by IK |
| Check | `animation/verify.py`, `animation/film.py` | paws follow the ground, loops, speed, stretch; film and sheet of a clip |

- The trunk is `root, pelvis, spine_01, spine_02, neck_01, head`, the tail `tail_01` to `tail_04`, and each leg three bones with the names of a humanoid
  arm or leg. There is no jaw: the Basilisk of WBC2 kills with its eyes, not its teeth.
- Walk 85 cm/s, Run 285 cm/s. Speed 4 is 333 cm/s, so the Run plays at 1.17. `clips.json` gives both to Unreal (`walk_speeds`).
- Attack, 46 frames: it braces (charge, 8), stares (hit, 23) and lets go (gazeEnd, 32). At the hit the eyes are 1.12 m in front and 0.52 m up.
- Death: it rears, falls on its left side at frame 24 and the tail comes down last. Not good yet: head and tail do not touch the ground (T670).
