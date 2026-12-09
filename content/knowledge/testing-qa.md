---
title: Testing and QA for an RTS
area: Engineering
order: 5
status: draft
---

## Summary

A deterministic, headless simulation turns an RTS into one of the most testable kinds of game: set up a tiny scenario, feed commands, advance N ticks, assert on state. Layer the tests: fast unit tests on rules, scenario tests on the real sim with real data, determinism/checksum tests, replay-based regression tests, and AI-vs-AI soak runs overnight. This fits a TDD workflow with AI coding agents well, because each behaviour (a spell, a build order, a pathing case) becomes a small reproducible scenario. Human playtesting is still required for fun, balance and UX.

## Good practices

- **Headless sim from day one**: tests must run without GPU, window or engine editor, in CI, in seconds.
- **Scenario tests (integration):** build a minimal map in code, place units, issue commands, step ticks, assert (e.g. "fireball kills 3 footmen in radius", "peasant returns gold to nearest town hall"). Use real game data so data changes are tested too.
- **Golden checksums:** after each scenario, compare a state hash to a stored value; regenerate intentionally when rules change. Catches accidental behaviour and platform drift.
- **Determinism tests:** run the same scenario twice in one process and on different OS/builds; compare per-tick hashes. Step-twice-and-compare catches hidden state early.
- **Replay regression:** keep a corpus of recorded games (including from bug reports); replay each on new builds and compare final hashes or key stats. Decide what is a bug vs an intentional balance change.
- **Bots and soak tests:** scripted or AI players run full matches overnight at max speed, logging checksums, perf and crashes; fuzz with random valid commands.
- **Avoid flaky waits:** poll for conditions with a tick limit, never sleep on wall time.
- **Staging for new tests:** new tests prove stable before they can block a build.
- **Perf tests** on a stress map with thresholds (see Performance page).
- **Balance tools:** unit-vs-unit combat simulators and win-rate matrices from bot matches.

## Lessons from reference games

- **Factorio (Wube):** integration tests build small maps, run updates and assert outcomes; tests compare CRCs against saved values to catch determinism regressions; unit tests check float operations match across architectures. Desync reports carry both client and server saves for diffing, and replaying with per-tick CRC finds the first divergent tick (slow but decisive).
- **League of Legends (Riot):** the Python-based Build Verification System drives client and server through RPC; ~5,500 test cases per build in ~18 minutes; new tests stay in a staging set for about a week before becoming blockers; conditional polling replaced sleeps to kill hardware-dependent flakiness; it found about half of critical bugs, and automation-found bugs were fixed ~8x faster.
- **Age of Empires:** automated overnight testing started too late; multiplayer was tested on LAN, not on players' modems; late public beta could only find bugs, not change design.
- **Age of Empires II:** one tester played with cheats enabled for over a month, invalidating two months of feedback; playtests were unfocused and used the same few players. Recorded games became the standard repro format.
- **Rapture (Tundra Games):** overnight automated matches with per-frame state logs to catch rare desyncs.

## Common risks

- Sim coupled to the engine, so nothing can run headless.
- Golden values regenerated blindly, hiding real bugs.
- Only testing the happy path in single-player while multiplayer desyncs ship.
- Test suite too slow to run on every agent change.
- Playtesting only with yourself and AI agents.

## Open questions for Warlords

1. **Test harness location:** sim tests in the engine's language, or a portable sim core testable from the existing Python/Node tooling?
2. **Scenario DSL:** how do you describe test setups (code builders, JSON fixtures, small map files) so agents can write them quickly?
3. **Golden-value policy:** who/what approves regenerated checksums and replay diffs?
4. **CI:** which suites run on every commit vs nightly (soak, cross-platform determinism, perf)?
5. **Bot AI:** build a simple scripted AI early as a test driver, and later reuse it as the opponent?
6. **External playtesters:** when and how (friends, Discord, itch.io builds)?

## Sources

- [Friday Facts #60 - Tests all around (Factorio)](https://factorio.com/blog/post/fff-60)
- [Friday Facts #47 - CRC fun (Factorio)](https://direct.factorio.com/blog/post/fff-47)
- [Desynchronization (Factorio Wiki)](https://wiki.factorio.com/Desynchronization)
- [Automated Testing for League of Legends (Riot)](https://www.riotgames.com/en/news/automated-testing-league-legends)
- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Postmortem: Ensemble Studios' Age of Empires II: Age of Kings](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Minimizing the Pain of Lockstep Multiplayer (Tundra Games)](https://www.gamedeveloper.com/programming/minimizing-the-pain-of-lockstep-multiplayer)
- [1500 Archers on a 28.8 (Bettner & Terrano)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
