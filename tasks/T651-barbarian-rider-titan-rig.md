---
id: T651
title: Rig of the Rider and the Titan of the Barbarians
status: review
implementer: claude
reviewer: codex
branch: claude/T651-barbarian-rider-titan-rig
depends_on: [T635, T645, T649]
area: [art]
scope: [art/models/barbarians/**, art/models/humans/kit/horse.py, art/models/humans/kit/ride.py, art/models/humans/kit/ride_clips.py, art/models/humans/kit/ride_verify.py, content/art/barbarians/**, content/art/shared-parts.json, tasks/T651-barbarian-rider-titan-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body of the Rider and the Titan (Barbarian) in the Hub
---

## Goal

The owner, 2026-12-29: "pode continuar o rig do Rider e do Titan dos bárbaros. Foque em realismo no movimento, usar o
movimento do jogo está ficando meio feio. E mantenha o tipo de ataque: por exemplo o Titan dos bárbaros, se não me
engano, atira raio, tipo o dos dwarfs."

Art step 7 (join and rig) of both units. The direction for their clips, the next step, is recorded here.

## Direction for the animation (owner)

- Movement as real animals and riders move, not a copy of the WBC2 sprites: the gaits of the kit (`ride_clips.py`, hoof
  order of a real horse), the death of T649 for the Rider, a real wing beat for the Titan.
- Each unit keeps its kind of attack. Rider: a thrust of the spear in melee (piercing, range 0). Titan: lightning at
  range 8, WBC2 effect EMM2, the same family as the Dwarf Titan (`reverse-engineering/notes/effects.md`); a titan bursts
  when it dies.

## What was done

- `art/models/barbarians/rider/rig/unit.py`, `titan-barbarian/rig/unit.py`: `U` (the man on foot) and `RIDE` (his horse).
- Kit: `ride.py`, `ride_clips.py` and `ride_verify.py` read `KIT_UNITS` as `join.py` does. `horse.py`: `wing()`,
  `mirror()`, `wing_bones()` and `drop()`; `ride.py` takes `wing` (a winged horse) and `without` (bones done without,
  their skin goes with the bone above) from `RIDE`. Without these keys nothing changes for the riders of the Humans.
- Rider: 5,922 triangles, 35 bones (horse 22, rider 12 with legs of his own as T649, `weapon_r`).
- Titan: 5,981 triangles, 35 bones: horse 22, three a wing (shoulder, elbow, wrist), rider 6 (`r_pelvis`, `r_chest`,
  upper and lower arms) and `weapon_r`. To stay in 35 he has no bones for legs, low back, head and hands.
- Hub: `model/assembled` v001 and `rig/body` v001 of both, as review; step `blender` marked done.

## Checks

- `kit/check_rig.py`: RESULT passed for both (blend and FBX: bones, triangles, one mesh, one material, weights, floor,
  texture sizes).
- Bent by hand and looked at: neck, legs, tail, reins, wings (three joints, each side alone), arms with the spear.
- Not run: the riders of the Humans were not built again with the changed `ride.py`; no independent reviewer.

## Next

- Step 8, animation, of both, by the direction above. The Titan needs wing keys in `ride_clips.py` or keys of its own,
  and clips that do not ask for the bones it does without.
