---
id: T473
title: Remove the simulation, the Godot tools and the merged worktrees
status: done
implementer: claude
reviewer: claude
branch: claude/T473-retire-simulation
depends_on: [T144]
area: [infra, docs]
scope: [simulation/**, content/prototype/**, content/mechanics/**, content/knowledge/**, AGENTS.md, PROGRESS.md, agents/runner/**, .gitignore, tasks/**]
validation: [unit, manual]
critics: []
max_attempts: 1
attempts: 0
needs_owner_approval: false
---

## Goal

Owner, 2026-12-26: delete the simulation, the old worktree folders and all of
Godot on this computer; the mechanics Unreal still lacks become tasks. The
Humans do not: the owner will work on them. This replaces requirement 4 of T144.

## Report

- `simulation/` and `content/prototype/` removed. The tag `godot-final` has both;
  notes in `content/mechanics/` name its files as `godot-final:simulation/...`.
- Tasks, all waiting for the owner: T474 day and night, T475 garrison, T476
  gates, T477 temples.
- Outside the repository, deleted: `godot-cpp`, the scons `venv`, `godot.zip`,
  `profile.json`, `build.log` and the prototype's user data.
- Kept: the Godot program, its settings and caches. Another project of the
  owner, `~/Projects/jogo_tintin`, is a Godot game and starts with it.
- Worktrees `../warlords-T*` removed when merged, clean, unused and quiet for
  6 hours; every branch stays. Files found only there (old art of `Content/`
  and `SourceArt/`, WBC2 screenshots) went first to
  `~/Projects/warlords-media/backups/worktrees-2026-12-26/`.
- Not reviewed by an independent critic.
