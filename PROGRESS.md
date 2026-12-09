# Progress

Handoff log for agents (Claude Code, Codex). Read this after `AGENTS.md` at
the start of every session; update it in the same commit as the change when
a task or milestone finishes. Newest entries first.

## Current state (2026-12-08)

- **Reverse engineering of the reference game (WBC2)** is set up and most
  game data is extracted. Everything regenerates from `game-files/wbc2/`
  with the commands in `reverse-engineering/README.md`. Generated data lives
  in `reverse-engineering/extracted/` (gitignored, ~700 MB).
- **Hub** (`hub/`, Node, port 5173) runs as the systemd user service
  `warlords-hub` (enabled; starts with the owner's login session). It shows design content (`content/`) and
  the WBC2 reference tables with icons. Comments are saved as files in
  `content/feedback/`; Update starts a Claude Code headless run on the pending
  comments (T001); changes are left uncommitted for the owner.
- Game engine not chosen yet (deliberately postponed).
- **Multi-agent workflow** set up (profile-1: Codex implements with `tdd`,
  Claude reviews with area critics). Owner premise (2026-12-08): every
  request becomes a task in `tasks/`; an automated runner (T010) will run
  them unattended and auto-merge when all gates pass.
- **Tasks:** T001 Hub Update -> Claude headless and T002 reference dedupe
  are running on Codex (Windows worktrees). T003 icon sources: Claude
  (partial). T006 done: 22 knowledge pages in `content/knowledge/`. T011 task board, then T005 knowledge section and
  T008 Playwright, then T010 runner: Codex, queued behind dependencies. T007 (template v2,
  area critics) done. T009 Codex on pc-gamer: installed, login pending.

## Done (milestones)

| Commit | What |
|---|---|
| T008 merge | Hub Playwright e2e suite (`npm run test:e2e`), isolated from the real Claude CLI |
| T005 merge | Hub "Game structure" section: 22 knowledge pages, sanitised Markdown, comments on headings |
| T011 merge | Hub task board `/tasks`: Todo by user, Working, Open on top; Closed collapsed |
| T002 merge | Reference dedupe: one unit per code, races from Building.cfg, 128/144 manual rows matched, building levels |
| T001 merge | Hub Update button runs Claude Code headless (scoped tools, timeout, cooldown, logs in `hub/logs/`) |
| — | Hub runs as systemd user service `warlords-hub` (`hub/systemd/`) |
| a465263 | `.RLE` sprite decoder; icons for units, buildings, spell schools, heroes in the Hub |
| 097706e | Combat rules from code (melee, missile, damage, armor); hero classes/races/abilities/skills/items; Hub fixes |
| 82d4a54 + 91c1ce6 | Hub first version (built by Codex on branch `hub`, reviewed and merged) |
| f5da3eb | Buildings (`.bui`), tech tree (`Building.cfg`), spells |
| 97af2b6 | `.xcr` archive format + substitution cipher, CHM manuals, unit records |
| 6ed1832 | Workspace: Ghidra 12.2 + REA (MCP `rea`), folder layout |

Findings are in `reverse-engineering/notes/*.md` (one file per topic).

## Waiting on the owner

1. Open the firewall so the Hub is reachable on the LAN (needs sudo):
   `sudo ufw allow from 192.168.68.0/24 to any port 5173 proto tcp`
   Then open http://192.168.68.70:5173.
2. Optional: scoped NOPASSWD sudoers for `ufw`, `pacman`, `loginctl`
   (command was given in chat; do not store passwords anywhere).
3. Enable linger so the Hub starts at boot without a login session:
   `sudo loginctl enable-linger asantos`
4. Log Codex in on pc-gamer (T009): `codex login --device-auth`.
   Also `claude setup-token` there: the Claude sign-in ends 2026-12-15..18
   and unattended runs (Hub Update, runner) need a long-lived token.
5. Create a private GitHub repo (planned for 2026-12-09); then add the
   remote and push. After that, push at every milestone.

## Next steps (suggested order)

1. Run the open tasks in `tasks/` (T001 and T002 in parallel via Codex,
   T003 RE by Claude). Codex clone on Windows must exist first.
2. Resolve open RE points: `notes/combat.md` (÷4 condition, missile 1/6
   term, +0xa6 flags, per-unit bonus table) and `notes/heroes.md`
   (Command/Merchant formula conflict).
3. Show `combat.json` and `tech-tree.json` in the Hub (they are objects /
   nested, not flat tables).
4. Start Warlords' own design content (races, units, damage formulas) using
   the reference.
5. Blender MCP setup (not started).

## How to resume

1. Read `AGENTS.md`, then this file.
2. `git log --oneline -10` for recent changes.
3. For RE work, read the relevant `reverse-engineering/notes/*.md`.
4. For Hub work, read `hub/README.md`; run `npm test` in `hub/`.
