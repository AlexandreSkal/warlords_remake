---
id: T605
title: High detail walls with their real shapes and materials
status: review
implementer: claude
reviewer: claude
branch: claude/T605-walls-high-textured
depends_on: [T592]
area: [art]
scope: [content/art/common/walls/**, art/models/common/walls/**, PROGRESS.md, tasks/T605-walls-high-textured.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body VB02 of the Walls and Gate in the Hub and approve it or ask for another
---

## Goal

Owner, 2026-12-28, on `model/body` v001: "nao sei se foi algum bug mas esse ta bem diferente do light, ta meio feio os blocos so
confere". A new version of `model/body`, nothing else.

## Context

It was a fault of `make_high.py`, twice. It copied the mesh of each stone without its modifiers, so worn corners and uneven faces were
lost; and it gave each material one plain colour, which came out white, red and gold in the Hub. The picture beside the
model, the light model and the game were made another way and were right.

## Requirements

1. The model in the Hub has the shapes and the materials that the light model was taken from.
2. Light model, stages, animation and the game stay as they are.

## Acceptance checks

- [x] v001, v002 and the light model side by side in the viewer of the Hub: same shapes, stones and colours in the last two.
- [x] From behind, from above and from the end: no holes where hidden faces were left out.
- [x] `art-cli.js validate`.

## Implementer report

- `make_high.py` keeps the modifiers (one subdivision in place of two), leaves out faces nobody sees and bakes the materials onto the
  shapes, at the same places as `make_light.py`.
- Stone 608,930 triangles, wood 604,288, one 4096 px picture set each, 15 and 16 MB.
- An art script: no automated test, checked by pictures.

## Review

Own review only; no independent critic ran.
