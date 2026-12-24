---
id: T209
title: Dwarf Lord poleaxe with a larger double blade
status: review
implementer: claude
reviewer: claude
branch: claude/T209-dwarf-lord-poleaxe
depends_on: [T204]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, art/models/dwarves/dwarf-lord/**, tasks/T209-dwarf-lord-poleaxe.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at the double-bladed poleaxe (views/poleaxe VA02) in the Hub and approve it or ask for changes
---

## Goal

Owner request from the Hub (2026-12-24): `views/poleaxe` from v001 with a
slightly larger blade, and the same larger blade on both sides.

## Acceptance checks

- [x] `views/poleaxe` v002: four sides, 2048 px, blade heights match.
- [x] Haft and butt cap are the same pixels as v001 in the front view.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves it; then mark step `views`.

## Implementer report

- Made by `art/models/dwarves/dwarf-lord/poleaxe_views.py` from the pictures of
  v001, not by an image generator: blade 1.22 times larger, mirrored over the
  spike, which is gone.
- Both blades carry the same nicks and scratches, mirrored.
- `concept/poleaxe` v001 and `concept/character` v002 still show one blade and
  the spike; the request was only for the views. Use the views for Tripo.

## Review

Self-review by Claude; no independent reviewer ran.
