#!/usr/bin/env python3
"""List and extract Warlords Battlecry 2 .xcr archives.

Usage:
  xcr_tool.py list <archive.xcr>
  xcr_tool.py extract <archive.xcr> <out_dir>
  xcr_tool.py extract-all <game_dir> <out_dir>

Format (little-endian), reverse-engineered from the game files:
  0x00  char[20]  "xcr File 1.00" (NUL padded)
  0x14  u32       entry count
  0x18  u32       total archive size
  0x1c  entry[count], 0x214 bytes each:
        +0x000 char[256] file name
        +0x100 char[256] original build path (e.g. D:\\War4\\English\\Army.cfg)
        +0x200 u32 data offset
        +0x204 u32 data size
        +0x208 u32 unknown (always 0 so far)
        +0x20c u32 checksum (algorithm unknown)
        +0x210 u32 flags; bit 0 set => data is encoded (see cipher.py)
"""
import json
import struct
import sys
from pathlib import Path

from cipher import decode

MAGIC = b"xcr File 1.00"
HEADER = 0x1C
ENTRY = 0x214


def read_entries(data: bytes):
    if not data.startswith(MAGIC):
        raise ValueError("not an xcr archive")
    count, total = struct.unpack_from("<II", data, 0x14)
    if total != len(data):
        raise ValueError(f"size mismatch: header {total}, file {len(data)}")
    for i in range(count):
        base = HEADER + i * ENTRY
        name = data[base:base + 0x100].split(b"\0")[0].decode("latin-1")
        path = data[base + 0x100:base + 0x200].split(b"\0")[0].decode("latin-1")
        offset, size, unknown, checksum, flags = struct.unpack_from("<5I", data, base + 0x200)
        yield {"name": name, "build_path": path, "offset": offset, "size": size,
               "unknown": unknown, "checksum": f"{checksum:08x}", "flags": f"{flags:08x}",
               "encoded": bool(flags & 1)}


def extract(archive: Path, out_dir: Path) -> list:
    data = archive.read_bytes()
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = list(read_entries(data))
    for e in entries:
        blob = data[e["offset"]:e["offset"] + e["size"]]
        if e["encoded"]:
            blob = decode(blob)
        (out_dir / e["name"]).write_bytes(blob)
    (out_dir / "_index.json").write_text(json.dumps(entries, indent=1), encoding="utf-8")
    return entries


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "list":
        for e in read_entries(Path(sys.argv[2]).read_bytes()):
            print(f"{e['flags']} {e['size']:>10} {e['name']}")
    elif cmd == "extract":
        n = len(extract(Path(sys.argv[2]), Path(sys.argv[3])))
        print(f"{n} files")
    elif cmd == "extract-all":
        game, out = Path(sys.argv[2]), Path(sys.argv[3])
        for archive in sorted(game.rglob("*.xcr")):
            rel = archive.relative_to(game).with_suffix("")
            n = len(extract(archive, out / rel))
            print(f"{rel}: {n} files")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
