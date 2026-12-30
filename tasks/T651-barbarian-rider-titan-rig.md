---
id: T651
title: Rig and clips of the Rider and the Titan of the Barbarians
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
owner_action: Look at the rig and the clips of the Rider and the Titan (Barbarian) in the Hub
---

## Goal

The owner, 2026-12-29: "pode continuar o rig do Rider e do Titan dos bárbaros. Foque em realismo no movimento, usar o
movimento do jogo está ficando meio feio. E mantenha o tipo de ataque: por exemplo o Titan dos bárbaros, se não me
engano, atira raio, tipo o dos dwarfs."

Art steps 7 (join and rig) and 8 (animation) of both units, by the direction below.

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

## Clips (step 8)

- Rider: Idle, Walk (115 cm/s), Run (gallop, 606 cm/s), Attack (a thrust of the spear, `hit` 15), IdleRear, Death (the fall
  of T649). `rider/animation/keys.py`.
- Titan: Idle, Walk, Run (gallop under one wing beat a stride, 600 cm/s played at .90), Attack (lightning: spear to the sky,
  then levelled at the foe, `hit` 18), IdleRear, Burst (`burst` 24). `animation/death` in the Hub is the Burst: the match
  plays the burst for a titan, and without leg bones he cannot fall off. `titan-barbarian/animation/keys.py`.
- Kit, all optional in `RIDE` or `keys.py`: wing keys (`wing`), `STAND`, `BEAT`, bones left out (`without`), `toe` (where a
  hoof turns), `hair` (how deep a hoof tip may brush the ground), `lie` (how the fallen weapon lies), event `burst`.
- Known: the hooves of both horses are long (hair on the Rider's, long tips on the Titan's). Turning about their real tip
  made the hock jump in the walk, so they turn nearer the fetlock and the tip dips into the ground as a heel lifts: up to
  6 cm of hair on the Rider's horse, 3 cm of hoof on the hind legs of the Titan's.

## Checks

- `kit/ride_verify.py`: RESULT passed for both (ground, hooves that do not slide, loops, jumps, spins, skin, hit, pace,
  exported files); films looked at.
- `kit/check_rig.py`: RESULT passed for both (blend and FBX: bones, triangles, one mesh, one material, weights, floor,
  texture sizes).
- Bent by hand and looked at: neck, legs, tail, reins, wings (three joints, each side alone), arms with the spear.
- Humans: the clips of the Mercenary keyed again with the changed kit on the rig of T649: `ride_verify.py` passes and
  `clips.json` is the same. Its `ride.py` was not run again (the new keys are off without `wing` and `without`).
- No independent reviewer.

## Next

- Steps 9 and 10: both in Unreal (`unreal/units/*.json`, `import_light_unit.py`, far versions, audit). The lightning of the
  Titan leaves the point of the spear: a socket on `weapon_r` and the effect of the Dwarf Titan (`content/effects`).
