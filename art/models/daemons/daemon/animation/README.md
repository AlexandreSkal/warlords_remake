# Daemon, clips (T313)

Art step 8, after the WBC2 unit AADE, on the skeleton of `rig/body` (23 shared bones, six
for the wings, six for the lash). The files are in the Hub under `animation/*`. All clips
are in place, 24 fps. He always flies: **the height is in the clips** (pelvis about 2.7 m).

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: daemon.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_Daemon_*.fbx [only=Walk]
blender -b <out dir>/daemon-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

Run verify, render and film with one process per clip, at the same time: seconds, not minutes.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Idle | stand | idle | Loop of 40 frames. Body level, whip coiled, one soft wing beat (WBC2 only glides). |
| Walk | `w` | walk | Loop of 28 frames, more upright; for 300 cm/s, when he is slowed. |
| Run | `w` | run | Loop of 20 frames, body level, full beat with the wing tips far below him; for 600 cm/s, his balance speed. |
| Attack | `f` | attack | The coil falls open, arm back and up while the wings beat down, then arm and lash come over and down in front as he dives. 41 frames, `hit`: frame 25. |
| Death | none | death | Struck, wings fly up, he drops on his chest and lies with open wings. 64 frames, on the ground from frame 30. Hold the last frame. |

- WBC2 shows no fall: he bursts into fire (sheet `d`, a cloud without a body). A burst
  belongs to the effects in Unreal; the fall is ours.
- No clip of another unit fits: they all walk on the ground, he has no step. Reused are the
  arm IK of `../rig/poses.py` and the chain of the Minotaur (`chain.py`, new argument
  `still`), which moves the lash in Attack and Death.
- A flier has no feet on the ground to measure, so 300 and 600 cm/s are chosen, in
  `flySpeed` of `clips.json`. **Step 9**: the import measures the speed of a clip from the
  feet; give it `flySpeed` instead. Play at `speed / flySpeed`.
- Step 9, too: life bar and click area must go up to him; a shadow on the ground shows where he is.
- At the hit the tip of the lash is 3.2 m ahead and 1.3 m up, then it sweeps down to 0.7 m
  and back to 2 m ahead. Check the distance at which he stops in front of an enemy (step 10).
- The gold mask of the belt sinks up to 11 cm into the ground when he lies on it.
- WBC2 gives no duration of a frame, so the timing is ours. No GetUp.
