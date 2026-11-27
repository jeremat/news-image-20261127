"""Copy the finished 27 November front page to the grader's output folder.

draw_news.py renders entry.png (1024 by 1024 pixels, deterministic). This
entrypoint only moves those exact bytes to MAKEFUN_OUTPUT_DIR, or /output
when that variable is unset. Standard library only, no network access, and
every run writes identical bytes because the source file never changes.
"""

import os
import shutil
from pathlib import Path

ENTRY = Path(__file__).resolve().parent / "entry.png"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(ENTRY, target)
    return target


if __name__ == "__main__":
    main()
