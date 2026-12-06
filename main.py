#!/usr/bin/env python3
"""Entry point: copy the bundled entry.png into the grader output directory.

Standard library only. Verifies the image is a whole PNG of at most
1024x1024 pixels and at most 1 MiB before writing it out, so the run is
deterministic and the gate's size rules are checked here first.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Read width/height from a PNG IHDR chunk; raise ValueError if malformed."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    length, ctype = struct.unpack(">I4s", data[8:16])
    if ctype != b"IHDR" or length != 13:
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB limit" % len(data),
              file=sys.stderr)
        return 1
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print("entry.png is %dx%d, over the 1024x1024 limit" % (width, height),
              file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (dst, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
