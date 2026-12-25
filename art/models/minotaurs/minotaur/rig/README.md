# Minotaur, one mesh and skeleton (T308)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 2.10 m to the horn tips, facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir> [--show]
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` closes the right hand round the grip, half closes the left one and
  bakes one texture set: colour 2048 px, normal and ORM 1024 px. 5,996
  triangles, limit 6,000: there is no room for more. Flat places of the body
  pay for the hands.
- The grip is 6 cm across inside the fist instead of 10, or his fingers could not
  close; both ends keep their size.
- The light body has its texture in very many pieces, so `join.py` bakes it first on
  large ones at twice the size and collapses edges only inside them. `charts()`
  gets `bend=.7`: with its .5 the piece of his round back came out squeezed and
  the mane was a smear. `verify.py` measures this now. The full run takes one to
  three minutes; use `--draft` while working on shapes.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`) on
  his own joints and adds seven bones for the flail, 30 in all (limit 35):
  `weapon_r` under `hand_r` as the Dwarf Lord has, `chain_01` to `chain_05` (one
  for each link) and `chain_06` (the ball). Without keys they follow the hand
  as a stiff bar, so clips of other units must get keys for the chain.
- The flail is 92 cm from the cap to the lowest stud. With the grip level the
  hand must be at 1.0 m or higher, or the ball goes into the floor; an arm
  hanging straight is too low.
- Below the belt the coat follows the thighs, each front half its own leg.
- `poses.py`: start the clips of step 8 from `make()`. `chain` gives the direction
  of the first link and of the ball. `grip.json` has the line of the grip.
- Not in Unreal yet (step 9). Check there that the extra bones import and that the
  far versions keep the chain.
