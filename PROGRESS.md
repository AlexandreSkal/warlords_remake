# Progress

Handoff log for agents (Claude Code, Codex). Read this after `AGENTS.md` at
the start of every session; update it in the same commit as the change when
a task or milestone finishes. Newest entries first.

## Current state (2026-12-08)

- **GitHub origin** (2026-12-14): Warlords history is published at
  https://github.com/AlexandreSkal/warlords_remake. The gaming PC tracks
  `origin/main` and can push over SSH.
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
- **Multi-agent workflow:** profile-2 since 2026-12-14. Codex coordinates,
  implements and reviews; Claude is not used for Warlords. The Windows
  scheduled task "Warlords Codex coordinator" starts
  `agents/runner/codex-coordinator.sh` hourly from 18:00 to 04:00; it ends
  at 05:00 every day and at 100% of the Codex limit, then continues on the
  next run.
- **Tasks:** done: T001, T002, T005-T008, T011-T022, T024-T030, T036-T044, T046.
  Retired 2026-12-14 (owner): T003, T010, T023, T031, T032, T034, T035.
  **Priority (redesign of the Hub and Game structure, owner 2026-12-14):**
  T041 race catalog (buildings,
  units, tech tree, Minotaurs pilot) -> T045 WBC2 palette, icons, logo.
  Deferred behind them: T033. Waiting on owner: T009 logins on pc-gamer.

## Done (milestones)

| Commit | What |
|---|---|
| T041 merge | WBC2 race catalog with tiered buildings, linked recruits and recovery instructions |
| T046 merge | Serve the six approved brand SVG previews at /brand/ |
| T044 merge | Standalone heraldic Hub logo, mark, favicon and three variants |
| T043 merge | Home dashboard with pending actions, milestones, ready tasks and game counts |
| T042 merge | Game UI wireframe, six draft HUD records and per-element comments |
| T040 merge | Persistent Game and Studio navigation tree, merged race list and category routes |
| T022 merge | Systems pages and pure model functions (combat, progression, spells) |
| T019 merge | Building page with levels; race tech tree with tier rules |
| T020 merge | Heroes and Magic pages (10 page types) |
| T030 merge | Hub shell follow-ups: shared batch rule, redirects from routes.js |
| T018 merge | Hub shell: Game/Studio nav, Home, Race and Unit pages, feedback inbox, 307 redirects |
| T017 merge | Content in the v2 layout; migration script rewrites feedback targets |
| T015 merge | app.js split into router, page modules and shared components |
| T016 merge | Content schema v2 and validator (`npm run validate-content`) |
| T028/T029 merge | Unit and building sounds in the WBC2 reference |
| T014 merge | 140/144 manual rows matched (titans), dedupe by file stem |
| T013 merge | Reference polish: matched manual rows keep pages, mine levels, comparison picker; Codex UTF-8 rule |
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
4. Log Codex in on pc-gamer (T009): `codex login --device-auth`, so the
   coordinator can move there. The Hub Update button still uses Claude
   Code headless: `claude setup-token` there if it should keep working
   after the Claude sign-in ends (2026-12-15..18).
5. Create a private GitHub repo (planned for 2026-12-09); then add the
   remote and push. After that, push at every milestone.

## Next steps (suggested order)

1. Apply the Hub visual theme (T045), then finish pairing cleanup and Host validation (T033).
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
