---
id: T630
title: T-pose and four views of the Reaver
status: review
implementer: claude
reviewer: owner
branch: claude/T630-reaver-tpose-views
depends_on: [T627]
area: [art]
scope: [content/art/barbarians/reaver/**, art/concepts/barbarians/reaver/**, tasks/T627-*, tasks/T630-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the T-pose and the four views of the Reaver on its art page
---

## Goal

Owner, 2026-12-29 (chat): the bigger axe of the Reaver is accepted; now the T-pose and the views.

## Implementer report

- `concept/body` and `views/body` v001, in review; the steps `gear` and `views` are not marked done. The weapon alone is not drawn yet.
- One free picture was left (100 of 100 used now), so the four views were asked for in one 4K sheet, with the approved views of the
  Barbarian as guide of pose and layout: `views-prompt.txt`. This works and costs one picture instead of four.
- `cut_views.py` (runs in `~/Projects/warlords-media/barbarians-concepts/views/`) cuts the sheet and repairs three things: the left
  profile had its arm hanging, so it is the right one mirrored with the three blue strokes painted on; the arms of front and back had
  different lengths and now have the same reach; the eyes of the front looked like dark glasses and come from the approved sheet.
- Known: the hem and belt ends are the same on both sides, as the left is a mirror; the approved sheet shows two to three strokes on the
  arm, the views three.
- Checks: every view looked at, face, shoulder and hands enlarged; `art-cli.js validate`; the art tests of the Hub. No independent reviewer ran.
