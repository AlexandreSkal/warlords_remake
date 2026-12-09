---
title: Tools, editor and modding
area: Engineering
order: 4
status: draft
---

## Summary

For a solo developer, tools are leverage: every unit, hero, spell and map should be **data**, editable without recompiling, validated automatically, and loadable by both the game and the test suite. The same data-driven pipeline is the foundation for a map/scenario editor and for modding later. Blizzard's and Ensemble's editors show that strong editors extend a game's life by decades (DotA came out of the Warcraft III World Editor), but an editor is also a large product; scope it in stages.

## Good practices

- **Data-driven from the start:** unit/hero/spell/race stats in versioned text data (JSON/YAML/TOML or tables), with schemas and a validator run in CI. The existing Python data tools are the natural home for this.
- **Stable IDs** for every data object, never names or array indexes; content references by ID.
- **One loader** used by game, tests and tools so they cannot disagree.
- **Hot reload** of data in a dev build to shorten the balance loop.
- **Editor staging:** (1) data files + validator, (2) map format + import from a simple tool (even a heightmap/tilemap from an external editor), (3) in-game terrain/unit placement, (4) triggers/scripting, (5) public modding.
- **Triggers as data:** event-condition-action triggers are approachable for non-programmers (WC3, AoE2) and stay deterministic if actions go through the same command path as players.
- **Sandbox and determinism for mods:** mod scripts run inside the sim must be deterministic and resource-limited; data mods are far safer than code mods.
- **Version maps and mods** with the data hash so replays and multiplayer can check compatibility.
- Build tools crudely and only when a task repeats; Derek Yu warns against falling in love with tools.

## Lessons from reference games

- **Warcraft III World Editor:** separate modules for terrain, triggers (a simplified visual language for novices, with JASS underneath), objects (edit any unit's stats/art or create new units, abilities, buffs, upgrades), sounds, imports, AI and campaigns. Hero and ability editing is what enabled DotA and the MOBA genre.
- **Age of Empires:** 40+ data tables let designers tune balance without programmers.
- **Age of Empires II (Age of Kings):** AI was written as designer-editable scripts in an expert-system language and pitted against each other; a Unit Combat Comparison simulator made balancing systematic. Missing art-asset management for tens of thousands of frames was a listed failure.
- **Age of Empires II: Definitive Edition:** kept adding editor triggers and XS scripting, plus data mods (e.g. civilization definitions in JSON, custom map pools); community guides fill gaps in official docs, and players report trigger editors becoming slow at hundreds of triggers.
- **Stormgate:** showed its editor at GDC as a headline feature, signalling that modern RTS players expect custom-game tooling.

## Common risks

- Building a full editor before the core game is fun.
- Hard-coded gameplay values that later have to be extracted.
- Mod/scripting APIs that leak non-determinism (wall clock, unordered iteration, local-only state) and desync multiplayer.
- Breaking all user content with each patch.
- Engine lock-in: an engine's editor may make in-game modding harder to ship.

## Open questions for Warlords

1. **Data format and source of truth:** does the Hub/Python toolchain own unit, hero and spell data, and does the engine just import it?
2. **Map authoring:** use the chosen engine's editor, an external tile/heightmap tool, or build an in-game editor? When?
3. **Scripting language for heroes/spells/triggers:** data-only effects, a small custom DSL, or an embedded language (Lua, JS)? How is determinism guaranteed?
4. **Modding promise:** none, data mods only, or full scripting? This affects file formats and architecture now.
5. **Which validations run in CI** (schema, references, balance sanity checks, map reachability)?

## Sources

- [Warcraft III World Editor (Warcraft Wiki)](https://warcraft.wiki.gg/wiki/Warcraft_III_World_Editor)
- [Postmortem: Defense of the Ancients (Game Developer)](https://gamedeveloper.com/design/postmortem-i-defense-of-the-ancients-i-)
- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Postmortem: Ensemble Studios' Age of Empires II: Age of Kings](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [AoE2 DE Update 42848: new triggers and XS scripting](https://www.ageofempires.com/news/aoe2de-update-42848/)
- [The Ultimate Guide to AoE2DE User Generated Content](https://www.github.com/Divy1211/AoE2DE_UGC_Guide)
- [First look at the Stormgate editor at GDC](https://playstormgate.com/news/first-look-at-the-stormgate-editor-at-gdc)
- [Spelunky designer: learn how to finish games reliably (Derek Yu)](https://gamedeveloper.com/design/-i-spelunky-i-designer-want-to-be-an-indie-then-learn-how-to-finish-games-reliably)
