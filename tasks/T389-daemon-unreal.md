---
id: T389
title: The Daemon in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T389-daemon-unreal
depends_on: [T332, T378]
area: [art, gameplay]
scope: [unreal/units/daemon.json, unreal/scripts/ue/import_light_unit.py, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, content/art/**, content/mechanics/attack-rate.json, content/mechanics-map/neutral.json, art/models/daemons/daemon/animation/**, tasks/T389-daemon-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 of the Daemon in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the Daemon, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_DaemonUnit` inside the standard: 5,989 triangles, 35 bones, four versions, the last of 387 points
- [x] Audit without warnings; Run plays at 0.85 of its speed
- [x] Selected with a click and ordered with a click in a match; the blow lands on frame 28 of 56
- [x] Pictures and a film of a match in the Hub, in review
- [ ] Owner approves it

## Notes

- Its clips are those approved (`animation/*` v002), made again with `build.sh` from `rig/body` v002; `clips.json` in git
  was still that of T313.
- New key `top` in the unit's file: its wings beat up to 5.6 m, over the capsule (4 m), and the bounds must hold them.
- The blue of wings and loincloth takes the colour of the side.
- No building trains it: in WBC2 it comes from the Infernal Temple, a summon or a quest, and none is built. So there is
  no button or key to test yet; the match puts it there with `War.Hud bring`.
- Its attack clip takes 2.3 s; at Speed 12 a blow takes 0.95 s (`blow-seconds`), so the whip plays 2.4 times as fast.
- Not here: flying as a rule, Imps, double damage to the good.

## Review

Self-review by Claude; no independent reviewer ran.

## Validation results

After the merge, in the primary checkout: imported, audit of 10 units, `Warlords.Game` 153 of 153, a Daemon selected by a
click in `L_Match`, another one fights, dies and lies still on the ground. 321 Hub tests. Not looked at: `L_Westeros`,
frame times with many Daemons.
