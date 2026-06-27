#!/usr/bin/env python3
"""Phase 3 helper: populates assets/logos/<league>/<code>.png from a
manifest you provide - this script does not embed or guess any logo
URLs itself (team logos are copyrighted; source them yourself, e.g.
from each league's media kit or your own assets).

Manifest format (tools/logos_manifest.json, not committed):
{
  "nhl": {"DAL": "/path/or/https://...DAL.png"},
  "mlb": {"TEX": "https://...TEX.png"}
}

Usage:
    python3 tools/fetch_logos.py tools/logos_manifest.json
"""

from __future__ import annotations

import json
import shutil
import sys
import urllib.request
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "logos"
TARGET_SIZE = (32, 32)  # resized to fit panel height; adjust per layout


def fetch_one(source: str, dest: Path) -> None:
    if source.startswith("http://") or source.startswith("https://"):
        with urllib.request.urlopen(source) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
    else:
        shutil.copy(source, dest)

    try:
        from PIL import Image

        with Image.open(dest) as img:
            img.convert("RGBA").resize(TARGET_SIZE).save(dest)
    except ImportError:
        print(f"  (Pillow not installed - skipped resize for {dest.name})")


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    manifest_path = Path(sys.argv[1])
    manifest = json.loads(manifest_path.read_text())

    for league, teams in manifest.items():
        league_dir = ASSETS_DIR / league
        league_dir.mkdir(parents=True, exist_ok=True)
        for code, source in teams.items():
            dest = league_dir / f"{code}.png"
            print(f"{league}/{code} <- {source}")
            fetch_one(source, dest)

    print("Done.")


if __name__ == "__main__":
    main()
