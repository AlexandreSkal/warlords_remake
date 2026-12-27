---
id: T525
title: The Dragon breathes a real cone of fire
status: review
implementer: claude
reviewer: claude
branch: claude/T525-dragon-breath
depends_on: [T515]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, unreal/scripts/ue/fx_puff_*.ush, unreal/scripts/ue/make_effects.py, unreal/scripts/blender/*_flames.py, unreal/NOTES.md, content/effects/**, content/mechanics/missile-flight.json, content/mechanics-map/combat.json, content/art/dwarves/aadr/**, content/art/unreal-units.json, art/models/dwarves/aadr/animation/README.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v003 (VA03) of the Dragon in the Hub, the film first, and approve it in the game or leave a note
---

## Goal

The owner did not accept the attack of VA02 (Hub, 2026-12-27): "O ataque nao esta bom, ele é um spread de fogo como um dragao
cuspindo fogo de verdade" (corrected spelling). A cone of fire out of the mouth in place of a ball.

## Acceptance checks

- [x] A jet out of the mouth, that opens as wide as what it burns
- [x] It burns the group: the target in full, up to 8 others within 1.5 cells at 75%, as WBC2 (0x5362e0)
- [x] The fire of others (RuneLord) stays as it was
- [x] Audit without a warning
- [x] Pictures and a film of a match in the Hub, in review
- [x] Built and tested in the primary checkout
- [ ] Owner approves `model/assembled` v003; then mark `audit`

## Implementer report

- New missile kind `breath` (`missile-flight.json`, last column: how many burn around). The match knows when its front arrives.
- `UWarEffects::Pour` draws the cone, the roll over the ground, sparks and smoke; who is hit burns 1.6 s more.
- The flames are a simulation of burning gas in Blender, flattened to 64 pictures (`content/effects/flames.png`).
- The mouth was measured in the clip: 1.3 m in front and 2.4 m up (T515 had 1.0 and 3.0, by eye).
- Small flames on burning bodies use the new flames too.
- The unit itself (mesh, clips, far versions) was in the game already and was not imported again.
- Open, for the owner: it kills groups much faster than before; the balance was not changed. Its red is still paler than in the concept.
- "8 victims" of WBC2 is read as 8 beside the target; it could mean 8 in all.

## Validation results

The three new tests failed first (`Combat.Breath`, `Combat.Rules.Missile`, `Effects.Breath`) and pass now. 322 Hub tests.
In the primary checkout after the merge: built, 161 of 161 `Warlords.Game` tests, seen in a match. In the worktree 174 of 174 `Warlords`.
Seen in matches with `play_match.sh --steps`. Not looked at: against buildings and fliers, a flock of Dragons, the cost of many at once.

## Review

Self-review by Claude; no independent reviewer ran.
