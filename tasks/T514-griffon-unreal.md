---
id: T514
title: The Griffon in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T514-griffon-unreal
depends_on: [T509, T378]
area: [art, gameplay]
scope: [unreal/units/griffon.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**/*Test.cpp, content/art/**, content/mechanics/attack-rate.json, content/mechanics-map/production.json, art/models/dwarves/aari/animation/README.md, tasks/T509-griffon-animation.md, tasks/T514-griffon-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Griffon in the Hub and approve it in the game, or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step `unreal` of the Griffon, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_GriffonUnit` inside the standard: 5,988 / 2,694 / 1,076 / 268 triangles, 403 points far away (limit 600), 32 bones, one material
- [x] Run flies 570 cm/s, 571 in the match; Walk 380 for when it is slowed
- [x] The blow lands on frame 17 of 32
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Trained by button and by key, at an Eyrie of level 2
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [x] Pictures and a film of a match in the Hub, in review
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- Body for clicks: a circle of 95 cm, 3.6 m high, because its clips lift it 2 m. `top` 470 keeps the shadow when it falls.
- `Base.Orders` used the Griffon as "a unit without a model" and failed once it had one: in that empty test world the engine
  walks a real unit, which starts slower. It uses the Knight now, of the same speed. In a match our own movement walks it.
- As the Eagle: flying is not a rule yet, it goes round what a walker does.

## Validation results

The contact frame failed first and passes now. The new lines for training passed at once: the button and key existed.
In the worktree: all `Warlords` tests in four engines but `Hud.Screen.Upgrade` (memory, T444). Four failed: three on a
cache file that two engines wrote at a time, passed alone; `Base.Orders`, corrected as above.

In the primary checkout after the merge: built, 170 of 170, the audit finds the same units, trained by a click on its card in a match.

In matches: trained by G, selected, ordered by clicks to fly and to attack a Berserker; fought a red Griffon in the air and
fell; both colours of side; shadow and life bar. Not looked at: Walk, a flock, `L_Westeros`.

## Review

Self-review by Claude; no independent reviewer ran.
