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
- `content/`: Warlords design content (races, units, worlds, models,
  feedback), all files.

## Tools

- Ghidra 12.2 (`/opt/ghidra`), REA 7.0.0 as MCP server `rea` (config in
  `~/.config/rea/rea.json`, uses JDK 27).
- Node 26 (Hub), Python 3 + Pillow (scripts), ImageMagick, poppler.
- Codex runs on the owner's Windows machine only; it works on a local clone
  and its branch is reviewed and merged here.

## Rules

- Do not read or move `.env` or other secret files. Never store passwords or
  tokens in the repository or in files.
- WBC2 is reference only for mechanics and balance: its names, art, models,
  sounds and text never go into Warlords content.
- Extracted game data, sprites and the game copy stay out of git.
