---
id: T377
title: Bring the Ballista into the Unreal game, a machine on wheels with a body of its own size
status: review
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

- [x] In the match by `unreal/units/ballista.json`, with far versions and all clips, inside the standard
- [x] Wheels turn as fast as it rolls; the bolt leaves on frame 32 of the shot
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Machines do not stand inside each other or inside men; the selection ring shows
- [x] Recruited by button and by key
- [x] Imported and tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- 5,903 / 2,655 / 1,062 / 236 triangles, 546 points far away, 16 bones, one material. Audit clean.
- Speed 3 is 286 cm/s in the match: it plays Run (298) at 0.96. Walk (149) is for when it is slowed.
- New for machines: `wheel` and `capsule` in the unit's file. Its body is a circle of 95 cm; the
  machine is 2.7 m long, so nose and tail can still touch a neighbour.
- `WarFormation::Block` gives wide bodies more room; before, two Ballistas sent together would have
  stood 60 cm inside each other. Groups of men stand as before.
- `play_match.sh --steps` films a match by a file of true clicks and keys.
- Not solved: the nav mesh does not know wide bodies, so a machine takes lanes only a man fits
  through; units sent to one rally point crowd around it (as before). No cloud of dust and
  splinters for a broken machine. `check_smooth.py` still needs a pelvis.

## Validation results

Three tests failed first (formation, ring, contact frame), then all 163 of `Warlords` passed on the
merged branch. In the primary checkout: imported,
audit the same, 151 of 151 of `Warlords.Game`. One match of two computers (seed 3) ended after 2112 s;
they made 16 Ballistas, which killed 29. Hub: 67 tests of art and unit standard. Looked at in the film: wheels, shot, reload, wreck.

## Review

Self-review by Claude; no independent reviewer ran.
