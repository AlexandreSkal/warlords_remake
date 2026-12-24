# Dwarf Berserker, one mesh and skeleton (T228)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall (1.53 with the spike), facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <light-set.glb of model/light> <out dir>
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` joins body, helmet and both blades, removes the part of the bracers
  hidden inside the blades and bakes one texture set: colour 2048 px, normal and
  ORM 1024 px. 5,844 triangles, limit 6,000.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`) on
  his own joints. Helmet on `head`, blades on `lowerarm_l` and `lowerarm_r`, all
  rigid. No extra bone: he holds nothing, his hands are fists.
- **Keep the hand straight with the forearm** in every clip: the blade runs beside
  the fist, and a bent wrist pushes it into the iron.
- Shoulder plates follow the upper arm by about half and the clavicle for the rest,
  so the spikes stay outward when the arms hang.
- Front and back cloth follow both thighs, mixed over the middle. With a knee high
  the front cloth goes up at that side and shows the leg.
- `poses.py`: arms by direction (upper arm, forearm, spikes); start the clips of
  step 8 from `make()`. It gives half of the roll of the forearm to the upper arm.
  With both blades up and spikes outward that roll is 163 degrees and the shoulder
  plates turn to the back: a smaller roll looks better.
