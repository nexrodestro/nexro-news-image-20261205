#!/usr/bin/env python3
"""Stage the Saturday Gazette entry image for make.fun.

Reads entry.png next to this script, validates it thoroughly, then
writes the exact bytes to the output directory so the competition
harness can collect it. Deterministic: no clock, no randomness, no
network. The output is a byte-for-byte copy of the input.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_DEPTH = 8
SUPPORTED_COLOUR_TYPES = {0, 2, 3, 4, 6}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_chunks(data):
    """Yield (type, payload) for each PNG chunk, checking CRC32."""
    offset = len(PNG_MAGIC)
    while offset < len(data):
        if offset + 8 > len(data):
            fail("truncated chunk header")
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        ctype = data[offset + 4:offset + 8]
        start = offset + 8
        end = start + length
        if end + 4 > len(data):
            fail(f"truncated chunk {ctype!r}")
        payload = data[start:end]
        stored_crc = struct.unpack(">I", data[end:end + 4])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            fail(
                f"CRC mismatch in chunk {ctype.decode('latin-1')}: "
                f"stored {stored_crc:08x}, computed {actual_crc:08x}"
            )
        yield ctype, payload
        offset = end + 4
        if ctype == b"IEND":
            break


def parse_header(data):
    """Validate the PNG signature and IHDR; return (width, height)."""
    if len(data) < len(PNG_MAGIC) + 25:
        fail("file too short to be a PNG")
    if data[:len(PNG_MAGIC)] != PNG_MAGIC:
        fail("missing PNG signature")
    chunks = list(read_chunks(data))
    if not chunks or chunks[0][0] != b"IHDR":
        fail("first chunk is not IHDR")
    ihdr = chunks[0][1]
    if len(ihdr) != 13:
        fail(f"IHDR has wrong length: {len(ihdr)}")
    width, height, depth, colour, compression, filtering, interlace = struct.unpack(
        ">IIBBBBB", ihdr
    )
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(f"unexpected dimensions: {width}x{height}, need 1024x1024")
    if depth != EXPECTED_DEPTH:
        fail(f"unsupported bit depth: {depth}, need 8")
    if colour not in SUPPORTED_COLOUR_TYPES:
        fail(f"unsupported colour type: {colour}")
    if compression != 0 or filtering != 0:
        fail("unsupported compression or filter method")
    if interlace not in (0, 1):
        fail(f"unsupported interlace method: {interlace}")
    if chunks[-1][0] != b"IEND":
        fail("missing IEND chunk")
    return width, height


def summarise(data, width, height):
    """One-line human summary of the staged image."""
    digest = hashlib.sha256(data).hexdigest()
    kib = len(data) / 1024
    return (
        f"entry.png: {width}x{height}, {len(data)} bytes ({kib:.1f} KiB), "
        f"sha256 {digest[:16]}..."
    )


def pick_output_dir(argv):
    """Resolve the output directory in priority order."""
    for env in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(env)
        if value:
            return Path(value)
    if len(argv) > 1:
        return Path(argv[1])
    return Path("/output")


def main(argv):
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        fail(f"entry.png not found next to this script: {source}")
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    width, height = parse_header(data)
    out_dir = pick_output_dir(argv)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"staged {len(data)} bytes to {target}")
    print(f"dimensions: {width}x{height}")
    print(f"sha256: {digest}")
    print(summarise(data, width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
