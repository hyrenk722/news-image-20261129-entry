"""news-image-20261129 -- Sum up 29 November's world news in one image.

The entry program copies the front-page image drawn in this session
(candidate-c.png: a newspaper front page for Sunday, 29 November 2026,
masthead "THE WORLD IN ONE DAY", lead story Taiwan's nuclear referendum,
plus a WORLD BRIEFS grid of 14 more verified dated stories)
to the grader's output directory as entry.png.

Standard library only; no network; deterministic -- every run writes the
same bytes, because the image is copied verbatim and never redrawn.
"""

import hashlib
import os
import sys
import zlib
from pathlib import Path

IMAGE_NAME = "candidate-c.png"
OUTPUT_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def check_png(data):
    """Run every gate check on the image bytes; raise on the first failure.

    Checks the size cap first, then the PNG signature and the IHDR header,
    then walks every chunk: each chunk must end inside the file, its CRC
    must match, and the file must end with IEND and nothing after it.
    Returns the (width, height) read from the PNG header when all checks
    pass, so the caller can report the image size.
    """
    if len(data) > MAX_BYTES:
        raise ValueError("image is larger than 1 MiB")
    if len(data) < 24:
        raise ValueError("image is too short to be a whole PNG")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("image is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    if int.from_bytes(data[8:12], "big") != 13:
        raise ValueError("IHDR chunk has the wrong length")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width < 1 or height < 1:
        raise ValueError("image has a zero side")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("image is larger than 1024x1024")
    pos = 8
    seen_iend = False
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("PNG chunk runs past the end of the file")
        crc_stored = int.from_bytes(data[pos + 8 + length:end], "big")
        crc_actual = zlib.crc32(data[pos + 4:pos + 8 + length]) & 0xFFFFFFFF
        if crc_stored != crc_actual:
            raise ValueError("PNG chunk has a bad CRC")
        if ctype == b"IEND":
            if end != len(data):
                raise ValueError("trailing data after IEND")
            seen_iend = True
            break
        pos = end
    if not seen_iend:
        raise ValueError("PNG has no IEND chunk")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("image is larger than 1 MiB")
    data = source.read_bytes()
    width, height = check_png(data)
    out_dir = Path((os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    if not out_dir.is_dir():
        raise ValueError("output path is not a directory: %s" % out_dir)
    target = out_dir / OUTPUT_NAME
    target.write_bytes(data)
    written = target.read_bytes()
    if len(written) != len(data):
        raise ValueError("written bytes differ in length from the source image")
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        raise ValueError("written bytes differ from the source image")
    print("wrote %s (%dx%d, %d bytes)" % (target, width, height, len(written)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
