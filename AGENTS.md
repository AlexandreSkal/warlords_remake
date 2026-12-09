# Warlords

RTS game project, created from scratch on this gaming PC (CachyOS) at
`/home/asantos/Projects/warlords`. Work happens here over SSH (alias
`pc-gamer`) because the project uses Blender and MCP servers on this machine.

Reply in Portuguese, short and direct. Folder names, code, docs and notes in
the project are in English.

## Start of every session

1. Read this file, then `PROGRESS.md` (current state, next steps, pending
   items). Do not rely on earlier conversation context.
2. Check `git log --oneline -10` and `git status`.

## Work profile and task flow

Active work profile: **profile-1** (`agents/profiles/profile-1.md`):
Codex writes code, Claude coordinates and reviews, area critics critique.
Every owner request becomes a task file in `tasks/` before work starts.

- Tasks live in `tasks/` (one file each, from `tasks/TEMPLATE.md`); the
  flow, statuses and parallel-work rules are in `agents/README.md`.
- Code changes follow the `tdd` skill (`.agents/skills/tdd/`).
- To change who codes and who reviews, add a profile and change the line
  above.

## Commits and progress log

- Commit after every logical change once it is verified (tests or a direct
  check). Do not batch unrelated work; do not leave verified work uncommitted.
- In the same commit, update `PROGRESS.md` when a task or milestone finishes:
  state, the milestone row, next steps, pending items.
- Update this file when a new tool, feature, folder or milestone changes how
  the project is organised. Day-to-day detail goes to `PROGRESS.md`.
- Commit messages: what changed and why; end with the attribution trailer
  of the agent that did the work.
- No remote yet (GitHub planned). Once it exists, push at every milestone.

## Milestones

- Reverse-engineering workspace (Ghidra + REA) — done
- WBC2 data extraction: archives, units, buildings, spells, heroes, combat,
  sprites — done (open points in the notes)
- Hub v1 with reference data and file-based feedback — done
- Hub Update button → Claude Code headless — not started
- Blender MCP — not started
- Game engine choice — postponed

## Structure

- `PROGRESS.md`: handoff log (read first).
- `reverse-engineering/`: study of the reference game Warlords Battlecry 2
  (WBC2). `README.md` (toolchain, rebuild commands), `notes/` (findings),
  `scripts/` (extractors + tests), `transcribed/` (hand transcriptions,
  versioned), `extracted/` and `ghidra-projects/` (generated, gitignored).
- `game-files/wbc2/`: copy of the game (gitignored; never edit the original
  in `~/Games/Heroic/Warlords Battlecry 2`).
- `hub/`: web app (Node, port 5173) to browse design content, the WBC2
  reference and leave feedback. Runs as systemd user service
  `warlords-hub`. See `hub/README.md`.
- `agents/`: workflow (`README.md`) and work profiles (`profiles/`).
- `tasks/`: task files, the contract between implementer and reviewer.
- `.agents/skills/`: skills shared by Claude and Codex (`tdd`).
- `.claude/agents/`: Claude subagents (`game-critic`).
- `content/`: Warlords design content (races, units, worlds, models,
  feedback), all files.

## Tools

- Ghidra 12.2 (`/opt/ghidra`), REA 7.0.0 as MCP server `rea` (config in
  `~/.config/rea/rea.json`, uses JDK 27).
- Node 26 (Hub), Python 3 + Pillow (scripts), ImageMagick, poppler.
- Playwright (Hub e2e, `npm run test:e2e` in `hub/`); browsers in
  `~/.cache/ms-playwright`. `npx playwright install` hangs on this machine;
  see `hub/README.md` for the manual install.
- Codex runs on the owner's Windows machine only, in the clone
  `C:/Users/Public/Documents/projects/warlords` (origin
  `pc-gamer:Projects/warlords` until GitHub exists), one worktree per task.
  It pushes task branches; they are reviewed and merged here.
- Critics (read-only subagents) in `.claude/agents/`: `game-critic`
  (general) and per-area `critic-architecture`, `critic-gameplay`,
  `critic-ui`, `critic-data`, `critic-security`.
- Codex CLI also installed on this machine (`~/.local/bin/codex`), login
  pending (T009); the runner (T010) will use it here.

## Rules

- Do not read or move `.env` or other secret files. Never store passwords or
  tokens in the repository or in files.
- WBC2 is reference only for mechanics and balance: its names, art, models,
  sounds and text never go into Warlords content.
  Owner exception (2026-12-09, T012 Q4): during the prototype, unit names
  may copy WBC2 names on records marked `placeholder: true`. They are
  renamed before any public build.
- Extracted game data, sprites and the game copy stay out of git.
