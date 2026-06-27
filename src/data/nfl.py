"""NFL client backed by ESPN's site scoreboard API. See _espn.py for the
shared parsing logic and its caveats (undocumented endpoint).
"""

from __future__ import annotations

from datetime import date

from src.data._espn import fetch_espn_snapshot
from src.data.base_client import LeagueClient
from src.data.models import LeagueSnapshot


class NFLClient(LeagueClient):
    league = "nfl"

    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        # ESPN's scoreboard endpoint returns the current/upcoming slate by
        # default; `on_date` filtering can be added via the `dates` query
        # param once Phase 2 needs historical lookups.
        return fetch_espn_snapshot("football", "nfl", self.league, self.favorite_teams)
