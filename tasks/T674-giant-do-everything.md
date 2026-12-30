---
id: T674
title: Giant of the Orcs, from 3D to the Unreal game ("Do everything")
status: in_progress
implementer: claude
reviewer: art-reviewer
branch: claude/T674-giant-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/giant/**, art/models/orcs/giant/**, content/art/shared-parts.json, content/art/unit-standard.json, content/art/unreal-units.json, unreal/units/giant.json, content/ui/pictures/**, content/voice/**, content/effects/**, tasks/T674-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

# T674: Giant, do everything up to Unreal

Owner request of 2026-12-30 (Hub, "Do everything", part of "Do the whole race"): 3D, rig, animation, Unreal, voice, picture and
effects of `orcs/giant`, approved by the agent `art-reviewer` in the place of the owner.

## Reuse check

| Part of the concept | Proposal | Starts from |
|---|---|---|
| Body with gold breastplate, shoulder plates with spikes, horned cap, hair, sash, mail, wrist bands, boots (one figure in the approved T-pose) | `new`, one Tripo run | nothing like it; the style guide says never to stretch the Orc into him |
| Mace: ball with spikes, shaft wound with blue leather, two gold pieces | `new`, Blender, no credits | solid after `views/mace`; no mace or club on main, the flail of the Minotaurs has a chain |
| Skeleton | `reuse` | `art/pipeline/skeletons/humanoid.json` and a weapon bone, by the kit of the Humans |
| Clips | `adapt` | captured motion of `art/pipeline/mocap/`, set for the heavy body; those of the Orc (T668) when they are on main |

## Progress

- [ ] Reuse check
