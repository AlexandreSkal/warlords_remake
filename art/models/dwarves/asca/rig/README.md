# Catapult, one mesh and its own skeleton (T502)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Method and scripts from the Battering Ram (`../../asba/rig/`). Metres, wheels 0.70 m, facing -Y, loaded at rest.

```
L=<dir with the *-light.glb of model/light>; B="blender -b --factory-startup --python-exit-code 1 -P"
$B join.py   -- $L <out dir> [--draft]                 (about a minute; the draft takes seconds)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/asca.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels]
```

- 5,956 triangles, one material: colour 2048 px, normal and ORM 1024 px. The four wheels share one part of the picture.
- A machine cannot use the shared humanoid skeleton. `machine.py` has its 16 bones, limit 35; nothing bends,
  every loose piece is stiff on one bone. A turn about +X throws, or swings to the rear what hangs:

```
root
  wheel_fl, _fr, _rl, _rr     + about X rolls forward, 0.35 m radius: 1 m is 164 degrees
  body                        chassis with half-moons and armoured ends; rocks without moving the wheels
    tower_l, tower_r          planks, post, bands, cap; stand still, for the wreck
    winch                     roller, axle and outer ends
    lever_l, lever_r          upright pin with its bearing; free from -75 to +45 degrees
    arm                       with the main axle, its collars and end discs
      weight                  counterweight, hangs on the pin of the arm
      cord                    from the ring at the tip
        pouch                 the sling; bends at its collar
          ball                size 0 hides it: the game flies its own
```

- `poses.throw(arm, weight, cord, pouch)` takes degrees against the world, so 0 keeps a part hanging as at rest.
- `poses.shot(arm)` is the way of the shot, after WBC2 (`ASCAf.RLE`): the arm turns 150 degrees over the axle, the ball
  leaves at 115, the sling goes on to the front and the counterweight swings up behind the towers. `verify.py` finds it free all the way.
- **The counterweight may not hang straight down while the arm passes 58 to 160 degrees**: it is longer than the space
  under the axle and cuts the cross beams. It must swing to the rear with the arm, as in `PATH`; the way back too.
  With the arm at rest it is free from -12 to +8 degrees, the sling from -16 to +60.
- No rope joins winch and arm, in the concept or in WBC2: when the winch turns, the arm comes down without one.
- The poses are tests; `wreck` only shows what can come off. WBC2 has no wreck, only dust and splinters (`ASCAd.RLE`).
