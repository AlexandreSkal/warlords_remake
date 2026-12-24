---
id: T275
title: Levels of the computer's hero
status: done
implementer: claude
reviewer: codex
branch: claude/T275-computer-hero
depends_on: [T273]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit]
critics: [critic-gameplay]
max_attempts: 1
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: "implementa agora os níveis do herói do computador". The
player's hero grows from match to match (T273); that of the computer must keep up.

## Context

WBC2 makes the computer's hero for each skirmish (0x424e80). Level: the best
hero of the players or 3, up to 2 more or less; a third of it for a Squire, two
thirds for a Knight, all above; from 3 to 50. A class by chance, attributes of
that class, and skills with bonuses by level.

## Requirements

1. The hero of each computer side is made by these rules at the start.
2. All numbers in `content/mechanics/computer-hero.json`.
3. The player sees his level on the panel.

Out: race ability, magic and spells of that hero; the six computer levels.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] In the game, the computer's hero has his level.

## Implementer report

- `Game/Computer/WarComputerHero` chooses level, class, attributes and skills;
  `AWarGameMode::Found` gives the result to each computer side without a hero.
  Players are founded first, so his level follows theirs.
- Values in `content/mechanics/computer-hero.json`. `level-share` is 1, as from
  Lord up in WBC2, because the six computer levels do not exist yet.
- Least level 3 as in WBC2: against a level 1 player he is level 3 to 5.
- In WBC2 half of the Runemasters count as wizards; ours are all priests.
- WBC2 gives its computer a fixed Merchant price; ours pays by its hero's skill.
- Tests: `Computer.HeroLevel`, `HeroMade`, `HeroStart` failed with stubs first.
  All 97 `Warlords.Game` tests, 272 Hub tests and content validation pass.
  `play_match.sh --hands` and `check_hud.sh` pass. In `--watch` the log
  shows a level 5 Fighter and a level 3 Merchant.
- No match played by hand. No independent reviewer or critic ran.

## Review
