---
id: T620
title: Test the images of Tripo Studio with the Barbarian
status: review
implementer: claude
reviewer: owner
branch: claude/T620-barbarian-tripo-image-test
depends_on: [T602]
area: [art]
scope: [content/art/barbarians/reference.json, tasks/T620-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the pictures of the Barbarian; read and approve the base prompt on /races/barbarians/reference
---

## Goal

Know if the image page of Tripo Studio (GPT Image 2.5) can draw concepts when Codex is at its limit, and see one
Barbarian as a proof. The pictures are a test: none is in the Hub.

## Decisions of the owner (chat, 2026-12-29)

- A Barbarian may be clearly muscular. The references are from a game of 2002: keep the design, not the limits of the time.
- The base prompt says "powerful and heavily muscled, like a warrior and hunter, with natural proportions" in place of
  "never a bodybuilder". It is still a draft: only the owner approves it.

## What was learned

Pictures and prompts: `~/Projects/warlords-media/tripo-test/barbarian/`.

- The MCP of Tripo has no text to image. It has views from one image and split, without credits.
- The page was driven in the browser of Orca, where the owner had signed in, one request at a time and asked for by the
  owner. Playwright did not work: Google refused the sign-in and Cloudflare asked for a check.
- The terms of Tripo forbid automated access to its pages. Do not build a queue or a schedule on the page.
- Free pictures are counted (`Free n/100`), one each, 4K the same as normal. A failed one was not counted.
- 4K comes as 4096 x 2336 and looks like an enlargement: the file name starts with `upscaled`.
- The editor ("Editar Imagem") changes one thing well, but gives back 1024 x 1024, square, whatever went in.
- A click on a proportion that is already chosen switches it off: read the state before sending.

## Implementer report

- `final-sheet.jpg`: three views from `prompt-final.txt`, with `b-edit1.png` and `v2-b.jpg` attached. Every part is there and on
  the right side of the body, also from behind; the shield is held by a strap and a grip.
- `final-battle.jpg`: from `prompt-battle.txt`, with the sheet and the approved battle of the Peasant attached. Camera, ground and
  scale fit. Wrong: three skeletons, not four; the man seen from behind has the blue on his left side; one dwarf has two axes;
  the spear heads look like iron, not stone.
- Quota after the work: 11 of 100 free pictures, credits unchanged (42).
- `reference.json`: one sentence of the base prompt. Its four proofs were drawn from the text before, and the note of the picture
  `wbc2-face-barbarian` still says "Not the swollen muscles": both are left for the owner.
- Tests: `race-reference.test.js` and `schema-reference-keys.test.js`, 12 pass. No independent reviewer ran.
