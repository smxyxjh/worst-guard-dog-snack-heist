"""Guard dog image delivery entry.

Copies the bundled entry.jpg byte for byte to /output/entry.png.
The image bytes are never decoded, resized, or re-encoded: the
delivery step only validates the source and writes it unchanged.
"""

from __future__ import annotations

import sys
from pathlib import Path

SOURCE_NAME = "entry.jpg"
OUTPUT_PATH = Path("/output/entry.png")
MAX_BYTES = 1024 * 1024  # Delivery limit: strictly under 1 MiB.
CHUNK_BYTES = 64 * 1024


def source_path() -> Path:
    """Return the entry.jpg sitting beside this script."""
    return Path(__file__).resolve().parent / SOURCE_NAME


def validate_source(path: Path) -> int:
    """Check the named source exists, is non-empty, and fits the limit."""
    if path.name != SOURCE_NAME or not path.is_file():
        raise FileNotFoundError(f"source image not found: {path}")
    size = path.stat().st_size
    if size <= 0 or size >= MAX_BYTES:
        raise ValueError(f"source must be 1..{MAX_BYTES - 1} bytes, got {size}")
    return size


def copy_unchanged(source: Path, destination: Path) -> int:
    """Stream the source bytes to the destination, counting them."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with source.open("rb") as reader, destination.open("wb") as writer:
        while True:
            chunk = reader.read(CHUNK_BYTES)
            if not chunk:
                break
            writer.write(chunk)
            written += len(chunk)
            if written >= MAX_BYTES:
                raise ValueError(f"image grew past the {MAX_BYTES}-byte limit")
    return written


def deliver(source: Path, destination: Path) -> int:
    """Validate, copy, and confirm the delivered byte count."""
    expected = validate_source(source)
    written = copy_unchanged(source, destination)
    if written != expected:
        destination.unlink(missing_ok=True)
        raise OSError(f"delivered {written} bytes but source has {expected}")
    if not destination.is_file() or destination.stat().st_size != written:
        raise OSError(f"output image was not written correctly: {destination}")
    return written


def main() -> int:
    """Deliver the image and print how many bytes were written."""
    try:
        delivered = deliver(source_path(), OUTPUT_PATH)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Delivered {delivered} bytes to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
