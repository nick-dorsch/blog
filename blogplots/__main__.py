"""Regenerate post figures: ``uv run python -m blogplots [slug ...]``.

With no arguments every post's ``figures.py`` is run.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

POSTS = Path(__file__).resolve().parent.parent / "src" / "content" / "posts"


def main(slugs: list[str]) -> int:
    scripts = (
        [POSTS / slug / "figures.py" for slug in slugs]
        if slugs
        else sorted(POSTS.glob("*/figures.py"))
    )
    failed = []
    for script in scripts:
        if not script.exists():
            print(f"no figures.py for {script.parent.name}", file=sys.stderr)
            failed.append(script.parent.name)
            continue
        print(f"== {script.parent.name}")
        result = subprocess.run([sys.executable, str(script)], cwd=script.parent)
        if result.returncode != 0:
            failed.append(script.parent.name)
    if failed:
        print(f"failed: {', '.join(failed)}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
