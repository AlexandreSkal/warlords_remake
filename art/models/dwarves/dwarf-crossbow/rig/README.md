# Dwarf Crossbow, one mesh and skeleton (T207)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall (1.44 with the hat), facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir>
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` fits hat, quiver and crossbow, closes the right hand round the
  stock, bends the left one to carry it from below, removes the part of the head
  that nobody can see under the hat, and bakes one texture set: colour 2048 px,
  normal and ORM 1024 px. 5,978 triangles, limit 6,000: there is no room for more.
- The stock is slimmer where the hand holds it, 4.8 cm instead of 7.6, and the
  long trigger lies under the fingers.
- The crossbow runs 28 degrees oblique through the hand, as a rifle stock does.
  Without that angle he cannot aim with a natural elbow.
- `grip.json` has the line of the stock in both hands. `poses.py` uses it to put
  the hands on the crossbow by IK: start the clips of step 8 from `arm()`.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`)
  on his own joints. Hat on `head`, quiver on `spine_03`, crossbow on `hand_r`,
  all rigid. The beard follows the head above and the chest below; the coat
  follows the thighs only in part.
- His arms are short: with the left hand under the stock, the left shoulder must
  come forward (`clavicle_l`) and the hand stays just ahead of the right one.
- The string cannot move: there is no bone for it. Reloading is only a gesture.
