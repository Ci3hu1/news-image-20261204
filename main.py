#!/usr/bin/env python3
"""Write the verified front page to the entry output path.

Reads entry.png next to this script, checks that it is the expected
1024x1024 PNG (signature, dimensions, size and SHA-256 digest), then
copies the verified bytes to the output path. Pure standard library,
no network; running it twice writes identical bytes.

Output resolution (the grader's repo is read-only, its /output is
writable): $MAKEFUN_OUTPUT_DIR/entry.png first, then /output/entry.png,
then output.png next to this script. An explicit --output wins.

    python3 main.py               # writes to the resolved output path
    python3 main.py --output x.png
    python3 main.py --check       # verify data, write nothing
"""

import argparse
import hashlib
import os
import struct
import sys

SOURCE_NAME = "entry.png"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
EXPECTED_DIGEST = "e1cde71238964bc5a7187b8ddf67a217648385abf2bdf40fedfe7fb00fef6268"
EXPECTED_SIZE = 283995

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def resolve_output():
    """Pick the first writable output location, best first."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    candidates = []
    if env_dir:
        candidates.append(os.path.join(env_dir, "entry.png"))
    candidates.append("/output/entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here, "output.png"))
    for path in candidates:
        parent = os.path.dirname(path)
        try:
            os.makedirs(parent, exist_ok=True)
            with open(path, "wb"):
                pass
            os.unlink(path)
            return path
        except OSError:
            continue
    return candidates[-1]


def verify(data):
    if len(data) > MAX_BYTES:
        fail("%s is %d bytes, over the %d-byte limit"
             % (SOURCE_NAME, len(data), MAX_BYTES))
    if data[:8] != PNG_MAGIC:
        fail("%s does not start with the PNG signature" % SOURCE_NAME)
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("%s is %dx%d, expected %dx%d"
             % (SOURCE_NAME, width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_DIGEST:
        fail("%s digest mismatch: got %s" % (SOURCE_NAME, digest))
    if len(data) != EXPECTED_SIZE:
        fail("%s is %d bytes, expected %d"
             % (SOURCE_NAME, len(data), EXPECTED_SIZE))
    return digest


def main():
    parser = argparse.ArgumentParser(
        description="Write the verified front page to an output PNG."
    )
    parser.add_argument(
        "--output",
        default=None,
        help="where to write the verified image "
             "(default: $MAKEFUN_OUTPUT_DIR/entry.png, "
             "then /output/entry.png, then output.png)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the bundled image and write nothing",
    )
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read %s: %s" % (source, exc))

    digest = verify(data)

    if args.check:
        print("ok: %s %dx%d %d bytes sha256 %s"
              % (SOURCE_NAME, EXPECTED_WIDTH, EXPECTED_HEIGHT,
                 len(data), digest))
        return

    target = args.output or resolve_output()
    parent = os.path.dirname(target)
    if parent:
        try:
            os.makedirs(parent, exist_ok=True)
        except OSError as exc:
            fail("cannot create %s: %s" % (parent, exc))
    try:
        with open(target, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail("cannot write %s: %s" % (target, exc))

    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("wrote %s but re-read bytes differ" % target)
    print("wrote %s (%d bytes, sha256 %s)" % (target, len(data), digest))


if __name__ == "__main__":
    main()
