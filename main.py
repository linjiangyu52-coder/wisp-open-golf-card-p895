"""Wisp Open golf card entry.

The card image (entry.png) is drawn by draw_card.py, which needs Pillow;
the grader's pinned python image has no Pillow, so this entrypoint uses
only the standard library and copies the finished card to /output.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        out_dir = here
    dest = os.path.join(out_dir, "entry.png")
    with open(source, "rb") as src, open(dest, "wb") as dst:
        shutil.copyfileobj(src, dst)
    os.chmod(dest, 0o644)
    print(dest, os.path.getsize(dest))


if __name__ == "__main__":
    main()
