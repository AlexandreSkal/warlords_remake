# Catapult, clips (T508)

Art step 8, after the WBC2 unit ASCA, on the machine's own skeleton of `rig/body` (16 bones,
`../rig/machine.py`). The files are in the Hub under `animation/*`. All clips are in place, 24 fps.
Method and scripts from the Battering Ram (`../../asba/animation/`).

```
B="blender -b --factory-startup --python-exit-code 1 -P"      (in bash: zsh does not split $B)
$B make_clips.py -- <dir of rig/body: asca.blend> <out dir>
$B export.py     -- <out dir>
$B verify.py     -- <out dir> <out dir>/A_Catapult_*.fbx      (only=Attack,... : one process per clip, side by side)
blender -b <out dir>/asca-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Idle | stand | idle | Loop of 96 frames. WBC2 stands dead still; in ours the loaded sling sways 2 degrees, once in 2 s. |
| Walk | `w` | walk | One turn of the wheels in 36 frames, 147 cm/s: for when it is slowed. |
| Run | `w` | run | Two turns in 36 frames, 293 cm/s: its speed in the match (Speed 3, 286 cm/s). |
| Attack | `f` | attack | The arm dips, the counterweight falls and throws, the sling goes on to the front, all swings back and settles. 51 frames, `release`: frame 21. |
| Death | `d` | death | A front wheel breaks off, the counterweight tears off to the front, one tower falls, the other leans, the arm drops between them, the ball rolls out to the rear. 66 frames. Hold the last frame. |

- In WBC2 counterweight and sling sway once while it rolls, and the whole way back of the arm belongs to the shot;
  both are kept. Ours: the rattle, the recoil of 5 cm, the winch turning while the arm comes down and the levers.
- The shot lasts 2.08 s, the game's 2.1 s for Speed 3; the game waits its extra 1.5 s in Idle before the next one.
  In Unreal (T511): frame 21 of 51 is in the `contact` table of `content/mechanics/attack-rate.json`, the place of the ball
  on that frame in the table `leaves` of `content/mechanics/missile-flight.json`.
- The ball has size 0 from `release` until frame 46: the game flies its own. It leaves from 5.3 m up, 0.5 m in front
  of the middle of the machine, about 20 degrees upwards.
- WBC2 lets the empty sling fold over the tip of the arm on the way back; ours goes on in line with the arm, or the
  cord would cut its iron shoe.
- WBC2 has no wreck, only dust and splinters: that cloud belongs to the effects in Unreal.
- In the wreck the arm lies partly inside beams and tower planks; it hardly shows from the game camera. In the other
  clips nothing cuts anything (`verify.py`).
- No clip of another unit fits: Ballista and Battering Ram have other bones, the rest are humanoid.
