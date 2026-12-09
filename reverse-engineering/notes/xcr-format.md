# `.xcr` archive format (WBC2)

Status: **solved**. Implemented in `scripts/xcr_tool.py` and `scripts/cipher.py`,
covered by `scripts/test_xcr.py`.

## Layout

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[20] | `xcr File 1.00` |
| 0x14 | u32 | entry count |
| 0x18 | u32 | total archive size |
| 0x1c | entry[count] | 0x214 bytes each |

Entry: `name[256]`, `build_path[256]` (e.g. `D:\War4\English\Army.cfg`),
`offset u32`, `size u32`, `unknown u32` (always 0), `checksum u32`,
`flag byte encoded`, `flag byte (unknown)`, 2 bytes padding.

Checksum = XOR of the 32-bit little-endian words of the stored bytes, last
word zero-padded (`FUN_004c6d60`).

## Cipher

Byte substitution. Table built at startup by `FUN_004c4850`:

```
state = 0x2d8
repeat: state = (state * 0x6255 + 0x3619) & 0xffff
        v = min((state << 8) // 0xffff, 255); skip if already used
encode table = values in order (DAT_00a932a8); decode = its inverse (DAT_00a933a8)
```

Encode `FUN_004c6f30`, decode `FUN_004c6ff0`, archive open `FUN_004c49e0`.
Verified: `System.xcr/Army.cfg` decodes byte-for-byte to `English/Army.cfg`.

## Which archives are encoded

Only `GameData.xcr` (`.arm` units, `.bui` buildings, `.ani` animations,
`.fea` features), `System.xcr` (`.cfg`), `Quest.xcr` `.dat` and
`Data/Data.xcr` `data.dat`. Images (`.bmp`, `.rle`), sounds (`.wav`),
terrain and `.gom` are stored plain.
