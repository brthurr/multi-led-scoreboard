"""MLB client. Uses the public MLB Stats API schedule endpoint (the same
data source MLB-LED-Scoreboard is built on).

Phase 2 stub: linescore inning/outs detail is approximate - revisit once
testing against real live games.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import requests

from src.data.base_client import LeagueClient
from src.data.models import Game, GameStatus, LeagueSnapshot, Team

SCHEDULE_URL = "https://statsapi.mlb.com/api/v1/schedule"

_STATE_MAP = {
    "In Progress": GameStatus.LIVE,
    "Live": GameStatus.LIVE,
    "Final": GameStatus.FINAL,
    "Game Over": GameStatus.FINAL,
    "Postponed": GameStatus.POSTPONED,
    "Scheduled": GameStatus.SCHEDULED,
    "Pre-Game": GameStatus.SCHEDULED,
    "Warmup": GameStatus.SCHEDULED,
}


class MLBClient(LeagueClient):
    league = "mlb"

    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        day = on_date or date.today()
        params = {"sportId": 1, "date": day.strftime("%m/%d/%Y"), "hydrate": "linescore"}
        resp = requests.get(SCHEDULE_URL, params=params, timeout=10)
        resp.raise_for_status()
        payload = resp.json()

        games = []
        for day_entry in payload.get("dates", []):
            for raw in day_entry.get("games", []):
                games.append(self._parse_game(raw))

        snapshot = LeagueSnapshot(
            league=self.league,
            games=games,
            fetched_at_utc=datetime.now(timezone.utc).isoformat(),
        )
        return self._mark_favorites(snapshot)

    @staticmethod
    def _parse_game(raw: dict) -> Game:
        teams = raw["teams"]
        status_text = raw.get("status", {}).get("detailedState", "Scheduled")
        status = _STATE_MAP.get(status_text, GameStatus.SCHEDULED)

        linescore = raw.get("linescore", {})
        if status == GameStatus.LIVE:
            inning = linescore.get("currentInning")
            half = linescore.get("inningHalf", "")
            detail = f"{half} {inning}" if inning else "LIVE"
        elif status == GameStatus.SCHEDULED:
            detail = raw.get("gameDate", "")
        else:
            detail = status_text

        return Game(
            league="mlb",
            game_id=str(raw.get("gamePk")),
            status=status,
            status_detail=detail,
            start_time_utc=raw.get("gameDate"),
            home=Team(
                league="mlb",
                code=teams["home"]["team"].get("abbreviation", ""),
                name=teams["home"]["team"].get("name", ""),
                score=teams["home"].get("score", 0),
            ),
            away=Team(
                league="mlb",
                code=teams["away"]["team"].get("abbreviation", ""),
                name=teams["away"]["team"].get("name", ""),
                score=teams["away"].get("score", 0),
            ),
        )
