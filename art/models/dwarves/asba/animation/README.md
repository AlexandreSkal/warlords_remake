# Battering Ram, clips (T433)

Art step 8, after the WBC2 unit ASBA, on the machine's own skeleton of `rig/body` (18 bones,
`../rig/machine.py`). The files are in the Hub under `animation/*`. All clips are in place, 24 fps.
Method and scripts from the Ballista (`../../ballista/animation/`).

```
B="blender -b --factory-startup --python-exit-code 1 -P"      (in bash: zsh does not split $B)
$B make_clips.py -- <dir of rig/body: asba.blend> <out dir>
$B export.py     -- <out dir>
$B verify.py     -- <out dir> <out dir>/A_BatteringRam_*.fbx
blender -b <out dir>/asba-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

One render process per clip and view, side by side: about a minute for everything.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Idle | stand | idle | Loop of 72 frames. WBC2 stands dead still; in ours the log sways 1.6 degrees, twice a loop, the pace of a pendulum that long. |
| Walk | `w` | walk | One turn of the wheels in 36 frames, 142 cm/s: for when it is slowed. |
| Run | `w` | run | One turn in 18 frames, 285 cm/s: its speed in the match (Speed 3, 286 cm/s). The log hangs back, the frame rattles. |
| Attack | `f` | attack | Log 28 cm back, then 40 cm past its rest, fastest when it lands (5 m/s); rebounds and settles. 51 frames, `hit`: frame 30. |
| Death | `d` | death | A front wheel breaks off, then the others; the frames fold forward with the pole, the beast head falls off the log. 60 frames, still from about frame 50. Hold the last frame. |

- In WBC2 only the wheels move when it rolls and only the log when it strikes. Ours: the small rattle, the
  rebound, and the push of 6 cm that the blow gives the machine.
- The blow lasts 2.08 s, the game's 2.1 s for Speed 3. In Unreal (T444) frame 30 of 51 is in the `contact`
  table of `content/mechanics/attack-rate.json`. The head lands 40 cm in front of where it hangs.
- WBC2 has no wreck, only dust and splinters: that cloud belongs to the effects in Unreal.
- The wreck is 3.9 cm off the ground at the rear, on the stub of an axle. The log lies partly inside beams and posts there;
  it does not show from the game camera. In the other clips the log and the wheels cut nothing (`verify.py`).
- No clip of another unit fits: the Ballista has other bones (no log, slings or middle wheels), the others are humanoid.
