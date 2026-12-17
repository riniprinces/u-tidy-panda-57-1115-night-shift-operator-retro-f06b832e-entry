#!/usr/bin/env python3
"""Emit the Night Shift Operator mission-patch illustration.

The artwork ships in this repository as entry.png: a circular
retro-futuristic patch showing a cream-helmeted autonomous operator
with a glowing amber visor eye, teal headset, crescent moon, stars
and an orbital ring, lettered NIGHT SHIFT / OPERATOR.

This program validates the bundled PNG and streams it, in chunks,
to /output/entry.png where the harness gate and judge read it.
Only the Python standard library is used; no network, no Pillow.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "entry.png")
DESTINATIONS = ("/output/entry.png", os.path.join("output", "entry.png"))
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK = 65536
MAX_BYTES = 1048576  # gate cap: 1 MiB


def load_artwork(path):
    """Read the bundled image and check it against the gate caps."""
    with open(path, "rb") as handle:
        payload = handle.read()
    if payload[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise ValueError("entry.png does not carry a PNG signature")
    if len(payload) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(payload)} bytes, over the 1 MiB cap")
    return payload


def emit(payload, destination):
    """Write payload to destination atomically via a temp sibling."""
    folder = os.path.dirname(destination) or "."
    os.makedirs(folder, exist_ok=True)
    temporary = destination + ".tmp"
    digest = hashlib.sha256()
    with open(temporary, "wb") as handle:
        for offset in range(0, len(payload), CHUNK):
            block = payload[offset : offset + CHUNK]
            digest.update(block)
            handle.write(block)
    os.replace(temporary, destination)
    return digest.hexdigest()


def run():
    try:
        payload = load_artwork(ARTWORK)
    except (OSError, ValueError) as problem:
        print(f"artwork check failed: {problem}", file=sys.stderr)
        return 1
    failures = []
    for destination in DESTINATIONS:
        try:
            checksum = emit(payload, destination)
        except OSError as problem:
            failures.append(f"{destination}: {problem}")
            continue
        print(f"wrote {destination} ({len(payload)} bytes, sha256 {checksum})")
        return 0
    print("no destination writable: " + "; ".join(failures), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(run())
