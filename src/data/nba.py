"""NBA client backed by ESPN's site scoreboard API. See _espn.py for the
shared parsing logic and its caveats (undocumented endpoint).
"""

from __future__ import annotations

from datetime import date

from src.data._espn import fetch_espn_snapshot
from src.data.base_client import LeagueClient
from src.data.models import LeagueSnapshot


class NBAClient(LeagueClient):
    league = "nba"

    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        return fetch_espn_snapshot("basketball", "nba", self.league, self.favorite_teams)
