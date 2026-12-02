#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry program (program/v1, Python 3.13).

Writes one AI-generated kitten picture to /output/entry.png.

The picture itself was AI-generated during the build session (a tiny
cream-and-ginger kitten in a sunny garden, a small orange butterfly resting
on its nose, golden-hour light) and is shipped with this repository as
entry.jpg. This program is pure Python standard library: it validates the
shipped image against the competition gate (a whole JPEG, at most
1,048,576 bytes, at most 1024 by 1024 pixels) and writes it out as
/output/entry.png, which the gate accepts as a whole PNG or JPEG.

Usage:
    python3 main.py            # writes /output/entry.png
    python3 main.py <path>     # local test: write to <path> instead
"""

import os
import sys

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

# JPEG segment markers that carry the frame dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data):
    """Return (width, height) of a JPEG byte string, pure stdlib."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG: expected a marker at offset %d" % pos)
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = (data[pos + 2] << 8) | data[pos + 3]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError("corrupt JPEG: bad segment length")
        if marker in SOF_MARKERS:
            # SOF segment: [precision:1][height:2][width:2][components:1]...
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        pos += 2 + seg_len
    raise ValueError("no SOF marker found in JPEG")


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    out = argv[1] if len(argv) > 1 else "/output/entry.png"

    with open(src, "rb") as fh:
        data = fh.read()

    if len(data) > MAX_BYTES:
        print("FAIL: entry.jpg is %d bytes, over the %d-byte cap"
              % (len(data), MAX_BYTES), file=sys.stderr)
        return 1
    if data[-2:] != b"\xff\xd9":
        print("FAIL: entry.jpg is truncated (missing EOI marker)",
              file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("FAIL: entry.jpg is %dx%d, over the %dx%d cap"
              % (width, height, MAX_DIMENSION, MAX_DIMENSION),
              file=sys.stderr)
        return 1

    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)

    print("wrote %s (%dx%d JPEG, %d bytes)" % (out, width, height, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
