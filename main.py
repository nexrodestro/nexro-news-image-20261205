#!/usr/bin/env python3
"""Validate the shipped entry.png and stage its exact bytes to the output dir.

Python 3.12+, standard library only. No network access. Deterministic:
the staged file is a byte-for-byte copy of entry.png, so repeated runs
produce identical output.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1 << 20
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_BIT_DEPTH = 8
# Colour type -> bytes per pixel (8-bit depth only).
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_chunks(data):
    """Yield (chunk_type, chunk_data) for each chunk after the signature."""
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("not a PNG file (bad signature)")
    pos = 8
    chunks = []
    while pos < len(data):
        if pos + 8 > len(data):
            fail("truncated chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            fail(f"truncated chunk {ctype!r}")
        payload = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail(f"bad CRC in chunk {ctype!r}")
        chunks.append((ctype, payload))
        pos = end
    if pos != len(data):
        fail("trailing bytes after IEND")
    return chunks


def validate(data):
    """Validate the PNG against the competition contract."""
    if len(data) > MAX_SIZE:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    chunks = read_chunks(data)
    if not chunks or chunks[0][0] != b"IHDR":
        fail("first chunk is not IHDR")
    ihdr = chunks[0][1]
    if len(ihdr) != 13:
        fail(f"IHDR is {len(ihdr)} bytes, expected 13")
    width, height, bit_depth, colour_type, compression, filter_method, interlace = (
        struct.unpack(">IIBBBBB", ihdr)
    )
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(f"image is {width}x{height}, expected 1024x1024")
    if bit_depth != EXPECTED_BIT_DEPTH:
        fail(f"bit depth is {bit_depth}, expected 8")
    if colour_type not in CHANNELS:
        fail(f"unsupported colour type {colour_type}")
    if compression != 0:
        fail(f"compression method is {compression}, expected 0")
    if filter_method != 0:
        fail(f"filter method is {filter_method}, expected 0")
    if interlace not in (0, 1):
        fail(f"interlace method is {interlace}, expected 0 or 1")
    if not any(ctype == b"IDAT" for ctype, _ in chunks):
        fail("no IDAT chunk found")
    if chunks[-1][0] != b"IEND":
        fail("last chunk is not IEND")
    idat = b"".join(payload for ctype, payload in chunks if ctype == b"IDAT")
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        fail(f"IDAT stream does not inflate: {exc}")
    expected_raw = height * (1 + width * CHANNELS[colour_type])
    if len(raw) != expected_raw:
        fail(f"inflated IDAT is {len(raw)} bytes, expected {expected_raw}")
    return width, height


def output_dir():
    """Resolve the output directory: $MAKEFUN_OUTPUT_DIR, else $OUTPUT_DIR,
    else argv[1], else /output."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return Path(value)
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    return Path("/output")


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        fail(f"entry.png not found next to main.py ({source})")
    data = source.read_bytes()
    width, height = validate(data)
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.png"
    target.write_bytes(data)
    print(f"staged {len(data)} bytes to {target} ({width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
