---
id: T564
title: A price never runs over the edge of its card
status: review
implementer: claude
reviewer: codex
branch: claude/T564-card-price-fit
depends_on: [T553]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27): correct the price that runs over the edge of a card. Seen on Income (I) and Siegecraft.

## Requirements

1. The whole price is inside the card, at the same size of letters.
2. A price that fits stays in one row.

## Acceptance checks

- [x] `Hud.Words` and `Hud.Cards` fail without the rule (also for the Lord, RuneLord and Titan) and pass with it.
- [x] Seen in a match: Citadel of level 4 and 5, Trading Post, College.

## Implementer report

- `WarHud::PriceRow` puts prices in one row, or two and two when one row is wider than the card. Making them smaller was not
  enough: the four of the Titan would have been at half size.
- The width is worked out from the digits, not measured. The test covers what the Dwarf buildings sell; a price of five digits
  is not foreseen.
- Behind two rows the dark part of the card is higher, so that the name stays readable.

## Review

No independent critic ran.
