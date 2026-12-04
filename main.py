#!/usr/bin/env python3
"""Write the 4 December 2026 world-news image to /output/entry.png.

The image (news.png) is held in this repository; this program copies
it byte-for-byte to the output path, so repeated runs write the
identical bytes. No network access, no clock, no randomness.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "news.png")
    target = "/output/entry.png"
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    print("wrote %s (%d bytes)" % (target, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
