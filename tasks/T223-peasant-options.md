---
id: T223
title: Three Human Peasant options and a proposed look for Humans
status: review
implementer: claude
reviewer: claude
branch: claude/T223-peasant-options
depends_on: [T159]
area: [art]
scope: [content/art/humans/peasant/**, tasks/T223-peasant-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Human Peasant (WBC2 AHBX) for the owner to pick one. Humans have no style
yet: propose their look; `style.json` comes from the approved unit.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows a Dwarf Infantry and skeletons to compare size.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the WBC2 sheet, the Dwarf
  Infantry (style and size) and a Smith building scene (camera) as references.
- A, Mão da Aldeia (VA01): closest to WBC2. B, Homem do Campo (VB01): straw
  hat, blue shawl, pitchfork. C, Carregador (VC01): basket, blue coat, pickaxe.
- Opinion: B. Hat and shawl read best from the game camera.
- For the final concept: A more blue from above (shoulder cloth); B smaller
  clogs, thicker prongs, hat a little narrower; C lower basket, and decide
  whether he drops it to fight.
- The step `options` is not marked: the owner has not picked yet.

### Proposed look for Humans (becomes `style.json` with the approved unit)

- Settled farmers of a poor kingdom. 1.70 m, about 7.5 heads tall, lean, long
  legs, ordinary shoulders; trimmed or shaved, sunburnt, tired face.
- Village materials: raw linen, hemp, wool, pale tan leather, ash wood, wicker,
  straw; little iron. Lighter and warmer than the dark, iron Dwarves.
- Straw #C2A565, raw linen #B8AB90, ochre #8A6A3C, tan leather #8B6442, dark
  wool #3B3630; team colour #2F5FA8 on one large cloth.
- Buildings in the pictures: timber frame, wattle, stone footing, thatch. Only
  a backdrop, not a decision.

## Review

Self-review by Claude; no independent reviewer ran.
