---
id: T697
title: Choose starting race and spawn units for either side
status: done            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T697-test-menu
depends_on: []
area: [gameplay]             # hub | simulation | gameplay | data | art | infra | docs
scope: [unreal/**, content/test-layouts.json, content/mechanics/starting-towers.json]  # globs this task may edit; used for the overlap check
validation: [unit]      # unit | e2e | manual
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Choose any race, add any unit at either base and toggle fog during tests.

## Acceptance

- Choose any of the twelve races for a base layout. Default to Dwarves and keep normal matches and campaigns separate.
- Select a race and a unit from the catalog during a test. Add it repeatedly to either side at its start by button or key.
- Disable and restore fog without losing exploration.

## Implementation

- Start menu, first units, layouts and campaign availability. Four races borrow heroes. Missing models use the existing stand-ins.
- Pause menu, side start locations, navigation checks and sight. Keys 1, 2 and G.
- Red: the three-row start table failed the twelve-race check. Unreal compilation reported missing ChooseRace, AddTestUnit, StartPoint and ToggleTestFog.
- Schema validation passed. Clang syntax checks passed on the Slate menus, screen, screen tests and sight.
- Unreal Editor build passed with two parallel actions. Six tests passed: Start.Menu, Start.Own, Hud.Screen.Start, Hud.Screen.Sandbox, Hud.Screen.Campaign and Campaign.Battle.

## Review

Independent Codex review requested campaign isolation and restoration of the 3D fog pass. Fixed both and prevented stale building ghosts while revealed. Re-review approved.

Primary build and the same six tests passed after merge. Warlords.Game could not reserve 22 GB in 20 minutes. The user timer warlords-t697-validation retries after 20 minutes on exit 75, logging to /tmp/t697full.
