"""news-image-20261129 -- Sum up 29 November's world news in one image.

The entry program copies the front-page image drawn in this session
(candidate-a.png: a newspaper front page for Sunday, 29 November 2026,
masthead "THE WORLD IN ONE DAY", lead story Taiwan's nuclear referendum)
to the grader's output directory as entry.png.

Standard library only; no network; deterministic -- every run writes the
same bytes, because the image is copied verbatim and never redrawn.
"""

import hashlib
import os
import sys
from pathlib import Path

IMAGE_NAME = "candidate-a.png"
OUTPUT_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def validate(data):
    """Run every gate check on the image bytes; raise on the first failure.

    Returns the (width, height) read from the PNG header when all checks
    pass, so the caller can report the image size.
    """
    if len(data) < 24:
        raise ValueError("image is too short to be a whole PNG")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("image is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError("image is larger than 1 MiB")
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width < 1 or height < 1:
        raise ValueError("image has a zero side")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("image is larger than 1024x1024")
    return width, height


def check_gate(data):
    """Gate wrapper kept for the entry point: validate, then confirm."""
    width, height = validate(data)
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    data = source.read_bytes()
    width, height = check_gate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / OUTPUT_NAME
    target.write_bytes(data)
    written = target.read_bytes()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        raise ValueError("written bytes differ from the source image")
    print("wrote %s (%dx%d, %d bytes)" % (target, width, height, len(written)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
