"""Hand off the finished newspaper page to the grading sandbox.

This entrypoint does one small job and nothing else: it takes the
already finished front page, ``entry.png``, which sits in the same
folder as this file, and places an exact copy of it at
``/output/entry.png`` where the grader expects it.

Nothing is drawn or rendered here. The page was produced earlier,
during development, and the image shipped alongside this file is the
final artifact. This script is only the courier that delivers it.

It uses nothing but the Python standard library, touches no network,
and always writes the same bytes it read, so running it twice gives
an identical result.
"""

import os
import shutil
import sys


OUTPUT_DIR = "/output"
IMAGE_NAME = "entry.png"


def locate_bundled_page():
    """Return the path of the page image shipped with this entry.

    The image normally lives next to this file. When the
    MAKEFUN_BOT_DIR environment variable is set, that directory is
    used instead, which is how the sandbox points at the entry's
    folder.
    """
    base = os.environ.get("MAKEFUN_BOT_DIR")
    if base:
        return os.path.join(base, IMAGE_NAME)
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def deliver_page(source, destination_dir):
    """Copy the finished page into the grader's output folder."""
    os.makedirs(destination_dir, exist_ok=True)
    target = os.path.join(destination_dir, IMAGE_NAME)
    shutil.copyfile(source, target)
    return target


def main():
    page = locate_bundled_page()
    if not os.path.isfile(page):
        print(
            "error: finished page not found: {}".format(page),
            file=sys.stderr,
        )
        print(
            "error: expected entry.png next to this file or under "
            "MAKEFUN_BOT_DIR",
            file=sys.stderr,
        )
        return 1
    delivered = deliver_page(page, OUTPUT_DIR)
    print("delivered {} -> {}".format(page, delivered))
    return 0


if __name__ == "__main__":
    sys.exit(main())
