# multi-led-scoreboard

A multi-league live scoreboard ticker for a chain of Adafruit 64×32 RGB LED
matrix panels, driven by a Raspberry Pi 3B. Covers NHL, MLB, NFL, NBA, and
NCAA (football + basketball), scrolling scores/logos across one long row,
highlighting favorite teams, showing odds/spread, and falling back to a
clock + weather idle screen when nothing is live.

Architecture and conventions borrow heavily from two existing community
projects — credit and thanks to both:

- [falkyre/nhl-led-scoreboard](https://github.com/falkyre/nhl-led-scoreboard)
- [MLB-LED-Scoreboard](https://github.com/MLB-LED-Scoreboard/mlb-led-scoreboard)

This repo generalizes their config-driven, per-league-API-client +
renderer pattern across multiple leagues feeding a single horizontal
ticker, instead of one league filling a square panel grid.

## Hardware target

- Raspberry Pi 3B
- N × Adafruit 64×32 RGB LED matrix panels, chained in series to form one
  long single-row display (e.g. 4 panels = 256×32, 6 panels = 384×32)
- Adafruit RGB Matrix Bonnet/HAT (or equivalent GPIO wiring) for panel
  control
- Driven via [hzeller/rpi-rgb-led-matrix](https://github.com/hzeller/rpi-rgb-led-matrix)
  (built from source; not pip-installable)
- Development/bench testing without hardware is supported via
  [RGBMatrixEmulator](https://github.com/ty-porter/RGBMatrixEmulator), a
  drop-in `rgbmatrix` replacement that renders to a desktop window/browser

## Phased plan

### Phase 0 — Bench test (no software features yet)
Goal: prove the physical chain and the rendering library work before any
scoreboard logic is written.
- Wire panels in a single chain (power + data) per Adafruit's panel
  guide; confirm chain order/orientation
- Build `rpi-rgb-led-matrix` from source on the Pi, including Python
  bindings (`scripts/install.sh`)
- Run the library's bundled demo (`led-image-viewer` / `demo`) against
  the full chain to validate `--led-cols`, `--led-chain`,
  `--led-gpio-mapping`, `--led-slowdown-gpio`, and brightness
- Run `tools/bench_test.py` from this repo: solid color fill, per-panel
  identifying gradient/index, and a scrolling text smoke test across the
  whole chain width
- Record the working hardware flags into `config/config.json` under
  `hardware` — every later phase reuses this config
- Exit criteria: no flicker/ghosting, correct panel order, scrolling text
  is legible edge-to-edge

### Phase 1 — Core rendering pipeline
- `src/matrix.py`: single entry point that constructs either a real
  `RGBMatrix` or the `RGBMatrixEmulator` based on `config.json`, so all
  later code is hardware-agnostic
- `src/renderers/base.py`: abstract renderer contract (`render(canvas)`,
  `duration`)
- `src/renderers/ticker.py`: a generic horizontal scrolling ticker that
  takes a list of "cards" (logo + text) and scrolls them continuously
  across the chain width — no league logic yet, just the scroll engine
- `src/main.py`: minimal loop that builds the matrix, runs the ticker
  with placeholder/static cards, handles SIGINT/SIGTERM cleanly
- Exit criteria: a static list of fake games scrolls smoothly end-to-end
  on real hardware at the configured refresh rate

### Phase 2 — Live data per league
- `src/data/base_client.py`: shared `Game`/`Team` data contract every
  league client returns, so the renderer never branches on league
- `src/data/nhl.py`, `mlb.py`, `nfl.py`, `nba.py`, `ncaa.py`: one client
  per league, each normalizing its upstream API into the shared `Game`
  model (live score, period/inning/quarter + clock, status)
- `src/data/cache.py`: TTL-based request cache so the ticker doesn't
  hammer upstream APIs every refresh
- `src/main.py` updated to poll enabled leagues on an interval and feed
  real `Game` objects into the ticker
- Exit criteria: a real in-progress game from at least one league
  appears correctly on the ticker, scores update on the next poll

### Phase 3 — Identity & visuals
- Team logo assets (`assets/logos/<league>/<team_code>.png`),
  pre-resized for panel height; `tools/fetch_logos.py` documents how to
  populate them (logos are not checked into this repo — see
  `assets/logos/README.md`)
- Favorite-team highlighting: configured favorite teams get a colored
  border/background and float to the front of the scroll order
  (pattern from nhl-led-scoreboard's `preferred_teams`)
- Per-league/team color theming pulled from `src/utils/color.py`
- Exit criteria: favorite teams are visually distinct and prioritized
  in the scroll without a code change (config-only)

### Phase 4 — Odds/spread + idle screen + polish
- `src/data/odds.py`: spread/moneyline lookup merged into each `Game`,
  rendered as a sub-line under the score card
- `src/renderers/idle.py`: clock + weather screen shown whenever no
  game in any enabled league is live (or during configured off-hours)
- `src/data/weather.py`: current conditions + short forecast for a
  configured location
- Rotation/priority rules: live games > upcoming/recent games > idle
  screen; multiple leagues interleaved fairly in the scroll
- Exit criteria: 24-hour unattended soak test with no crashes, idle
  screen takes over correctly during dead air, odds shown for games
  that have a line

Later/parallel work (not gating the phases above): standings board,
network-outage handling, OTA config reload, web-based config UI.

## Directory structure

```
multi-led-scoreboard/
├── README.md
├── requirements.txt          # runtime deps (Pi)
├── requirements-dev.txt      # + RGBMatrixEmulator, pytest for dev machines
├── .gitignore
├── config/
│   └── config.json.sample    # copy to config.json and edit
├── scripts/
│   └── install.sh            # Pi bootstrap: apt deps, build rpi-rgb-led-matrix
├── tools/
│   ├── bench_test.py         # Phase 0 hardware smoke test
│   └── fetch_logos.py        # helper for populating assets/logos/
├── src/
│   ├── main.py               # entry point / main loop
│   ├── config.py             # config.json loader + validation
│   ├── matrix.py             # RGBMatrix / emulator factory
│   ├── data/
│   │   ├── base_client.py    # shared Game/Team/Odds contract
│   │   ├── nhl.py
│   │   ├── mlb.py
│   │   ├── nfl.py
│   │   ├── nba.py
│   │   ├── ncaa.py
│   │   ├── odds.py
│   │   ├── weather.py
│   │   └── cache.py
│   ├── renderers/
│   │   ├── base.py
│   │   ├── ticker.py         # scrolling scores+logos+odds
│   │   └── idle.py           # clock + weather screen
│   └── utils/
│       ├── color.py
│       └── logging.py
├── assets/
│   ├── fonts/                # BDF fonts (e.g. from rpi-rgb-led-matrix)
│   └── logos/{nhl,mlb,nfl,nba,ncaa}/   # team logo PNGs (not committed)
├── docs/
│   └── phase-notes.md        # running notes/decisions per phase
└── tests/
    ├── test_config.py
    └── test_models.py
```

## Configuration

Copy `config/config.json.sample` to `config/config.json` and edit:

- `hardware`: panel chain geometry and `rpi-rgb-led-matrix` flags
  (`rows`, `cols`, `chain_length`, `parallel`, `hardware_mapping`,
  `gpio_slowdown`, `brightness`, `pwm_bits`)
- `leagues`: enable/disable each league and list favorite teams per
  league
- `location`: lat/lon or city for the weather idle screen
- `weather.api_key`, `odds.api_key`: third-party API keys (keep
  `config.json` out of git — it's gitignored)
- `rotation`: poll interval, scroll speed, idle-screen trigger rules

## Development without hardware

Install `requirements-dev.txt` and set `"emulator": true` in
`config/config.json`'s `hardware` block — `src/matrix.py` will load
`RGBMatrixEmulator` instead of `rgbmatrix`, rendering to a browser
window so the full pipeline can be developed off-Pi.

## Status

Scaffolding stage — directory structure, interfaces, and Phase 0/1
tooling are in place. See `docs/phase-notes.md` for current progress.
