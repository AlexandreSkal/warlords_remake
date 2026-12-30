---
id: T678
title: Ogre of the Orcs, from the approved views to the Unreal game ("Do everything")
status: in-progress
implementer: claude
reviewer: art-reviewer
branch: claude/T678-ogre-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/ogre/**, art/models/orcs/ogre/**, content/art/shared-parts.json, content/art/unit-standard.json, content/art/unreal-units.json, unreal/units/ogre.json, content/ui/pictures/**, content/voice/**, content/effects/**, art/concepts/ui/card-style/**, tasks/T678-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

# T678: Ogre, do everything up to Unreal

Owner request of 2026-12-30 (Hub, "Do everything", part of "Do the whole race"): 3D, rig, animation, Unreal, voice, picture and
effects of `orcs/ogre`, approved by the agent `art-reviewer` in the place of the owner.

## Reuse check

| Part of the concept | Proposal | Starts from |
|---|---|---|
| Body with hair, hide tunic, blue shoulder caps, rope, breeches, studded wrist bands, shoes (one figure in the approved T-pose) | `new`, one Tripo run | the style guide says "own mesh": never stretch the Orc into him; no other blue-grey barrel body exists |
| Club: wooden root with leather grip and about 25 stone spikes | `new`, Blender, no credits | `views/club`; method of `goblin/light/make_club.py`. The club of the Goblin is a small smooth stick, the mace of the Giant a ball with a shaft |
| Skeleton | `reuse` | `art/pipeline/skeletons/humanoid.json` and a weapon bone, by the kit of the Humans |
| Clips | `adapt` | captured motion of `art/pipeline/mocap/` and the keys of Orc (T668) and Giant (T674, also left-handed), set for his size |

## State

- [x] 3D: `model/body` v003 (v001, v002 refused), `model/club` v001, `model/light` v001, one Tripo run
- [x] rig: `model/assembled` and `rig/body` v003 (v001: open right hand, belly folded through itself; v002: thumb of the club hand inside the wood)
- [x] animation: `walk`, `run`, `idle`, `attack`, `death` v001
- [ ] Unreal: `unreal/units/ogre.json`, test `Ogre.Blow`, row in `attack-rate.json`, audit without warnings in the worktree; open: pictures of a match, tests, import in the primary
- [x] voice: `voice/lines` v001  - [x] picture: `picture/card` v001
- [x] VFX: none. WBC2 shows no effect for his blow, he casts no spell
