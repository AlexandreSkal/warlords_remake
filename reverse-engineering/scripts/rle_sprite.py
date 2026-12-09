#!/usr/bin/env python3
"""Decode WBC2 .RLE sprites (magic "RL" units / "RS" buildings) to PNG.

Usage: rle_sprite.py <file.RLE> <out.png> [palette 0-7]

Format (from FUN_00480cd0 / FUN_00481100 in Battlecry II.exe):
  0x0000 char[2]   "RL" or "RS"
  0x0002 u32       pixel stream size
  0x0006 i16, i16  width, height
  0x000a u16[8][256] eight RGB565 palettes (team colours)
  0x100a 12 bytes   unknown (two u32 table sizes + flags)
  0x1016 stream:   u32 row_offset[height], u32 second_table[height], rows
Row encoding (found by inspection): 0xFF 0xFF ends the row, 0xFF n skips n
transparent pixels, any other byte is a palette index.
"""
import struct
import sys
from pathlib import Path

from PIL import Image

HEADER = 2 + 0x1014


def rgb565(value: int):
    return ((value >> 11) & 0x1F) * 255 // 31, ((value >> 5) & 0x3F) * 255 // 63, (value & 0x1F) * 255 // 31


def decode(data: bytes, palette_index: int = 0) -> Image.Image:
    if data[:2] not in (b"RL", b"RS"):
        raise ValueError("not an RL/RS sprite")
    size, width, height = struct.unpack_from("<Ihh", data, 2)
    palette = [rgb565(v) for v in struct.unpack_from("<256H", data, 10 + palette_index * 512)]
    stream = data[HEADER:HEADER + size]
    offsets = struct.unpack_from(f"<{height}I", stream, 0)
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pixels = image.load()
    for y, start in enumerate(offsets):
        x, i = 0, start
        while i < len(stream):
            b = stream[i]
            if b == 0xFF:
                n = stream[i + 1]
                i += 2
                if n == 0xFF:
                    break
                x += n
                continue
            if x < width:
                pixels[x, y] = (*palette[b], 255)
            x += 1
            i += 1
    return image


def main() -> None:
    data = Path(sys.argv[1]).read_bytes()
    pal = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    decode(data, pal).save(sys.argv[2])


if __name__ == "__main__":
    main()
