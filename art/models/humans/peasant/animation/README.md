# Human Peasant, clips (T307)

Art step 8. The clips follow the WBC2 unit AHBX on the shared skeleton. The files
are in the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: peasant.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_Peasant_*.fbx [only=Walk,Run]
blender -b <out dir>/peasant-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

`only=` checks some clips, so that one Blender per clip can run at the same time
(all six in a few seconds; give each its own FBX).

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w`, captured | walk | Loop of 26 frames, 1.35 m: 124 cm/s, for when he is slowed. |
| Run | captured | run | Loop of 20 frames, 3.37 m: 404 cm/s; his balance speed is 400. |
| Idle | first frame | idle | The hammer hangs in the right hand; the breathing is ours. |
| Attack | `f` | attack | Ducks with the arm hidden behind the hip, long step with the right foot, the hammer comes from below to the chest of the enemy. 35 frames, `hit`: frame 16. |
| IdleWipe | `a` | idle-wipe | Wipes the sweat off his brow with the left hand; played now and then. |
| Death | `d` | death | Hand to the belly, bends back as the knees give way, falls on his face. Hold the last frame. |

- Run reuses the captured motion of the Dwarf Runner (same balance speed), Walk that
  of the Runner and the Infantry, scaled to his longer legs. The right arm follows the
  captured wrist but is solved again for the hammer; in Run the left one too.
- Play them at `speed / 1.24 m/s` and `speed / 4.04 m/s` or the feet slide. In `Mocap`,
  `reach` and `roll` were set so that the soles go as fast as the ground.
- WBC2 stabs with a knife; here the point of the hammer does it, with the same movement.
- In WBC2 one leg of the dead man lies bent to the side; ours are straight. The cloth
  under him sinks about 5 cm in the ground.
- No clip for building work and no GetUp, as for the Dwarven Smith: in WBC2 the unit
  disappears while it builds.
- The duration of a WBC2 frame was not found, so the timing is ours.
- Each clip is a table of key poses in `make_clips.py`; change it there, not in the blend.
