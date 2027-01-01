# Giant of the Orcs (T674)

Files are in the Hub (`model/*`, `rig/body`, `animation/*`); nothing heavy is in git. The model of Tripo, the mended body and the blend of the clips: `~/Projects/warlords-media/orcs/t674/`. Axes of the models: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5 (multiview, 2K, PBR, delight), one run, task `01a2c71d-b2f4-7ad6-ba65-86922ab50ba9`; mended by `light/mend_body.py` | 5,365 |
| mace | solid in Blender, no credits | 440 |

```
npx @gltf-transform/cli copy <tripo raw>.glb dec.glb
blender -b --factory-startup --python-exit-code 1 -P light/mend_body.py -- dec.glb m
python3 -I ../../barbarians/units/tune.py m/body-mended.glb m/body-high.glb metal=128 skin=155 bronze=150,106,38 tint=.93,.95,.92
blender -b --factory-startup --python-exit-code 1 -P ../../dwarves/hero-bodies/make_light.py -- m/body-shape.glb <out> body 5130 from=.79 blue=1F3260 \
  bake=m/body-high.glb add=m/horns-light.glb head=3.2 hands=1.7 band=.331:.397 flat=.060:.108:.195:.243 skin=.085:.215:.330
blender -b --factory-startup -P ../../minotaurs/units/make_solids.py -- mace <views/mace> <out>
```

Rig and clips, with the kit of the Humans (`KIT_UNITS=<repository>/art/models/orcs`): `join.py`, `rig.py`, `make_clips.py`, `export.py`,
`verify.py -- giant ...`, from `art/models/humans/kit`. His measures are in `rig/unit.py`, his keys in `animation/keys.py`; he holds the mace
in the left hand, so the captured blow is mirrored (`Mocap(..., mirror=True)`). In the game he is 2.05 times as large (`unreal/units/giant.json`).

## Mended after the last review

`mend_body.py` draws the sixth finger of each hand into the edge of the palm (Tripo put it beside the little finger) and presses the thorn and the
lump on the back edge of each shoulder plate down to the clean profile beside them. `hands=1.7` keeps the closed palm smooth in the light model.
After any change of the body run the whole recipe again: join, rig and clips need no other change.

Small things left: torn gold at the foot of the front horn of the left plate, a dark triangle under each side of the jaw, skin-coloured patches in
the hair beside the straps, pointed fingertips.

## Movements made again (T727)

Owner, 2027-01-01: fluid and heavy, not after WBC2. Walk and Attack are new, the others follow once these are approved. To see them:
`/production/art/orcs/giant/motion` in the Hub.

- Two blows with both hands, flat and low, that are one chain without an end (`AttackChain` in `animation/keys.py`): Attack (v008, frames 1 to 53) from
  behind his left shoulder to his right, AttackBack (v004, 53 to 105) back again. Each plays in 1.1 s and hits at its frame 29. The way on after a blow
  lifts the mace for the next, so they begin and end over his shoulder and not on Idle: the game must take turns with them and fade from and to Idle
  (10 frames are 0.2 s, its blend time). It plays only Attack so far. `AttackShow` (v002) is four of them in a row with those fades, only to look at.
- The feet stay where he stands, hips go first, then chest, mace and head. `BODY`, `RIGHT` and `LEFT` are the keys, half a chain each, the second a mirror.
- Dust: `sweeps` in `content/effects/settings.json` names who raises it and how much. The movement page draws it from the way of the mace
  (`hub/public/motion-dust.js`); the game does not read `sweeps` yet.
- Armour (rig v005): `light/finish.py <join dir> <out dir>` runs between `join.py` and `rig.py`. It works on the pictures only: gold with stains, worn rim,
  groove, rivets and dents, shade where parts meet, crisper mail and leather. Before it the body had a tenth of its texture, because two long faces of the
  mace were unwrapped as threads; `even()` in `art/pipeline/tools/join_unit.py` lays such pieces flat, and `join.py` stops when half the texture is empty.
- Proportions: his arms were too short to reach round his belly with both hands. `reshape` in `rig/unit.py` makes them a fifth longer and the belly a
  fifth less deep, after weights and joints are found (owner, rig v004).
- Tried and left: both hands with the captured arms (v003, into the belly), one hand (v004 flickered, v005 smooth, but not liked). Solved frame by
  frame, a wrist flips where the shaft lies along the forearm: `both` smooths its roll over the frames, and `jerk` in `LIMITS` measures it.
- The mace goes low round him and back along the same way. Led up through the middle before him it circles each forearm once in a chain and winds it up.
  The forearm, not the wrist, takes the turn of a hand in a chain; `verify.py` measures how far a wrist is wound up (138 degrees before, 45 allowed).
- Walk (v006): captured big steps, with the sway of trunk and hips added by `over`. He drags the mace: the word `drag` tips it in the hand until its
  ball lies on the ground. It fits his speed in the match by itself (462 of 465 cm/s).
- Run (v003): a charge, captured angry run, 0.75 s a cycle; the mace trails behind him off the ground. Idle (v003): he leans on the mace, `ride=0` keeps his hand in place while he breathes.
- Convert (v005): one wide arc of the mace, from the ground at his left over his head down to his right, and back the same way, as the owner drew it; feet planted. `flow` lets every curve go on through its keys, so nothing stops on the way. The captured roar of v003 trembled and was dropped. The elbow (`er`) stays across from the ball, below it when it is up and outside when it is at his right, or the hand must turn over; `calm` smooths what roll is left.
- Death (v003): `knees-then-face`; the mace leaves his hand at frame 14. `LIMITS` allow a third of a forearm under his chest as he lies.
- Known: Idle rests the mace before him and the Walk drags it behind, so it goes round when he sets off; seen only in the fade of the game.
- Blend of the clips and the joined model: `~/Projects/warlords-media/orcs/t727/` (newest clips in `v008/`).
