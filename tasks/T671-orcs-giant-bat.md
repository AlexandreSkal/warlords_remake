---
id: T671
title: "Giant Bat of the Orcs, from the options to the Unreal game"
status: review
implementer: claude
reviewer: art-reviewer
branch: claude/T671-orcs-giant-bat
depends_on: [T546, T560, T665]
area: [art, gameplay]
scope: [content/art/orcs/giant-bat/**, art/concepts/orcs/giant-bat/**, art/models/orcs/giant-bat/**, art/models/dwarves/aafb/**, unreal/units/giant-bat.json, content/art/unit-standard.json, content/art/unreal-units.json, content/mechanics/attack-rate.json, content/effects/attack-sounds.json, content/ui/pictures/**, tasks/T671-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept VA05, models, rig and clips of the Giant Bat in the Hub
---

## Goal

"Do everything" for `orcs/giant-bat` (owner, Hub, 2026-12-30): options, concept, views, 3D, rig, animation, Unreal, voice, picture and
effects in one chat. The `art-reviewer` approves in the place of the owner. The unit serves Undead, Minotaurs and Orcs.

## Parts: what is reused and what is new

| Part | How | From |
|---|---|---|
| Body with head and ears | adapt: slimmer spindle (`shape.py`), own colours, no black stripes | `dwarves/aafb` `model/body` v001, `rig/body` v002 |
| Wings with claws | adapt: ochre leather, inner edge follows the slimmer body | `dwarves/aafb` `model/wing` v001 |
| Skeleton, weights | reuse | `dwarves/aafb` `rig/body` v002 |
| Idle, Walk, Run, fall | reuse | `dwarves/aafb` `animation/*`, death v001 (VA01) |
| High detail pieces, light set, colour picture | adapt (`high_set.py`, `make_bat.py`); normal picture without the ridge of the black stripes, eyes without shine | `dwarves/aafb` `model/*`, `rig/body` v002 |
| Bite | new keys on the same bones | `art/models/orcs/giant-bat/animation/make_clips.py` |

No Tripo run, no credits. The model was adapted before the final drawings, and the drawings follow it, so that both agree.

## Log

2026-12-30, "Do everything", stopped at the concept:

- Options: passed. The reviewer took option A, VA01.
- Reuse check: passed, nothing to pay for in Tripo.
- Concept: refused three times, VA02, VA03, VA04 (`concept/character` v001 to v003). After two failed new versions the rule is to stop. The
  one blocking point of VA04: in `character-front.png` and the front view of `sheet.png` the bare tan of the muzzle rises to the eyes with a
  hard edge; `head.png` has it right, fur between the eyes and tan only at the tip. The other points of VA03 were answered.
  Remarks: a grey sliver under each eye in the view from above; curls on the wing arms near the body; the side eye a lighter red; the
  corners of the mouth in `head.png` rise a little.
- Voice: passed, `voice/lines` v001, measured only; no person heard it. Not in the game yet, as the unit is not.
- VFX: none needed. WBC2 shows no missile and no fire for it, range 0 (`reverse-engineering/notes/effects.md`).
- Not started, because they need the approved concept: Views, 3D, Rig, Animation, Unreal, Picture. Nothing of them is in the Hub.

Ready for whoever goes on (own checks only, not reviewed):

- `art/models/orcs/giant-bat/build.sh` makes the high detail pieces, the light model with bones, five clips and the straight pictures in
  about two minutes. The check of the rig and those of the clips pass.
- The same tan patch is on the model: `tip` in `paint` of `shape.py` (end it lower, below z .150, with a softer edge) before painting again.
- `rig/verify.py` of the Firebat takes this bat too, but lets its slimmer body rest up to 6 cm over the floor (it is 3.7): the reviewer of the
  rig decides if that is right.
- Branch `claude/T671-unreal-prep`: unit file, contact frame of the bite with its test, the line in `unit-standard.json`, notes. Not built, not
  tested, not imported. It is apart because `main` must not name a unit that is not in the game.

## Taken up again (owner, 2026-12-30)

- Concept VA05: the bare snout ends below the eyes (`shape.py`, `art/concepts/orcs/giant-bat/muzzle.py`).
- Views, both pieces, light model (5,026 triangles), rig and five clips are in the Hub; all six checks of `build.sh` pass. Voice was there.
- Unreal: `unreal/units/giant-bat.json`; import and film in the shared branch of T674.
- No independent reviewer saw it, for the "Do everything" run had ended.
