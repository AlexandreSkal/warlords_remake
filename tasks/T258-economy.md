---
id: T258
title: Mines, workers and conversion in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T258-economy
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Economy/**, content/mechanics/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The economy of a match.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Mines by level pay their side, fuller with workers, until dry; then the
   residual rate. The stock limit holds.
2. Conversion by heroes, generals and the Citadel, as T248, 19 and the cards.
3. Razing: reward, loss of stock, ruin, return as neutral; a dry mine is gone.
4. A plain model for each mine: level, resource and owner can be told apart.

## Acceptance checks

- [x] Automation tests written first, one behaviour at a time, all green.
- [x] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

`UWarEconomy` (Game/Economy/): mines, workers, razing, conversion. Values in
`content/mechanics/mine.json` (new), `mine-worker.json`, `conversion.json`.

- Tests `Warlords.Game.Economy.*`, written before the code: Income, StockLimit,
  Workers, Raze, Convert, ConvertStops, ConvertBuildings, ConvertCitadel, Look,
  Way (a real nav mesh in a test world). The mines were also looked at in a
  rendered picture; the first version did not show the owner well enough.
- The nav mesh is now made again during a match (`RuntimeGeneration=Dynamic`).
  Maps saved before keep their own setting until their nav mesh is built again;
  not tried on a real map.
- Not tried over a network: only that the properties are marked as replicated.

For the reviewer and the owner:

- Generals follow the cards: 45 s, less 1 s per point above 10 of the living
  hero's Conversion skill (44 s with the level 1 Dwarf hero).
- The stock limit and the two places of a Smith are built as recommended; the
  owner has not answered those questions yet, so their cards stay `open`.
- Guessed: a dry mine takes no more workers; the raze reward stops at the stock
  limit; the mine sizes (10, 12 and 12 m across, round).
- Missing: armour of mines, garrisons stopping a conversion, skills of a hero
  that grows, the Phoenix, temples.

## Review
