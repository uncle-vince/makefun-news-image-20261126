"""Write the 26 November 2026 world-news image to /output/entry.png.

The image is baked into the repository as entry.png. This program copies
it to the output path, then verifies the copy byte for byte: it checks the
SHA-256 fingerprint and the PNG header dimensions (1024x1024) before it
reports success, so a truncated or corrupted copy can never pass silently.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DESTINATION = "/output/entry.png"

EXPECTED_SHA256 = "4c6d41c60a54c37eb5d3c73db744d827ea7c58ebc1604087f384e1954aa07844"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576  # the competition's 1 MiB file-size cap


def fingerprint(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_size(path):
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    size = os.path.getsize(DESTINATION)
    if size > MAX_BYTES:
        print("file too large: %d bytes exceeds the %d cap" % (size, MAX_BYTES))
        return 1
    copied = fingerprint(DESTINATION)
    if copied != EXPECTED_SHA256:
        print("sha256 mismatch: got %s, expected %s" % (copied, EXPECTED_SHA256))
        return 1
    width, height = png_size(DESTINATION)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("size mismatch: got %dx%d" % (width, height))
        return 1
    print("wrote %s (%d bytes, sha256 %s, %dx%d)" % (
        DESTINATION,
        os.path.getsize(DESTINATION),
        copied,
        width,
        height,
    ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
