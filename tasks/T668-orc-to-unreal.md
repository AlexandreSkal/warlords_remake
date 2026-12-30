---
id: T668
title: Orc of the Orcs, from 3D to the Unreal game ("Do everything")
status: review
implementer: claude
reviewer: art-reviewer
branch: claude/T668-orc-to-unreal
depends_on: []
needs_owner_approval: true
waiting_on: owner
owner_action: approve light model, assembled, rig and clips of the Orc in the Hub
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
- [x] Light model: `model/light` v004 mended both points of v003 (2026-12-30, asked by the owner in the chat of T674); waits for the owner in the Hub
- [x] Rig and clips: made on v004, `kit/verify.py` passes; `rig/body` v002 and the five clips v001 wait for the owner
- [x] Unreal: imported, `Warlords.Game.Orc.Blow` passes, filmed in a match: `model/assembled` v003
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

Import into Unreal, pictures and film of a match, then the owner approves in the Hub.

The kit of the Humans got new options for this (`thumb_at`, `pit`, `own`, `ahead`; `ground`, `cut` and `straight` in `mocap.py`); the old units keep
their defaults: the clips of the Pikeman were made again and pass every check.

## Taken up again (owner, 2026-12-30)

Everything passed its checks and stands in review; no independent reviewer saw it, for the "Do everything" run had ended.
