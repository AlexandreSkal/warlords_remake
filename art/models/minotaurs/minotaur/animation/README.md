# Minotaur, clips (T312)

Art step 8. The clips follow the WBC2 unit AMIX on the shared skeleton plus the seven
bones of the flail. The files are in the Hub under `animation/*`. All clips are in
place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: minotaur.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_Minotaur_*.fbx [only=Walk,Run]
blender -b <out dir>/minotaur-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

`only=` checks some clips, so that one Blender per clip can run at the same time
(give each its own FBX).

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w`, captured | walk | Loop of 26 frames, 1.28 m: 118 cm/s, for when he is slowed. The ball swings beside the leg. |
| Run | captured | run | Loop of 21 frames, 3.93 m: 449 cm/s; his balance speed is 450. |
| Idle | first frame | idle | The flail hangs from the right hand; the breathing is ours. |
| Attack | `f` | attack | Throws the flail back and up, left arm ahead, long step with the right foot, the ball comes over the shoulder and down in front. 44 frames, `hit`: frame 20. |
| IdleSwing | `a` | idle-swing | Swings the flail twice round at his side, the left arm out; played now and then. |
| Death | `d` | death | The knees give way, the flail slips from his hand, he falls on hands and knees, stays there with his head down, reaches ahead and drops on his face. Hold the last frame. |

- `chain.py` moves the chain and the ball: gravity, a heavy ball, the ground and round
  bodies for legs and trunk. They have no key poses; change the hand and they follow.
  Only IdleSwing pulls the ball towards a circle. Clips that are no loop start
  with the chain of Idle frame 1, and all but Death end with it.
- Run reuses the captured motion of the Dwarf Runner, Walk that of the Dwarf Infantry
  and the Runner, scaled to his legs. A clip of another unit needs `chain.swing` for the flail.
- Play them at `speed / 1.18 m/s` and `speed / 4.49 m/s` or the feet slide.
- At the hit the ball is 1.85 m ahead of him (the poleaxe of the Dwarf Lord ends about 1.3 m ahead): check the
  distance at which he stops in front of an enemy in the game (step 10).
- In Death `weapon_r` leaves the hand and has location keys (Dwarf Lord: the same, T219);
  Unreal must import the translation of that bone.
- `verify.py` differs from the Human Peasant's: skin may stretch 22 cm instead of 12, at the back
  hem of the coat when a thigh goes far ahead, and 23 where the mane lies on the collar, both
  looked at from behind; in Run a leg may move 36 cm a frame and each foot stands on the
  ground for 3 of 21 frames.
- WBC2 has no run and no duration of a frame was found, so the timing is ours. No GetUp.
