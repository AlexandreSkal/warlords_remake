---
id: T082
title: Convert mines with a hero and staff them with Peasants
status: done
implementer: codex       # review 3 finding fixed by Claude, 2026-12-16 (owner request)
reviewer: codex
branch: claude/T082-mines-hero
depends_on: [T080]
area: [simulation, gameplay, data]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 4
attempts: 4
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

- [x] Simulation tests that failed first for each rule.
- [x] Convert works by button and by key in game/economy_test.gd.
- [x] `game/verify.sh` passes and the result is checked on screen.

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

### Codex continuation, 2026-12-16

Resolved the six game conflicts above, preserved the Human palette and
recruitment, and updated game/waypoints_test.gd and both READMEs.
Verified the Hero on screen at 31% conversion and four nearby level-2 mines.
The Hero and Palace both pass button and V input with time advancing.
The match test failed at line 25 until it expected the actual first Pikeman.

Simulation failures reproduced in fixture_test.cpp:17 (idle defeat) and
human_base_test.cpp:238 (level 4, five roles). Allow 5200 ticks for defeat
and 30000 for the isolated camp, which reached six roles at tick 27800.
The full map also failed fixture_test.cpp:21 with a trapped builder.
Keeping the red tower out of the central lane in simulation/world.hpp
restores level 5 within the original 24000 ticks. Removing the dodge
change in an isolated build failed navigation_test.cpp:112 as expected.
The inherited mine suite was written in bulk before implementation.
game/verify.sh printed "Simulation and desktop checks passed".
Hub unit 119 passed, Playwright 119 passed, content validation zero errors.

### Reviewer (Codex) 1

1. game/economy.gd:139-141,166 retains a blue banner when an isolated mine
   falls under fog after capture. Clear lost ownership so the Hero can
   reclaim it by right-click without disclosing stock or enemy staffing.

### Revision 1

game/fog_test.gd:159 failed on the stale blue banner. game/economy.gd now
clears the former owner and staffing line while preserving remembered stock.
The regression passes through a real right-click. Full desktop and Hub gates
passed again, including Playwright and content validation.

### Reviewer (Codex) 2

1. simulation/world.hpp:422 reads live ownership of explored mines under fog.
   Red must use its last observation when choosing distant conversion targets.
   The prior blue banner finding is resolved.

### Revision 2

simulation/mine_test.cpp:220 failed at w.converting(2) after a distant
neutral mine changed hands out of sight. simulation/world.hpp records
ownership during observation and uses that memory for red target selection.
The regression, full game/verify.sh and all Hub gates passed.

### Reviewer (Codex) 3

1. simulation/world.hpp:300,426-432 still consults live node.left when a
   known mine is depleted outside red vision. Remember availability as well
   as ownership for target selection and order acceptance, then validate
   actual stock on sight. Both prior findings are resolved.

Blocked after 3 requested revisions (max_attempts 2). Clean f09bf81 passed
game/verify.sh, Hub unit tests, Playwright twice, content validation and
encoding checks. No merge. Implementation remains on claude/T082-mines-hero.

### Revision 3 (Claude, 2026-12-16, one more attempt allowed by the owner)

simulation/mine_test.cpp failed at `camp.converting(2)`: red ignored a mine
emptied outside its vision. `Deposit::seen_empty` in simulation/world.hpp now
records which teams saw a mine run out, and `claimable()` uses it for target
selection and for accepting orders, for both teams. Actual stock still decides
what a finished conversion takes. A second case then failed because the Hero
spent the whole conversion on a mine it could see was empty: a conversion with
nothing left in reach now ends on the spot.
game/verify.sh passed ("Simulation and desktop checks passed"). The Hub gates
were not rerun, and nothing was checked on screen after this change. No
independent reviewer ran on this revision yet.

### Reviewer (Codex) 4

1. simulation/world.hpp:378 and game/economy.gd:139-147 lose sight before
   recording depletion of an isolated owned mine. Remember exhaustion for
   the owner and remove its stale flag and stock from both maps without
   leaking depletion to opponents.

Clean 7e3ee31 passed game/verify.sh, Hub unit (119), e2e (119 twice),
content validation and encoding. Windowed Godot showed conversion progress,
staffing and loss of ownership in fog.

### Revision 4 (Codex)

game/fog_test.gd:178 failed at assert(not mine.visible) for an isolated
mine after its last payout. simulation/world.hpp now records depletion for
the owner. bridge/extension.cpp exposes the player's knowledge to
game/economy.gd, which hides the exhausted mine and its minimap marker.
game/verify.sh passed including both map assertions. Hub unit and e2e
passed, content validation reported no errors.

### Reviewer (Codex) 5

Approved b702bc9. Clean game/verify.sh passed, Hub unit 119, e2e 119 twice,
content and encoding clean. Windowed Godot showed the last two gold paid
and both markers disappearing when the isolated mine lost vision.
