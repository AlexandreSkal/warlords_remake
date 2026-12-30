---
id: T668
title: Orc of the Orcs, from 3D to the Unreal game ("Do everything")
status: in-progress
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
- [ ] 3D: high detail, light
- [ ] Rig
- [ ] Animation
- [ ] Unreal
- [ ] Voice, picture, effects
