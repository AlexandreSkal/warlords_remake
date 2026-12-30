---
id: T677
title: Wolfrider of the Orcs, from 3D to the Unreal game ("Do everything")
status: done
implementer: claude
reviewer: art-reviewer
branch: claude/T677-wolfrider-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/wolfrider/**, art/models/orcs/wolfrider/**, content/art/shared-parts.json, content/art/unit-standard.json, content/art/unreal-units.json, unreal/units/wolfrider.json, content/ui/pictures/**, content/voice/**, content/effects/**, tasks/T677-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

# T677: Wolfrider, do everything up to Unreal

Owner request of 2026-12-30 (Hub, "Do everything", part of "Do the whole race"): 3D, rig, animation, Unreal, voice, picture and
effects of `orcs/wolfrider`, approved by the agent `art-reviewer` in the place of the owner.

## Reuse check

| Part of the concept | Proposal | Starts from |
|---|---|---|
| Rider: body with cap, mantle, mail, chest strap, belt, boots | `adapt` in Blender, no credits | `orcs/orc model/body@v003` (approved): same face, cap, mantle, mail, strap, belt and boots. A little leaner; hem of the mail cut to an even ragged edge; the cloth on the right wrist becomes the brown leather band of the sheet |
| Wolf | `new`, one Tripo run from `views/wolf` | the only furred beast on paws is `barbarians/war-dog model/body@v001`, a hyena: short spotted red coat, blue spines on the back, small head, thin neck, closed-in jaw. The wolf is what identifies this unit: massive head, mane, shaggy coat, bushy tail. `shared-parts.json` too gives him a mesh of his own; bones and clips are what they share |
| Hide with fur as pad, girth, neck strap | `new`, Blender, no credits | made on the wolf's own back; other saddles have wood, stirrups and cloth |
| Curved broad sword, round guard | `adapt`, Blender, no credits | `orcs/orc model/sword@v002` and its `make_sword.py`: same steel, guard and grip; the blade narrower, without the notch, to the outline of the sheet |
| Round shield of planks with pale hide | `new`, Blender solid with the approved views as texture, no credits | the other round shields have bone points, metal or signs of their race |
| Skeleton of the rider, seat, clips | `adapt` | riding kit `art/models/humans/kit` (`ride.py`, `ride_clips.py`), skeleton `humanoid.json` |
| Skeleton of the wolf | `adapt` | the four legged bones of the riding kit; own gaits of a wolf, because a wolf is no horse |

## Progress

- [x] Reuse check (reviewer: pass)
- [x] High detail: `model/{body,wolf,sword,shield}` v001; `model/tack` v001 refused (fur like wood grain, a strap end through the hide), v002 and v003 approved
- [x] Light model: v001 refused with the tack, v002 and v003 approved; v004 (colours, see Unreal) approved
- [x] Rig: `rig/body` v001 refused (shield through his thigh, chest strap broke in the howl, fur through the hide), v002 approved with `model/assembled` v002
- [x] Animation: idle, walk, run, attack, idle-howl v002 approved. Death v001 refused (the dead wolf hovered), v002 refused (the loose sword went through his leg), v003 approved
- [x] Colours after the first refusal in the game: `model/light` v004, `rig/body` v004, idle, walk, run, attack, idle-howl v003 and death v004 approved (rig v003 refused, see v005)
- [ ] Unreal: imported, audit without warnings, `Warlords.Game.Wolfrider` passes; **the look in the match, `model/assembled` v007, waits for the owner**. Refused:
  v003 (the game took the navy fur of the wolf for cloth of the side), v005 (the wolf was right, but the join still had the old rider: cap and mantle hardly dyed),
  v006 (colours right; damage came 0.15 s after the cut, no row in the contact table of `attack-rate.json`). v007 mends that. Two new versions were refused, so it was not reviewed again and
  the step `unreal` is not marked
- [x] Voice: `voice/lines` v001 (reviewer: pass; no person heard it. "Good dog!" may be another text)
- [x] Picture: `picture/card` v001 (reviewer: pass), in the game
- [x] Effects: none to make. His blow is a plain cut, which needs no effect of its own; WBC2 shows only the skull of Disease over the enemy he struck, after an upgrade,
  the same for Zombie, Goblin and Wolfrider: a mark of the rule, not of this unit

One Tripo run (the wolf). The riding kit learned `tall`, `level`, `elbow`, `jaw`, `face`, `brush`, `guard`, `skin`, `clear`, `trunk` and `GAIT`, all off for the other riders.

## Reused and new

- Reused: body, sword method and tusks of the Orc, skeleton and riding kit of the Humans, four-legged bones of the horse.
- New: the wolf (Tripo), hide, girth and chest strap, shield, the gaits of a wolf. `shared-parts.json` offers his bones and gaits to the War Dog.

## For the owner

- Approve `model/assembled` v007 or write a note, then "Check in the game".
- Nobody heard the voice; the texts "Good dog!" and "Fetch!" are uncertain.
- The fur is a neutral grey: whatever is clearly blue is dyed. WBC2's wolf is blue-purple.
- Known, as with other riders: in a close fight the head of the wolf goes into the enemy's mount (both have the same radius).
- The base prompt of the Orcs is still a draft (`/races/orcs/reference`).
- All of `Warlords.Game` was not run again after the contact row; it was the only failure of the last whole run seen by the reviewer.

Approved by the owner in chat, 2026-12-30.
