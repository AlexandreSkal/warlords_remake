# Goblin Shaman of the Orcs (T680)

The body of the Goblin (`../goblin/`, `model/body` v003) without what is only the Goblin's, and with his own: crown of nine feathers with a small
skull, apron of eight bones, crystal, grey hair, staff. No Tripo. Files in the Hub, editable ones in `~/Projects/warlords-media/orcs/t680/`.
Light pieces: front +X, his left +Y, up +Z.

| Script in `light/` | Makes | From |
|---|---|---|
| `bare.py` | the high body: collar laid flat, throat, breast and back of the cap painted from the views, shorter tusks | the Goblin's `body-high.glb` |
| `../../dwarves/hero-bodies/make_light.py` | the light body, 4,220 triangles | `bare.glb`: `4220 .69 from=.79 blue=36456B more=.026,.055,.034,1.7 near=.0 unwrap=45 hands=1.5 more=.043,.342,.058,2.0 more=.036,.034,.032,1.6` |
| `adorn.py` | crown, apron, crystal and hair, high and light (1,470) from one picture | the views and `bare.glb` |
| `make_staff.py` | the staff, high and light (266) | its views |
| `merge.py` | body and adornment in one file | both |

- The hair is locks of their own (`strand`): flat, pointed, closed, laid over what is below them; no sheet. v001 to v003 had one mass, refused each time.
- The apron begins under the buckle and stands whole ahead of `y` in `APRON` of `rig/unit.py`; a row behind it makes the kit take it for the jerkin.

## Rig and clips

The kit of the Humans with `KIT_UNITS=art/models/orcs`. He is 2.26 m with the crown, 1.80 m without, drawn at `size` .75 as the Goblin.

- The apron has two bones of its own, `apron_1` and `apron_2` (`hang` in `rig/unit.py`, `../../humans/kit/hang.py`): straight down, never through a leg
  or into the ground. Only loose pieces that lie whole in the mask belong to it, or points of the jerkin go along and tear.
- Stand, walk, run and fall are the Goblin's captures; only the staff has keys. The attack adds a crouch and a step to the stand (`over`).
- `flat=.60`: on his face the crown stands up behind his head.
