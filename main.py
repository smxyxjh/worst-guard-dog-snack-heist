"""Deliver the bundled guard-dog artwork to the expected output.

The source asset sits beside this script as ``entry.jpg``. Its bytes
are checked for the JPEG start/end markers before being copied
verbatim to ``/output/entry.png`` (the filename the entry expects).
"""

import sys
from pathlib import Path

JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"
MIN_JPEG_BYTES = 4
MAX_ENTRY_BYTES = 1_048_576


def load_artwork() -> bytes:
    """Return the raw artwork bytes, rejecting missing/truncated files."""
    asset = Path(__file__).resolve().with_name("entry.jpg")
    try:
        data = asset.read_bytes()
    except OSError as exc:
        raise SystemExit(f"cannot read artwork {asset}: {exc}") from exc
    if len(data) < MIN_JPEG_BYTES or not data.startswith(JPEG_SOI) or not data.endswith(JPEG_EOI):
        raise SystemExit(f"{asset} is not a complete JPEG ({len(data)} bytes)")
    if len(data) > MAX_ENTRY_BYTES:
        raise SystemExit(f"{asset} exceeds the 1 MiB entry limit ({len(data)} bytes)")
    return data


def deliver(data: bytes) -> Path:
    """Write the artwork to the entry output path and verify the size."""
    target = Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    if target.stat().st_size != len(data):
        raise SystemExit(f"short write to {target}: expected {len(data)} bytes")
    return target


if __name__ == "__main__":
    blob = load_artwork()
    deliver(blob)
    print(f"worst guard dog on duty: {len(blob)} bytes delivered")
    sys.exit(0)
