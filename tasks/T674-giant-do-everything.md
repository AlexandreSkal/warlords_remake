---
id: T674
title: Giant of the Orcs, from 3D to the Unreal game ("Do everything")
status: review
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
waiting_on: owner
owner_action: approve body, light model, assembled, rig, clips, dust and the card of the Giant in the Hub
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

- [x] Reuse check: passed by the reviewer
- [x] Voice: `voice/lines` v001 approved by the reviewer; no person heard it. Imported into Unreal in the primary checkout (11 lines, 2026-12-30)
- [x] Mace: `model/mace` v001 approved by the reviewer
- [x] Picture: `picture/card` v001 passed the reviewer (two drawings refused before: bones behind the horns, then too dark) and is in the game files, but it is
      not marked approved: the permission of the run was ended by mistake before `approve`. The owner approves it in the Hub; `content/ui/pictures/giant.png`
- [x] Body: v004 mended by script, in review. Before: `model/body` and `model/light` v001, v002 and v003 refused. v003 has six digits on each hand (not seen in the reviews before)
      and still a thorn and a lump on the back edge of each shoulder plate. Two new versions failed, so it waits for the owner. What
      to repair, and the recipe: `art/models/orcs/giant/README.md`, "Open". No new Tripo run is needed: `~/Projects/warlords-media/orcs/t674/raw/` has the model of Tripo (`dec.glb` is what `mend_body.py` reads)
- [x] Rig and clips: v002, on v004. Before, made on the refused light model, `kit/verify.py` passes; in the Hub to look at, not approved and not shown to a reviewer
- [x] Unreal: imported, tested and filmed, `model/assembled` v003. It had the line in `unit-standard.json`, import, audit, pictures of a match
- [x] Effects: his mace raises dust where it lands (`UWarEffects::Pound`, `blows` in `settings.json`). He "causes fear, does splash damage". Fear shows nothing in WBC2; the splash is a larger puff of dust. The dust burst of `stone` in
      `content/effects/library.json` fits: play it where the ball lands (frame 29 of `Attack`). No concept needed. It needs him in Unreal first

## Tools changed

- `hero-bodies/make_light.py`: options `head`, `bake`, `add`, `flat`, `skin`, `band`; without them nothing changes. Merged by hand with `more`,
  `near` and `hands` of T668, T669 and T673; the merged file gives the published light body of the Giant again, byte by byte.
- `art/pipeline/tools/captured.py`: a captured motion can be mirrored, for who fights with the left hand.
- `kit/verify.py`: limit of the head in a death from `neck` of the unit.

## Taken up again (owner, 2026-12-30)

Five fingers on each hand, both shoulder plates clean, no new Tripo run. The branch of this task also joined T668, T671, T673, T676, T680 and T702 for Unreal.
