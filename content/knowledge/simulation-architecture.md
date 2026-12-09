---
title: Simulation architecture
area: Engineering
order: 1
status: draft
---

## Summary

An RTS should be built as two programs sharing one process: a **deterministic simulation** (units, economy, combat, spells, AI decisions) that advances in fixed ticks from a list of player commands, and a **presentation layer** (rendering, animation, audio, UI, camera) that reads simulation state and interpolates between ticks. Getting this split right on day one is what makes lockstep multiplayer, replays, save games, headless tests and bots cheap later. An ECS or other data-oriented layout is the natural fit for the simulation, because RTS work is "run the same rule over thousands of similar things".

## Good practices

- **Fixed simulation tick, decoupled from frame rate.** Accumulate real time and step the sim in constant increments; render with interpolation between the last two states. Classic RTS rates are low: Supreme Commander and Planetary Annihilation simulate at 10 Hz while rendering at 60 fps; Stormgate advertises 60 Hz. Pick a rate (10-20 Hz is typical) and treat it as a design constant.
- **Simulation is a pure function:** `state(n+1) = step(state(n), commands(n))`. No wall-clock time, no frame delta, no reads from rendering, input devices, file system or network inside `step`.
- **One-way data flow.** Presentation reads sim state (or a snapshot of it) but never writes it. All player intent enters as serialisable command objects scheduled for a tick.
- **Isolate the sim in code.** Separate directory/module, stricter review, high warning levels, no engine-object references. This is also what lets AI agents work on it safely under TDD.
- **Own the RNG.** One seeded generator for sim, a separate one for cosmetic effects. Calling the sim RNG from UI or loading code is a classic desync.
- **Deterministic containers and ordering.** Iterate entities by stable ID, never by pointer/hash order; give sort comparators tie-breakers; avoid unspecified evaluation order.
- **Decide float vs fixed early.** Cross-machine float determinism needs the same binary, strict FP mode, no fused multiply-add surprises, and own implementations of sin/cos/sqrt-like functions. Fixed-point integers remove most of that risk at the cost of ergonomics.
- **ECS for the sim, plain objects for the UI.** Components are data, systems are rules, run in a fixed explicit order per tick. Keep the number of systems that touch the network/command boundary small (Overwatch reported that only a handful of systems dealt with netcode).
- **Full state serialisation from the start**: save/load, desync dumps and test fixtures all depend on it.

## Lessons from reference games

- **Supreme Commander / Demigod (Gas Powered Games):** sim at 10 ticks/s, user layer at 60 fps that only interpolates; any SimTick over 100 ms slowed the game for everyone. A dangling pointer in a deleted pathing component caused week-long desync hunts.
- **Age of Empires (Ensemble):** midway through development the team split code into an engine (Genie) and game layer, and kept unit traits in 40+ data tables so designers balanced without programmers.
- **Rapture - World Conquest (Tundra Games):** fixed timestep plus render interpolation, separate sim RNG, fixed-point math with the FP "inexact" exception enabled in debug to catch stray float use.
- **Overwatch (Blizzard):** ECS keeps state in components and behaviour in systems, which reduced coupling and made the networked simulation tractable.

## Common risks

- Gameplay code that reads `deltaTime`, physics engines or animation state: instantly non-deterministic.
- Choosing an engine whose physics/navigation is not deterministic and then trying to retrofit lockstep.
- Floating point differing across compilers, debug vs release, CPU vendors, or after a toolchain update.
- Uninitialised memory and dangling references (C/C++) diverging silently.
- Over-engineering a generic ECS framework instead of building the game.

## Open questions for Warlords

1. **Engine choice criteria:** does the engine let you run gameplay code headless, in your own fixed-step loop, without its physics? (Godot, Unity DOTS, Bevy, custom; weigh against the existing Node Hub and Python tools.)
2. **Math:** fixed-point (e.g. 16.16 or 32.32) for positions/damage, or floats with strict-mode and same-binary guarantees? Must be decided before any combat code.
3. **Tick rate:** 10, 15 or 20 Hz? It sets input latency, spell timing granularity and CPU budget per tick.
4. **Language of the sim:** same language as the engine, or a portable core (e.g. Rust/C#) that can also run in CI and from Python tooling?
5. **ECS or not:** adopt the engine's ECS, write a minimal one, or use plain arrays-of-structs per unit type?
6. **Hero/spell scripting:** data-driven effects vs scripted code; scripting must be deterministic too.

## Sources

- [Fix Your Timestep! (Gaffer on Games)](https://gafferongames.com/post/fix_your_timestep/)
- [Floating Point Determinism (Gaffer on Games)](https://gafferongames.com/post/floating_point_determinism/)
- [Synchronous RTS Engines and a Tale of Desyncs (Forrest Smith)](https://www.gamedeveloper.com/design/opinion-synchronous-rts-engines-and-a-tale-of-desyncs)
- [Minimizing the Pain of Lockstep Multiplayer (Tundra Games)](https://www.gamedeveloper.com/programming/minimizing-the-pain-of-lockstep-multiplayer)
- ['Overwatch' Gameplay Architecture and Netcode (Timothy Ford, GDC 2017)](https://www.gdcvault.com/play/1024001)
- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Data-Oriented Design (Richard Fabian, online book)](https://www.dataorienteddesign.com/dodbook/)
- [Unity Entities: ECS concepts](https://docs.unity3d.com/Packages/com.unity.entities@1.2/manual/concepts-intro.html)
- [Bevy example: physics in a fixed timestep](https://bevy.org/examples/movement/physics-in-fixed-timestep/)
