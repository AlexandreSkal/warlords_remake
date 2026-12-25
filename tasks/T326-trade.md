---
id: T326
title: Trade one resource for another
status: review
implementer: claude
reviewer: codex
branch: claude/T326-trade
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Economy/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, content/mechanics/**, content/mechanics-map/economy.json]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The player and the computer turn spare crystal and stone into what they lack.

## Context

Card `economy/trade`: a trading building changes any amount of one resource
into another at 50%, 66% with the hero's Trading ability. In WBC2 Dwarves need
no Trade research at the Trading Post (program 0x4c98f0); other races do
(T248, 45).

## Requirements

1. Command `trade` (server side, checked): own finished Trading Post, from, to,
   amount; rate and the race rule in a `content/mechanics` file. Never above the
   stock limit: say what happens to the rest and do not lose it silently.
2. The Trading Post panel lets the player choose both resources and an amount,
   by click and by key, and shows what comes out.
3. As the research does nothing for Dwarves, do not offer it to them for 500 of
   everything. Keep it in the data.
4. The computer builds a Trading Post when it pays, and trades what piles up;
   never what it is saving for. The hero's ability: a hook, if abilities are missing.
5. The match record (T279) notes trades.

## Acceptance checks

- [x] Tests of the rule, the panel (click and key) and the computer failed before and pass after.
- [x] Matches of two computers with the same seeds before and after: ended, length, spare stock.

## Implementer report

Built: `Economy/WarTrade` (command `trade`, values in
`content/mechanics/trade.json`), the trade window of the Trading Post (T or its
button; give Q W E R, for A S D F, amount Z X C V B N, T trades), the
computer's trading (`UWarComputer::Trade`), `traded` in the match record, and
trade steps in `check_hud.sh`.

Failed before (tests first):

- `Economy.Trade.Rule` and `Race`, `Record.Trade`: "Nobody knows how to trade".
- `Computer.Trade`, `TradeSaves`, `TradingPost`: stock left lying, no post.
- `Economy.Trade.Ability` (50 instead of 66), `Hud.Screen.Trade` (T opened
  nothing), `Hud.Cards` (counted the needless research).

Pass after: all of `Warlords.Game`, 137 tests, 0 failed. After it only the check
tool `WarHudDemo.cpp` changed; `Warlords.Game.Hud` and `check_hud.sh` passed
again (true clicks and keys, stocks compared before and after, pictures looked
at). Content validation: 0 errors. Hub tests of the mechanics map and matches: 28 pass.

Matches, two computers, seeds 1-12, batches `T326-before` (0030f22b) and
`T326-after1` (2388202f; the computer's code has not changed since). "Spare" is
the mean of crystal + stone in stock over the match and both sides.

| Seed | Length before / after (s) | Winner | Spare before / after | Trades after, side 1 / 2 |
|---|---|---|---|---|
| 1 | 1704 / 1384 | 2 / 1 | 2552 / 1168 | 24 / 24 |
| 2 | 2467 / 3267 | 2 / 2 | 3104 / 1685 | 70 / 48 |
| 3 | 1545 / 2059 | 1 / 1 | 2614 / 1834 | 32 / 10 |
| 4 | 1012 / 958 | 1 / 1 | 2053 / 1836 | 0 / 8 |
| 5 | 2892 / 2315 | 2 / 1 | 3426 / 1901 | 43 / 22 |
| 6 | 2411 / 1626 | 1 / 1 | 3197 / 1646 | 40 / 10 |
| 7 | 1904 / 1338 | 2 / 2 | 2979 / 1040 | 37 / 31 |
| 8 | 2759 / 3281 | 2 / 2 | 3334 / 1792 | 93 / 108 |
| 9 | 3516 / 1362 | 1 / 1 | 3666 / 1601 | 26 / 5 |
| 10 | 2783 / 1046 | 2 / 2 | 3428 / 1130 | 12 / 16 |
| 11 | 1846 / 1335 | 2 / 2 | 2749 / 1745 | 22 / 0 |
| 12 | 1704 / 1453 | 1 / 1 | 2712 / 1124 | 17 / 21 |

All 24 ended. Median length 2157 s before, 1418 s after; seeds 2, 3 and 8 grew
longer. Spare 2984 before, 1542 after. Not better: soldiers made per side in 10
minutes went from 45.4 to 42.8, and gold and metal are still what runs out. At
15 minutes a side had 10.0 soldiers before and 11.0 after. In seeds 4 and 11 one
side built no post. Twelve seeds are few: the shorter matches may be partly chance.

Choices made (the owner may change them):

- A trade is cut to the stock and to the room under the limit, and the window
  says so before; units too few to give one stay in the stock.
- The amounts are those of WBC2 (50 to 500); the command takes any amount.
- A post trades while it researches. The window stays open and remembers the
  last choice; the same resource on both sides swaps them.
- The hero's 66% is the hook `UWarTrade::HasAbility`, for a living hero only.
  Nothing sets it yet.
- The computer keeps 300, trades from 100 up and wants a post from 300 to spare:
  guesses, in `trade.json` because `computer-player.json` is at the schema's
  limit of 20 parameters. Every level trades.

Outside the scope list: `WarTypes.h` (`FWarCommand::For`), `Record/`,
`content/ui/art/icon_trade.png` (copy of the Godot icon), `check_hud.py`,
`Game/README.md`, and notes in `match.json` and `production.json` that had
become false.

Open: only Dwarves exist, so the rule for other races is tested with invented
data only; trading over a network was not tried; the Hub's match page does not
show the trades of a record yet. No independent reviewer ran.

## Review
