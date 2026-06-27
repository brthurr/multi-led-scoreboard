# Phase notes

Running log of decisions and status per phase. See README.md for the
phase definitions and exit criteria.

## Phase 0 — Bench test
- Status: not started (needs real hardware)
- `scripts/install.sh` and `tools/bench_test.py` are written and ready
  to run once panels are wired.

## Phase 1 — Core rendering pipeline
- Status: scaffolded
- `src/matrix.py`, `src/renderers/base.py`, `src/renderers/ticker.py`,
  `src/main.py` are in place with a working scroll engine against
  placeholder/static cards (`build_text_card`). Needs validation on
  real hardware once Phase 0 is done.

## Phase 2 — Live data per league
- Status: scaffolded
- One client per league in `src/data/`, normalizing into the shared
  `Game`/`Team` model (`src/data/models.py`). NHL/MLB hit their native
  APIs directly; NFL/NBA/NCAA share `src/data/_espn.py`. All of these
  rely on undocumented public endpoints used by the upstream reference
  projects - re-verify field names against live traffic before
  trusting them in production.

## Phase 3 — Identity & visuals
- Status: not started
- Favorite-team highlighting exists at the data layer
  (`Team.is_favorite`, `Game.has_favorite`) and is reflected as a
  border in `build_game_card`, but logo compositing is not implemented
  yet - see `assets/logos/README.md`.

## Phase 4 — Odds/spread + idle screen + polish
- Status: scaffolded (interfaces only)
- `src/data/odds.py` has the `OddsProvider` interface and a
  `NullOddsProvider`; no real provider wired in yet pending a chosen
  odds API + key.
- `src/data/weather.py` has a working OpenWeatherMap client.
- `src/renderers/idle.py` renders clock + weather; `src/main.py` swaps
  to it when there are no games at all, and re-checks for live games
  every ~5s while idle.
- Not yet done: live > upcoming/recent > idle priority weighting,
  fair interleaving across leagues, 24h soak test.
