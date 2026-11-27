#!/usr/bin/env python3
"""news-image-20261127 v5 entrypoint.

Copies the pre-rendered front page (entry.png, bundled in this repo) to
$MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy byte for byte.
Standard library only: no Pillow, no system fonts, no network.
"""
import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "322d7f54f5e8f9506b2fe7e2114e741c702c2954f1feb60c495826a1232217dd"
EXPECTED_BYTES = 207041
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        data = fh.read()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        print("dimensions mismatch: got %dx%d, want 1024x1024"
              % (width, height), file=sys.stderr)
        return 1
    if len(data) != EXPECTED_BYTES:
        print("size mismatch: got %d, want %d" % (len(data), EXPECTED_BYTES),
              file=sys.stderr)
        return 1
    if digest(data) != EXPECTED_SHA256:
        print("sha256 mismatch for entry.png", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)
    with open(target, "rb") as fh:
        written = fh.read()
    if digest(written) != EXPECTED_SHA256:
        print("sha256 mismatch after copy", file=sys.stderr)
        return 1
    print("entry.png written to %s (%d bytes, sha256 %s)"
          % (target, len(written), EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
