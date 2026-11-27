#!/usr/bin/env python3
"""news-image-20261127 v5: 27 Nov 2026 world news in one image.

The artwork ships pre-rendered as entry.png next to this file. The
program's only job is to deliver those exact bytes to the output
location the caller names, using nothing beyond the standard library:

  1. argv[1], when an argument is given;
  2. $MAKEFUN_OUTPUT_DIR, when it is set;
  3. /output, as a last resort.

A target that names an existing directory, or ends in a separator,
receives the file under its usual name, entry.png; any other target
is treated as the file path itself.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
FALLBACK_DIR = "/output"


def pick_target() -> str:
    """Resolve the destination file path from argv / env / fallback."""
    if len(sys.argv) > 1 and sys.argv[1]:
        return resolve_file(sys.argv[1])
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        # The variable names a directory by contract; only a target that
        # already ends in .png is taken as the file itself.
        if env_dir.endswith(".png"):
            return env_dir
        return os.path.join(env_dir, "entry.png")
    return resolve_file(FALLBACK_DIR)


def resolve_file(target: str) -> str:
    if os.path.isdir(target) or target.endswith(os.sep):
        return os.path.join(target, "entry.png")
    return target


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"error: pre-rendered image missing: {SOURCE}", file=sys.stderr)
        return 1
    dest = pick_target()
    parent = os.path.dirname(dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    # Verify the delivered bytes are the shipped bytes, not a partial copy.
    if os.path.getsize(dest) != os.path.getsize(SOURCE) or digest(dest) != digest(SOURCE):
        print(f"error: copied file does not match {SOURCE}", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


def digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


if __name__ == "__main__":
    sys.exit(main())
