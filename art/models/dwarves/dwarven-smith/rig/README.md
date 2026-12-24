# Dwarven Smith, one mesh and skeleton (T213)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall (1.46 with the cap), facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir> [draft]
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` fits cap, tongs and both hammers, closes both hands round the hafts,
  removes what nobody can see (head under the cap, trousers high under the
  apron) and bakes one texture set: colour 2048 px, normal and ORM 1024 px.
  5,973 triangles, limit 6,000: there is no room for more. `draft` bakes small
  pictures for a quick look.
- Tripo gave each hand six fingers. `four_fingers()` removes the outer one; the
  high and light models in the Hub still have it.
- The left hammer is a turned copy of the right one and shares its texture.
- The hammers lean 20 degrees to the fingertips and a striking face looks along
  the arm. `grip.json` has the line of the haft in both hands; `poses.py` puts
  the hands in place by IK: start the clips of step 8 from `make()`.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`)
  on his own joints. Cap on `head`, tongs on `pelvis`, hammers on `hand_r` and
  `hand_l`, all rigid. The braids follow the head above and the chest below.
- The apron follows both thighs, mixed over the middle. In a walk it covers the
  legs; on one knee the front thigh lifts it and shows the trousers, as cloth would.
- His arms are short: a hammer reaches the floor only if he kneels and bends the
  back a lot. Reach is about 48 cm from shoulder to haft.
