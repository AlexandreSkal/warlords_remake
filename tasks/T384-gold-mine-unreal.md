---
id: T384
title: Gold Mine, level 1, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T384-gold-mine-unreal
depends_on: [T347, T359, T381]
area: [art, gameplay]
scope: [unreal/**, art/models/common/gold-mine/**, content/art/common/gold-mine/**, tasks/T384-gold-mine-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled of the Gold Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/gold-mine`, level 1 only. The mine stands in the
match in place of the plain shapes, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Acceptance checks

- [x] `Economy.Model` failed for the Gold Mine before the import and passes after it; all `Warlords` tests pass.
- [x] Three versions by distance, inside the limits of `building-standard.json`; simple shapes to walk round.
- [x] The return follows the approved one; units walk round the mine; a razed one comes back in a match.
- [x] The Ore Mine, made again with the changed scripts, looks as before.
- [x] In the Hub as review. The step is not marked.

## Implementer report

- `BP_GoldMine`: 12,451 / 6,225 / 2,242 triangles by distance, 2 materials, 4 simple shapes; 8.8 x 7.0 x 7.4 m.
- A mine is worn by `AWarMineSite` (T381), not by `WarBuildingLook::ClassOf`: it has no sheet in `content/balance/`.
- Loose stones swell and shrink. One column for each corner of them would make the table 8,196 wide; their size is now
  the length of their turn, so 1,968 columns are enough. Against `coming_back.py` at 16 moments: at rest at most 0.3 cm
  off, in flight at most 14 cm (99 % within 3.5 cm); at three moments up to 12 corners show a moment early or late.
- `middle` in `unreal.json` puts heap, cart and tower inside the 10 m plot.
- Imported and tested in the primary checkout too: 153 `Warlords.Game` tests pass.
- `Vision.Memory` looked for the plain flag of a gold mine; it now accepts the colour of a mine with a model.
- `L_Match` and `L_Westeros` have gold mines of levels 2 and 3 only: the pictures are of one put beside the first start with `warlords.Mine gold 1`.

Seen, not changed: the shoes of the frames are dark in the shadow; the cart tells the owner best. A dry mine looks like
a full one. Levels 2 and 3 wear this model, 1.2 times as large. No dust when it falls.

## Review

No independent reviewer ran.
