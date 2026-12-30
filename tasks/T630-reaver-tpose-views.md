---
id: T630
title: T-pose, gear and views of the Reaver, Thrall, Rider, War Dog and Titan
status: done
implementer: claude
reviewer: owner
branch: claude/T630-reaver-tpose-views
depends_on: [T627]
area: [art]
scope: [content/art/barbarians/**, art/concepts/barbarians/**, tasks/T627-*, tasks/T630-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: Look at the T-pose, gear and views of the five units on their art pages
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

## Second round: weapon of the Reaver and the other four units

- Owner: "pode continuar pela tripo". The account has 1000 free pictures now; 15 used here, no credits.
- `concept/*` and `views/*` v001, all in review: Reaver `axe`; Thrall `body`; Rider `body`, `horse`, `spear`; War Dog `body`; Titan `body`,
  `horse`, `wing`, `spear`. Rider and horse are separate pieces and the wing is one too, as `art/pipeline/README.md` asks. No step is marked done.
- One 4K sheet for each piece, with approved views of ours as guide for pose and places (`guides.py`); `write_views.py` writes the prompts,
  `sheets.py` and `cut_others.py` cut them (they run in `~/Projects/warlords-media/barbarians-concepts/views/`).
- Drawn again: side of the axe (the blade stood across the shaft), spear of the Titan (head too wide), right side of the Rider's horse
  (its mane falls to the left only, so it cannot be a mirror; the first drawing had a lower neck, the second is an edit of the mirrored left).
- By script: arms of front and back have one length; the hand of the Titan's front lay over the next figure and was cut free; mirrored
  sides are War Dog, Titan's horse and the gear.
- Known: the helmet of the Titan stays on, his face is not drawn; the wing has no edge-on views; the reins are part of the Rider's horse.
- The history of the Tripo page is shared by all sessions: prompts start with `T630 <piece>` to find the own picture again.
- Owner, 2026-12-29 (chat): "[...] se sim pode ir para o 3D". Taken as approval of T-poses, gear and views; approved in the Hub by the agent. 3D in T635.
