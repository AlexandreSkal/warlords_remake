---
id: T377
title: Bring the Ballista into the Unreal game, a machine on wheels with a body of its own size
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T377-ballista-unreal
depends_on: [T316]
area: [art, gameplay]
scope: [unreal/units/ballista.json, unreal/scripts/**, unreal/WarlordsSpike/Source/**, unreal/NOTES.md, art/pipeline/tools/ue_unit_audit.py, content/art/**, content/mechanics/attack-rate.json, art/models/dwarves/ballista/**, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the Ballista in the game (model/assembled) in the Hub and approve it or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art steps `unreal` and `audit` of the Ballista.

## Acceptance checks

- [ ] In the match by `unreal/units/ballista.json`, with far versions and all clips, inside the standard
- [ ] Wheels turn as fast as it rolls; the bolt leaves on frame 32 of the shot
- [ ] Audit without a warning; `content/art/unreal-units.json` committed
- [ ] Machines do not stand inside each other or inside men; the selection ring shows
- [ ] Recruited by button and by key
- [ ] Imported and tested in the primary checkout
- [ ] Pictures and film of a real match in the Hub as review
