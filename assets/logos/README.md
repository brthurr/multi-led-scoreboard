# Team logos

Not checked into this repo (copyrighted assets, and `.gitignore` excludes
image files here besides `.gitkeep`).

To populate:

1. Source PNG logos yourself for each team you care about (league media
   kits, your own assets, etc).
2. Name each file `<TEAM_CODE>.png` matching the `code` your league
   client returns (e.g. `src/data/nhl.py`'s `abbrev` field) -
   `assets/logos/nhl/DAL.png`, `assets/logos/mlb/TEX.png`, etc.
3. Either copy them in directly, or write a
   `tools/logos_manifest.json` and run `tools/fetch_logos.py` to fetch
   and auto-resize them to panel height.

`src/renderers/ticker.py`'s `build_game_card` (Phase 3) looks up logos
by league + code; a missing file should fall back to a plain colored
block rather than crashing.
