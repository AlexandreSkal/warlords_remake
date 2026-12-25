---
id: T373
title: Three options of the Dwarf Citadel in the Original (WBC2) style
status: review
implementer: claude
reviewer: claude
branch: claude/T373-citadel-wbc2-options
depends_on: [T233, T362, T369]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/concepts/dwarves/citadel-wbc2/**, art/concepts/dwarves/armory/solid/field.py, tasks/T373-citadel-wbc2-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Citadel, Original (WBC2), in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Dwarf Citadel (BKD0) with
the fixed roles of T233, all in the building style `wbc2` (clay), so that it looks like one base
with the Armory and the Tower. Level 1 only; levels 2 to 5 must be able to follow on the same plot.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part and the five levels; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Barro e Anel Azul | pass; all 26 parts there |
| `option-b` | VB01 | Nosso estilo: Família do Arsenal | pass |
| `option-c` | VC01 | Moderna: Taipa e Vigas | pass |

- **Rendered, not drawn.** Codex refused pictures (429, until 2026-12-25 19:05), and Antigravity is
  out until 2026-12-31 (T362). As with the Armory, the options are Blender solids in the same
  materials: `art/concepts/dwarves/citadel-wbc2/solid/` (`render_all.sh`). `make_option.sh` can draw
  them later; its prompts have not been tried.
- Recommended: B. It has the shape of the original and the walls, copper and blue door of the
  approved Armory, so the base looks like one.
- B changed: deep clay layers, copper frames, blue blocks round the door, riveted roof ring with
  clamps, thicker iron and larger banners to read from above, anvil instead of the hammer.
- C changed: sides that sweep out, lifts of clay with oak beam ends, sixteen ball posts on the ring,
  dome over a vent, copper hood and double portal, sills of oak, higher banners, paved path.
- Style against role: the style wants blue only on the door frame and bands. In A the door frame
  stays pale, as in WBC2, and the great windows have pale frames, not copper; B and C follow the
  style. The banners are blue in all three, as in the original.
- Size: 16 m wide, 7.6 m high (C 8.2 m), inside the 8 x 8 cells of the balance. Lower than the
  Armory (12 m), as in WBC2 at level 1.
- Levels 2 to 5 fit the plot (`scale/guide-level-5.png`), with the back towers closer to the wings
  than in the sprite. Front towers take the place of the iron rings.
- `armory/solid/field.py` got parameters for the size of the muddy ground; its defaults are the old values.
- The back is a guess: WBC2 does not show it.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
