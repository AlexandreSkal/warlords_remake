---
id: T082
title: Convert mines with a hero and staff them with Peasants
status: in-progress
implementer: codex       # started by Claude, handed over 2026-12-15
reviewer: codex
branch: claude/T082-mines-hero
depends_on: [T080]
area: [simulation, gameplay, data]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Replace hand gathering with the WBC2 mine economy: a hero converts mines,
owned mines pay by themselves, and Peasants placed inside raise the income.

## Context

Owner request, 2026-12-15: up to eight builders per mine, mine levels 1 to 3
where 3 pays most, the four resources always near the base, and every other
mine found by exploring. Numbers come from T081.
That task is not merged and does not block this one: read its notes with
`git show origin/claude/T081-play-wbc2:reverse-engineering/notes/gameplay.md`.

Owner, 2026-12-16, after playing `main`: this task goes first. The Hero must be
able to convert. Capturing resource points within a radius is a common RTS
mechanic, written here in our own code; the WBC2 numbers are a starting
baseline to be tuned for Warlords (see Rules in `AGENTS.md`). Converting gives its side the mines within its conversion radius,
and the main base must have the same ability (requirement 3).

## Requirements

1. Mines have a kind, level, stock, owner and up to eight Peasants inside.
2. Income per second by level: 0.5, 1 and 2. Each Peasant adds 0.25 (measured in T081).
3. Each side starts with a Hero. Converting takes time, stops on a new order and
   takes every mine within reach that the side knows. The Palace also converts,
   more slowly, so losing the Hero does not end the economy.
4. A Peasant that enters a mine stays there. It dies if the enemy converts it.
5. The four base mines are level 2. The others start hidden, up to level 3.
6. Red plays by the same rules, within what it has explored.

## Acceptance checks

- [ ] Simulation tests that failed first for each rule.
- [ ] Convert works by button and by key in game/economy_test.gd.
- [ ] `game/verify.sh` passes and the result is checked on screen.

## Implementer report

Handoff, 2026-12-15. Continue on the existing branch and worktree. The branch is
rebased on T083 (51fc7f6) but **unfinished: six game files still hold conflict
markers**, so the desktop project does not load yet.

Done in `simulation/`: leveled mines, owners, eight places, conversion by Hero
and Palace, red's `manage_mines()`, `Role::Hero`, and 300 of each resource for
both sides (`enemy_resources` replaces `enemy_gold` in the scene). All suites
pass except the two below. Mine income is added in `World::harvest()`, with
the rate in `Deposit::rate()`.

Left, in order:

1. Resolve the markers. HEAD is T083, the other side is T082; both are needed:
   - `game/economy.gd`: keep T083's palette and recruits. Add `convert_button`,
     and disable it, recruits and upgrades while `converting(id)`. Show
     `dock.actions` when a Hero is selected (`claimer != 0`).
   - `game/economy_test.gd`: keep T083's flow. Add the neutral mine, Convert
     (V, by button and key), Peasant in a mine and Palace conversion blocks.
     Drop the Shrine and the old tier code.
   - `game/fog_test.gd`: T082 side. `game/groups_test.gd`: HEAD side.
   - `game/match_test.gd`: `recruit(7,"Peasant")`, and adapt to point 2.
   - `game/visuals/models.gd`: keep both. The Hero needs its own branch; check
     it against `equip()` in `game/visuals/humans.gd`.
2. `fixture_test.cpp:17` expects an idle blue side to lose by tick 4000. With
   reference prices it loses at about 4770. Decide between a later limit and a
   stronger first attack; `match_test.gd` has the same expectation.
3. `human_base_test.cpp:238` expects red at Palace 5 with six kinds of unit by
   tick 24000. Red has no Hero there, so see what its income reaches.
4. Other tests still assume the old 80/30/20/20 stock: `economy_test.gd`,
   `groups_test.gd`, `waypoints_test.gd` (they replace strings in the scene) and
   `enemy_gold` in `economy_test.gd`.
5. `World::advance_units()` has a fix for two units that dodge each other
   forever. Its new case in `navigation_test.cpp` passes, but was never seen
   failing without the fix. Confirm that it does.
6. Run `game/verify.sh`, look at it on screen, update `game/README.md` and
   `simulation/README.md` (they still describe hand gathering), review, merge,
   update `PROGRESS.md`, push.

Choices to keep or question: a Hero converts in 10 s (33 s in WBC2) and the
Palace in 20 s, matching the compressed clock. Not included: attacking or razing
mines, and the stock cap. `mine_test.cpp` was written in bulk before the code,
not one slice at a time.

## Review
