# Wolfrider of the Orcs (T677)

A rider and his wolf in one mesh, one texture set and 35 bones, 5,905 triangles. Files in the Hub; the raw wolf of Tripo is in
`~/Projects/warlords-media/orcs/t677/raw/`. Light pieces: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| wolf | Tripo HD v3.5, one run, `01a2c757-4c80-708e-833e-74f91bae0176`, then `mend_wolf.py` (small teeth) | 2,618 |
| rider | the body of the Orc (`orcs/orc model/body@v003`) through `adapt_orc.py`, no credits | 2,490 with tusks |
| sword | `sword_view.py` (views from the approved sheet, grip of the Orc), `../orc/light/make_sword.py` | 318 |
| shield | `make_shield.py` from its two views | 253 |
| tack | `make_tack.py`: fur hide, girth, chest strap, laid over the wolf by rays | 232, and 170 triangles of wolf under the hide go |

Order: `mend_wolf.py`, `adapt_orc.py`; light bodies with `../../dwarves/hero-bodies/make_light.py`:

```
wolf:   body 2620 from=.79 face=.30 head=1.8 unwrap=45 more=.107,-.245,.085,1.7
rider:  body 2420 from=.79 blue=3F5578 near=.8 more=0,.405,.085,1.75 more=.024,.419,.020,1.35 unwrap=45
        ../orc/light/touch_up.py ... eyes, then amber.py, then ../orc/light/tusks.py
both:   team_blue.py, last: the game dyes what is clearly blue, so the fur is held grey and the cap and mantle are made bluer
```

`make_tack.py` comes last and writes `horse-light.glb`, the wolf wearing it all: the mount `ride.py` takes. Beside it `wolf-light.glb`, the light wolf without tack: hide and
straps move as its skin does (`skin` in `RIDE`). The light tack has the pictures of the high one on the same places, so nothing is baked; its buckle is painted.

## Rig and clips

The riding kit of the Humans with `KIT_UNITS=art/models/orcs`, commands as in `../../barbarians/units/RIDERS.md`; measures in `rig/unit.py`, movement in
`animation/keys.py`. The kit learned for this wolf, all off by default: `tall`, `level`, `elbow` (it bends back), `jaw` (a bone of its own), `face`, `brush`
(width of the tail), `guard`, `GAIT` (a gait by its values), and in `join.py` `turn` and `loops` for a shield on a thick forearm.

- The hand of the shield has no bone; its place went to the jaw. The jaw at 0 is wide open, as modelled; closed is about -24.
- A beast on four paws with another body, the War Dog, can take the 22 bones of the wolf, `GAIT` and `BEAT` of `keys.py`.
- `ride_verify.py` passes. `clear` in `RIDE` adds: the shield cuts no leg, trunk or mount, and the dead wolf rests on croup, flank, neck, head and tail (`trunk` of Death).
- Look at the chest strap in IdleHowl after any change of tack: it broke there twice.
