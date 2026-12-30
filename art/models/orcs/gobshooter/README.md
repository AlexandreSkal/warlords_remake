# Gobshooter (T675)

A machine written by script, no Tripo; the goblin on it is the one of `orcs/goblin`. Heavy files are in
`~/Projects/warlords-media/orcs/t675/` and in the art slots.

| Step | Script | Leaves |
|---|---|---|
| Measures and the machine | `art/concepts/orcs/gobshooter/machine_plan.py`, `build_machine.py` | the high detail solid, its renders are the views |
| Light model | `light/make_light.py`, `rig/goblin.py` (the goblin, seated) | `*-light.glb`, `goblin-seated.blend` |
| Join, bones, weights | `rig/join.py` (`rig/machine.py`: joints) | `gobshooter.blend`, `SK_Gobshooter.fbx` |
| Clips | `animation/make_clips.py`, then `export.py`, `film.py` | `gobshooter-clips.blend`, one FBX and GLB each |
| Checks | `rig/verify.py`, `animation/verify.py` | end with `RESULT passed` |
| The goblin that flies | `unreal/scripts/blender/make_goblin.py` | `content/effects/goblin.fbx`, `goblin-color.png` |

- `rig/state.py` puts the machine in a state (tip, winch, bow, seat, wheels, goblin); poses and clips are only such states.
- `rig/gob.py` holds the poses of the goblin; `wrist` says how far a hand is turned.
- `cord_l` and `cord_r` aim from the seat to the knob and grow with it, thicker and thinner too: the crowds of Unreal know one size of a bone, not three. So it is always round, and about 62 % as thick right after the shot, and in Death the torn halves hang down to the ground.
- His pelvis is called `goblin`: the game would take `pelvis` for the hips of the whole unit.
- Frame 22 of `Attack` is the first without him: `contact` in `content/mechanics/attack-rate.json` is (21 - 1) / (51 - 1), the last frame with him, and from 22 to 33 he waits 4 m down as a dot, or the game would show him shrinking between two frames; `leaves`
  in `missile-flight.json` is where he was one frame before. After a change of either, `verify.py` prints both.
