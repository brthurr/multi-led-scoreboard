"""NCAA client backed by ESPN's site scoreboard API, covering whichever
sub-sports are listed in config["leagues"]["ncaa"]["sports"]
(college-football and/or men's college basketball). Snapshots from each
configured sport are merged into one LeagueSnapshot tagged "ncaa".
"""

from __future__ import annotations

from datetime import date, datetime, timezone

from src.data._espn import fetch_espn_snapshot
from src.data.base_client import LeagueClient
from src.data.models import LeagueSnapshot

_ESPN_PATHS = {
    "football": ("football", "college-football"),
    "basketball": ("basketball", "mens-college-basketball"),
}


class NCAAClient(LeagueClient):
    league = "ncaa"

    def __init__(self, favorite_teams: list[str], sports: list[str] | None = None):
        super().__init__(favorite_teams)
        self.sports = sports or ["football"]

    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        games = []
        for sport_key in self.sports:
            sport, espn_league = _ESPN_PATHS[sport_key]
            snapshot = fetch_espn_snapshot(sport, espn_league, self.league, self.favorite_teams)
            games.extend(snapshot.games)

        return LeagueSnapshot(
            league=self.league,
            games=games,
            fetched_at_utc=datetime.now(timezone.utc).isoformat(),
        )
