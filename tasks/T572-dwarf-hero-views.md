---
id: T572
title: Dwarf Hero T-pose, pieces and views
status: review
implementer: claude
reviewer: claude
branch: claude/T572-dwarf-hero-views
depends_on: [T567]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/concepts/dwarves/dwarf-hero/**, tasks/T572-dwarf-hero-views.md, tasks/T567-dwarf-hero-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept body, standard, hammer and head band with their views in the Hub, or ask for a change
---

## Goal

Owner request from the Hub Flow (2026-12-27): from `concept/character` v001 (VA02), the T-pose body without
gear, each piece alone and the four sides of each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body` in T-pose without gear; `standard`, `hammer` and `headband` alone; 2048 px, white.
- [x] Four sides of each in `views/`; `check_views.py` passes.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `gear` and `views`.

## Implementer report

- Body: Codex ImageGen with `draw_character.sh`, prompts `views/body-*-prompt.txt`, then `finish_views.py`. References:
  front from VA02's front and back plus the T-pose of the Dwarf Lord; back from the new front and VA02's back; left from
  both and the left side of the Dwarf Lord. The right side is the left one mirrored: nothing on him differs.
- Standard, hammer, head band: Blender solids `views/build_parts.py`, rendered by `render_parts.sh`, so their sides
  match by construction. They can be the high detail models of these pieces.
- The steel head band is a piece of its own, because the standard asks for headgear apart; the head under it is bare.
- The hammer stands upright here (VA02 shows it lying): the striking face is on the left of its front, the spike on the right.
- Ours, not seen in VA02: how deep hammer and yoke are, and the straps of the head band seen from the side.
- Known: from the side the point of the collar ends 2.5 cm lower and the fin on the shoulder 2 cm lower than from the front:
  the front decides. The cloth of the banner is calmer and the metal plainer than drawn.
- For the rig: the golden wings and fins lie over the raised arms, as on the Dwarf Lord; check them when the arms come down.
- Check: heights differ by 0.05 % at most; front and back of the body agree 96.4 %, of the pieces 99.7 % or more; the sash lies at one
  height within 0.3 %. The head band was laid on the bare head, from the front and the side, and made 1.6 cm less deep to fit.

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
