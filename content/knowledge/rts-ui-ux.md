---
title: RTS UI and UX
area: Player experience
order: 1
status: draft
---

## Summary

RTS UI is mostly "solved" in its conventions (Dave Pottinger): box select, control groups, production hotkeys, minimap, rally points, idle-worker button. Players arrive with those expectations, so Warlords should match them and spend innovation on what is unique (heroes, spells, races). The real design problem is **attention**: the player splits focus between micro (a few units, spells), wide (an army across a screen) and macro (economy, production, map). Good RTS UI reduces the cost of macro so attention goes to decisions, shows critical state at a glance, and responds instantly even when the simulation is delayed by lockstep.

## Good practices

- **Control groups**: unlimited size, 10 groups, add/steal/append modifiers, double-tap to centre camera, groups for buildings as well as units. Selecting a building group then pressing a production key queues across all buildings.
- **Hotkeys**: fully rebindable; offer a grid layout (keys mirror the command card) plus a mnemonic layout; every key gives visible/audible feedback even when an action is invalid.
- **Macro without leaving the fight**: global production queues, rally points (including rally to resource = auto-gather), "find idle worker" and "select all military/army" buttons, alerts that jump the camera on a key.
- **Minimap**: player colour, alerts pinged on it, filters (terrain, units, resources), click-to-command, adjustable size; it is the primary macro display.
- **Always-visible state**: resources, supply/population, idle workers, active research, hero status and cooldowns.
- **Hero UI**: hero portraits with health/mana and spell cooldowns always on screen; one key to select/centre each hero; smart-cast and quick-cast options for spells; clear AoE indicators.
- **Information density**: health bars and status icons readable at default zoom; tooltips with full numbers on hover; colour-blind modes and icons that differ in shape, not only colour.
- **Responsiveness**: play click acknowledgement, cursor effect and voice immediately on input, even though the sim executes the order one or two turns later.
- **Keep the HUD small**: maximise visible battlefield; test HUD size with fresh eyes.
- **Watch skilled and new players**: designers are not the target player.

## Lessons from reference games

- **Age of Empires II**: the "find next idle villager" command and fully customisable hotkeys with rich rollover help were credited as major improvements in the postmortem.
- **Age of Empires III**: the HUD was criticised as "giant" at release; the team had been too close to notice it grew, and shipped a smaller version (Pottinger interview).
- **Halo Wars**: control groups did not work as intended on controller, so a select-all button was added late, which undermined the unit differentiation the design relied on. Lesson: design selection and grouping early, for the target input device.
- **Age of Empires (1 and 2)**: playtests found up to ~250 ms command latency unnoticeable and 250-500 ms playable; immediate local feedback masks the remaining delay.
- **Age of Empires IV**: community debate over a uniform icon style shows the trade-off between a clean visual identity and glance readability; icons need distinct silhouettes, not just a shared colour scheme.
- **Rise of Nations / Company of Heroes** (per analysis articles): reduced macro busywork so attention goes to strategy.

## Common risks

- Over-dense HUD that hides the battlefield.
- New mechanics (heroes, spells, races) with no hotkey or group support.
- Alerts that fire too often and train players to ignore them.
- Inconsistent command card layout across races, breaking muscle memory.
- UI art direction overriding readability.

## Open questions for Warlords

1. Grid or mnemonic hotkeys by default?
2. Should command cards keep the same slot positions across all races (e.g. "build", "attack", hero spells always in the same cells)?
3. How much macro automation: auto-queue production, auto-gather rally, auto-cast spells?
4. Will there be a controller or touch target, or keyboard/mouse only?
5. How many heroes can a player field, and do they get dedicated portrait buttons?
6. Is there a strategic zoom (full-map view) or only minimap plus camera?
7. What accessibility features are mandatory at launch (colour-blind, UI scale, key remap)?

## Sources

- [Wayward Strategy: "Let's talk RTS user interface", interview with Dave Pottinger](https://waywardstrategy.com/2015/05/04/lets-talk-rts-user-interface-part-1-interview-with-dave-pottinger/)
- [Game Developer: "The three layers of control in strategy games"](https://www.gamedeveloper.com/design/the-three-layers-of-control-in-strategy-games-)
- [Game Developer: "Wanted: Real-Time Secretary" (Josh Bycer)](https://www.gamedeveloper.com/design/wanted-real-time-secretary)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Bettner & Terrano, "1500 Archers on a 28.8" (Game Developer)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Age of Empires forums: AoE IV UI icon readability debate](https://forums.ageofempires.com/t/ui-icons-traffic-signs/134362)
- [Iron Curtain engine design docs: RTS UI and keyboard reference](https://iron-curtain-engine.github.io/iron-curtain-design-docs/player-flow/reference-ui.html)
