---
id: T593
title: The Dwarf Hero in the Unreal game with his own body
status: review
implementer: claude
reviewer: claude
branch: claude/T593-dwarf-hero-unreal
depends_on: [T588]
area: [art, gameplay]
scope: [unreal/units/dwarf-hero.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarStandIn.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/SWarScreen.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Tests/WarGameBaseTest.cpp, content/art/**, content/mechanics/attack-rate.json, art/models/dwarves/dwarf-hero/animation/README.md, art/models/dwarves/dwarf-lord/animation/README.md, tasks/T593-dwarf-hero-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Dwarf Hero in the Hub and accept it or say what to change
---

## Goal

Owner, in chat (2026-12-27): all clips accepted, take the hero to Unreal. Art step `unreal`, and the pictures for `audit`.
Out of scope: a painting for his card, spells, looking around, voice.

## Acceptance checks

- [x] `BP_DwarfHeroUnit` inside the standard: 5,978 triangles, 518 points far away (limit 600), four versions, 31 bones, one material
- [x] The hero of a match has this body, and no longer that of the Dwarf Lord
- [x] Run 434 cm/s plays at 0.97 for his 421 (limits 0.75 to 1.5)
- [x] The hammer lands on frame 24 of 43
- [x] Selected by a click, ordered by clicks to run and to attack, in a match; he dies and both pieces fall beside him
- [x] Sash and banner take the colour of the player (blue and red seen)
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v002

## Implementer report

- `WarStandIn.cpp` had the one alias left, dwarf-hero to dwarf-lord; it is gone. The file of a unit is its type.
- The shadow of the standard is whole: `top` 250 in his file.
- The card of the hero still shows the picture of the old plate, a Dwarf with a helmet. It does not look like him.
- In a group he goes at the pace of the slowest: beside siege, the Runelord (286 cm/s) or Berserkers (250) his Run plays at 0.66 and 0.58,
  under the 0.75 of the standard, so he runs in slow motion there. Worked out from the speeds, not seen. A jog of about 270 cm/s would close it.
- Not looked at: the slow Walk in a match, the versions far away one by one, narrow ways between buildings, `L_Westeros`.

## Validation results

The body and the frame of the hit failed first, then passed. In the worktree all 210 `Warlords.Game` and 345 of 345 Hub tests pass.

In the primary checkout after the merge: built, all 216 `Warlords.Game` and 346 of 346 Hub tests pass.

## Review

Self-review by Claude; no independent reviewer ran.
