#!/usr/bin/env python3
"""Copy entry.png to the make.fun output directory.

The entry image is the original procedural illustration this repository
ships (drawn by draw.py with Pillow, deterministic, no network). This
program only copies it byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output) so the two runs make.fun performs always produce
identical bytes.

Usage:
    python3 main.py [--verify-only]

Options:
    --verify-only   Validate entry.png in place and exit without copying.
    --help, -h      Print this usage text and exit.

Exit codes: 0 on success, 2 on bad usage, 1 on a validation or I/O error.
Standard library only; no network access, no randomness, no clock.
"""

import hashlib
import os
import struct
import sys
import zlib

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_DIMENSION = 1024


def fail(message):
    """Print an error to stderr and exit with code 1."""
    print("main.py: error: " + message, file=sys.stderr)
    sys.exit(1)


def check_png(data):
    """Validate a PNG byte string against the competition gate.

    Returns (width, height) or raises ValueError. The gate the sealed
    scorer applies: a whole PNG, at most 1 MiB and 1024 by 1024 pixels.
    Checking here means a bad image fails loudly at build time instead
    of silently taking a 0 from the judge.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    if len(data) < 33:
        raise ValueError("file too short to hold an IHDR chunk")
    if data[8:12] != b"\x00\x00\x00\x0d" or data[12:16] != b"IHDR":
        raise ValueError("first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        raise ValueError("zero image dimension")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            "image is %dx%d, larger than the %dpx limit"
            % (width, height, MAX_DIMENSION)
        )
    if len(data) > MAX_BYTES:
        raise ValueError(
            "file is %d bytes, over the 1 MiB limit" % len(data))
    # Walk the chunk chain, checking each CRC, and require a proper IEND.
    offset = 8
    seen_iend = False
    while offset + 8 <= len(data):
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError("truncated %s chunk"
                             % chunk_type.decode("latin-1"))
        stored_crc = struct.unpack(
            ">I", data[offset + 8 + length:offset + 12 + length])[0]
        actual_crc = zlib.crc32(
            data[offset + 4:offset + 8 + length]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in %s chunk"
                             % chunk_type.decode("latin-1"))
        offset = end
        if chunk_type == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        raise ValueError("missing IEND chunk")
    if offset != len(data):
        raise ValueError("trailing bytes after IEND chunk")
    return width, height


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def parse_args(argv):
    """Parse the command line. Returns (verify_only, help_wanted).

    Raises ValueError with a message for any bad usage.
    """
    verify_only = False
    for arg in argv:
        if arg in ("--help", "-h"):
            return verify_only, True
        elif arg == "--verify-only":
            verify_only = True
        else:
            raise ValueError("unknown argument: %s" % arg)
    return verify_only, False


def main(argv):
    try:
        verify_only, help_wanted = parse_args(argv)
    except ValueError as exc:
        print("main.py: error: %s" % exc, file=sys.stderr)
        print("usage: python3 main.py [--verify-only]", file=sys.stderr)
        return 2
    if help_wanted:
        print(__doc__.strip())
        return 0

    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)
    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read %s: %s" % (SOURCE_NAME, exc))
    try:
        width, height = check_png(data)
    except ValueError as exc:
        fail("invalid %s: %s" % (SOURCE_NAME, exc))

    if verify_only:
        print("%s OK (%dx%d, %d bytes, sha256 %s)"
              % (SOURCE_NAME, width, height, len(data), sha256_hex(data)))
        return 0

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dest_path = os.path.join(output_dir, DEST_NAME)
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(dest_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail("cannot write %s: %s" % (dest_path, exc))
    try:
        with open(dest_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("cannot re-read %s: %s" % (dest_path, exc))
    if written != data:
        fail("written bytes differ from %s" % SOURCE_NAME)
    try:
        check_png(written)
    except ValueError as exc:
        fail("invalid %s after copy: %s" % (dest_path, exc))

    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (dest_path, width, height, len(data), sha256_hex(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
