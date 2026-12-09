"""Byte-substitution cipher used by WBC2 .xcr archives.

Reverse-engineered from Battlecry II.exe:
  FUN_004c4850  builds the tables (16-bit LCG, seed 0x2d8)
  FUN_004c6f30  encodes with ENCODE (DAT_00a932a8)
  FUN_004c6ff0  decodes with DECODE (DAT_00a933a8)
"""


def _build_tables():
    encode = []
    seen = set()
    state = 0x2D8
    while len(encode) < 256:
        state = (state * 0x6255 + 0x3619) & 0xFFFF
        value = min((state << 8) // 0xFFFF, 0xFF)
        if value in seen:
            continue
        seen.add(value)
        encode.append(value)
    decode = [0] * 256
    for plain, cipher in enumerate(encode):
        decode[cipher] = plain
    return bytes(encode), bytes(decode)


ENCODE, DECODE = _build_tables()


def decode(data: bytes) -> bytes:
    return data.translate(DECODE)


def encode(data: bytes) -> bytes:
    return data.translate(ENCODE)


def checksum(data: bytes) -> int:
    """XOR of little-endian 32-bit words, last word zero-padded (FUN_004c6d60)."""
    value = 0
    for i in range(0, len(data), 4):
        value ^= int.from_bytes(data[i:i + 4].ljust(4, b"\0"), "little")
    return value
