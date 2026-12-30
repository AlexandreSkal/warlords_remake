---
id: T668
title: Orc of the Orcs, from 3D to the Unreal game ("Do everything")
status: blocked
implementer: claude
reviewer: art-reviewer
branch: claude/T668-orc-to-unreal
depends_on: []
needs_owner_approval: true
---

# T668: Orc, do everything up to Unreal

Owner request of 2026-12-30 (Hub, "Do everything", part of "Do the whole race"): 3D, rig, animation, Unreal, voice, picture and
effects of `orcs/orc`, approved by the agent `art-reviewer` in the place of the owner.

## Reuse check

| Part of the concept | Proposal | Starts from |
|---|---|---|
| Body with cap, mantle, mail, belts, wrist cloth and shoes (one figure in the approved T-pose) | `new`, one Tripo run | no orc body exists; it is the base of the group `green-large` |
| Curved broad sword with round guard | `new`, Blender, no credits | solid that follows the outline of `views/sword`; the swords made so far are straight, with a cross guard |
| Skeleton | `reuse` | `art/pipeline/skeletons/humanoid.json` and `weapon_r`, by the kit of the Humans |
| Clips | `adapt` | captured motion of `art/pipeline/mocap/`, as for the Barbarian and the Reaver, set for the thick body |

## Progress

- [x] Reuse check (reviewer: pass)
- [x] High detail: body `model/body` v003, sword `model/sword` v002 (reviewer: pass). One Tripo run, about 45 credits
- [ ] Light model: `model/light` v003 refused, the second new version that failed, so this run stopped here
- [ ] Rig, animation, Unreal: they depend on the light model
- [x] Voice: `voice/lines` v001 (reviewer: pass; no person heard it)
- [x] Picture: `picture/card` v001, in the game (reviewer saw the drawing: pass)
- [x] Effects: none to make, the Orc strikes with a plain sword and has no spell

## Why it stopped

| Slot | Version | What the reviewer refused |
|---|---|---|
| `model/body` | v001 | eyes without iris and pupil, hooks on the tusks, stains |
| | v002 | grey band on the forearm, yellow patch on the wrist cloth |
| `model/sword` | v001 | white areas and a copy of the ridge on the guard |
| `model/light` | v001 | the same guard, closed eyes, nose like a beak |
| | v002 | blue shards on the neck, torn flap of the hood, blue in the left ear, the wrist |
| | v003 | grey band beside the right wrist cloth, green shards on the cap behind the right ear |

## Next

1. The owner decides: accept `model/light` v003 as it is, or let another version be made. Cause and commands for the wrist are in
   `art/models/orcs/orc/light/README.md`. No Tripo credits are needed.
2. Rig: `art/models/orcs/orc/rig/unit.py` is ready and passed `verify.py --rig` with v003 (5,967 triangles, 24 bones). `model/assembled` and
   `rig/body` v001 in the Hub come from the refused v001: make them again.
3. Clips: `art/models/orcs/orc/animation/keys.py` passes every check of `verify.py` (Idle, Walk, Run, Attack, Death); nobody reviewed them and they
   are not in the Hub. Films to look at and the editable file: `~/Projects/warlords-media/orcs/t668/`.
4. Then Unreal: `unreal/units/orc.json` is not written yet.

The kit of the Humans got new options for this (`thumb_at`, `pit`, `own`, `ahead`; `ground`, `cut` and `straight` in `mocap.py`); the old units keep
their defaults: the clips of the Pikeman were made again and pass every check.
