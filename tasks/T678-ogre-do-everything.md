---
id: T678
title: Ogre of the Orcs, from the approved views to the Unreal game ("Do everything")
status: review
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
- [x] Unreal: `unreal/units/ogre.json`, test `Ogre.Blow`, row in `attack-rate.json`, audit without warnings, `model/assembled` v005 in a real match
  (v004: dead on rising ground his arm and club sank into it); built, imported and tested in the primary
- [x] voice: `voice/lines` v001  - [x] picture: `picture/card` v001
- [x] VFX: none. WBC2 shows no effect for his blow, he casts no spell

## Implementer report

- Refused by the reviewer and made again: `model/body` v001 and v002 (forehead), `model/assembled` and `rig/body` v001 (open right hand, belly folding
  through itself) and v002 (thumb of the club hand inside the wood). Everything else passed at the first look.
- The kit of the Humans gained `under` (thumb below an empty fist) and `round` (a short thumb bent round the piece) in `join.py`; `make_light.py` of the hero
  bodies gained `blue=keep`. Both do nothing for units that do not ask for them.
- A fallen body now lies along the ground under it: optional `lies` in `unreal/units/<unit>.json`, by the code that leans machines (`Lean` in
  `RTSUnitRenderer.cpp`), test first in `Warlords.RTSUnits.Rest`. Only the Ogre has it so far.
- Tests in the worktree: RTSUnits, Ogre, Orcs (with `Orcs.Screen`, every unit by key and by button), Goblin, Barbarians, Humans, Voice, Sound, Combat, Battle,
  Base, Economy, Buildings, Hero, Vision, Record and Start passed. `Wolfrider.Blow` failed: `attack-rate.json` had no row of the Wolfrider then (T677).
  In the primary after the merge: RTSUnits (8) and Ogre, Orcs, Goblin, Wolfrider, Combat, Battle, Base (65) passed. Computer and Hud too, without `Hud.Screen.Upgrade`
  (over 20 GB, not run); `Computer.Match` failed once on a socket error of the engine and passed alone.
- Remarks left: skin close to the team blue in the light of the match; the edge of cloth and hide is smeared on the raised left shoulder; the tip of the front flap sticks out in the blow; stiff front corner of the hem;
  the jog takes about four steps a second; the right foot glides 4 cm at the end of the blow; brow and cheeks smoother than the arms.
- New: body (one Tripo run), club (Blender), card, voice, keys of the clips. Reused: skeleton, captures, kit of the Humans, the start of the Giant's measures.
- Waits for the owner: base prompt of the Orcs, voice heard by nobody (`AOJXSelect1` may be misheard), step `audit`.

## Review

`art-reviewer`, a new one for each result; its reasons are in `content/art/orcs/ogre/art.json`.
`model/assembled` v004 was refused in the match (arm and club sunk into rising ground), v005 passed.

- [ ] owner: step `audit`, "Check in the game"
