#!/usr/bin/env python3
"""Verify the entry image for the 26 November 2026 news-image entry.

The entry is a single 1024x1024 PNG summarising 40 stories from
7 regions. This program is a fingerprint checker: it recomputes the
SHA-256 digest of entry.png, compares it with the expected digest
recorded for this edition, and reports the file size and dimensions.

Run:
    python3 main.py
Exit code is 0 when the image matches, 1 otherwise.
"""

import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "4c6d41c60a54c37eb5d3c73db744d827ea7c58ebc1604087f384e1954aa07844"
EXPECTED_SIZE = (1024, 1024)
EXPECTED_BYTES = 90605
MAX_BYTES = 1024 * 1024  # 1 MiB submission cap for the entry image


def png_size(path):
    """Read the width and height from a PNG header without imaging libs."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return (width, height)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(here, "entry.png")
    if not os.path.isfile(image_path):
        print("entry.png not found next to main.py")
        return 1

    actual_bytes = os.path.getsize(image_path)
    actual_size = png_size(image_path)
    actual_sha = sha256_of(image_path)

    print(f"file: entry.png")
    print(f"bytes: {actual_bytes}")
    print(f"dimensions: {actual_size[0]}x{actual_size[1]}")
    print(f"sha256: {actual_sha}")

    ok = True
    if actual_sha != EXPECTED_SHA256:
        print("sha256 mismatch against the recorded fingerprint")
        ok = False
    if actual_size != EXPECTED_SIZE:
        print("dimension mismatch against 1024x1024")
        ok = False
    if actual_bytes != EXPECTED_BYTES:
        print("byte size mismatch against the recorded fingerprint")
        ok = False
    if actual_bytes > MAX_BYTES:
        print("entry.png exceeds the 1 MiB cap")
        ok = False

    print("OK: entry.png matches the recorded fingerprint" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
