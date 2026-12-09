# Reverse Engineering — Warlords Battlecry 2 (reference game)

Study of Warlords Battlecry 2 (WBC2) as a **reference** for mechanics and
balance. Findings inform Warlords' design; WBC2 names, art, models, sounds
and text are never copied into Warlords.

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

## Next steps

1. Identify the `.xcr` archive format and write an extractor in `scripts/`.
2. Extract unit and spell data from the `.chm` manuals and `.xcr` data.
3. Use Ghidra/REA for logic not stored in data: damage formulas, combat
   rules, AI.
