# Reverse Engineering — Warlords Battlecry 2 (reference game)

Study of Warlords Battlecry 2 (WBC2) as the **working reference** for
Warlords: mechanics, balance, names, art and sounds. The owner may reuse
or rework any of it until Warlords has its own (2026-12-09). Extracted
files stay out of git.

## Layout

| Path | Versioned | Contents |
|---|---|---|
| `../game-files/wbc2/` | no | Full copy of the GOG install (source: `~/Games/Heroic/Warlords Battlecry 2`) |
| `notes/` | yes | Findings in Markdown |
| `scripts/` | yes | Extraction and analysis scripts |
| `extracted/` | no | Generated output (REA evidence, unpacked `.xcr` data) |
| `ghidra-projects/` | no | Ghidra project databases |

## Toolchain (pc-gamer, CachyOS)

- Ghidra 12.2 at `/opt/ghidra` (`pacman -S ghidra`)
- JDK 21 (system default) and JDK 27 (used by REA, which needs JDK 25+)
- Node 26 + REA (`rea-agents` 7.0.0) installed with `npm i -g` under `~/.local`
- REA config: `~/.config/rea/rea.json`
  (`GHIDRA_INSTALL_DIR=/opt/ghidra`, `JAVA_HOME=/usr/lib/jvm/java-27-openjdk`)
- REA is registered as the `rea` MCP server in Claude Code (`claude mcp list`)

Check health with `rea doctor`. Only the Ghidra provider is needed; IDA,
JADX, Kuna and Hopper report as unavailable and that is expected.

## Usage

```bash
rea analyze "game-files/wbc2/Battlecry II.exe" --json      # overview (~90 s cold)
rea decompile "game-files/wbc2/Battlecry II.exe" <address>  # one function
```

From Claude Code, use the `rea` MCP tools instead of the CLI.

## Target facts

- `Battlecry II.exe`: PE32, x86, image base `0x400000`,
  SHA-256 `c4fdac917f9cae408b9f36f1e4bf413551198ea3310df27b25e61b69b7e2b4ad`
- Ghidra finds 7182 functions and 3475 strings.
- Game data lives mostly outside the executable: `.xcr` archives
  (`GameData`, `Terrain`, `SoundFX`, ...), `Data/`, `CustomAI/`, `HeroData/`,
  and the `.chm` manuals in `Documentation/` (units, spells, appendix).

## Rebuild the extracted data

```bash
python3 reverse-engineering/scripts/test_xcr.py
python3 reverse-engineering/scripts/extract_manuals.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/xcr_tool.py extract-all game-files/wbc2 reverse-engineering/extracted/xcr
python3 reverse-engineering/scripts/parse_units.py reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_buildings.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_campaign.py game-files/wbc2 reverse-engineering/extracted   # Etheria map, after the XCR archives
python3 reverse-engineering/scripts/parse_spells.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_heroes.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/extract_combat.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/build_icons.py reverse-engineering/extracted   # after the parsers
python3 reverse-engineering/scripts/build_sounds.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/test_combat.py
rea decompile-all "game-files/wbc2/Battlecry II.exe" --output reverse-engineering/extracted/decompiled
```

Seed the Hub balance sheets (`content/balance/units/`, committed) from
`units-merged.json`. Existing sheets are kept; `--force` overwrites them:

```bash
python3 reverse-engineering/scripts/seed_balance.py reverse-engineering/extracted content/balance/units
```

Findings: `notes/xcr-format.md`, `notes/units.md`, `notes/buildings.md`,
`notes/spells.md`, `notes/combat.md`, `notes/heroes.md`, `notes/sprites.md`.

`transcribed/` holds hand transcriptions that no script can regenerate
(e.g. the scanned reference card); it is versioned.

## Next steps

1. Confirm the medium-confidence `.bui` fields and the remaining `.arm`
   fields in code.
2. Locate the in-game spell table in the executable.
3. Resolve the open points in `notes/combat.md` and `notes/heroes.md`.
4. Decode `.rle` sprites (visual reference only).

## Scripted play sessions

Use Wine, gamescope, python-xlib and Pillow on pc-gamer. From the project
root with the game copy in place, skip the intro with two Escape presses.

```sh
python reverse-engineering/scripts/play_wbc2.py start
python reverse-engineering/scripts/play_wbc2.py do key Escape wait 2 key Escape wait 2 shot menu
python reverse-engineering/scripts/play_wbc2.py stop
```

The script uses a private headless display. Its prefix, logs, saves and
screenshots live under `reverse-engineering/extracted/play/`. See
[gameplay observations](notes/gameplay.md) for mine and worker measurements.
