"""NHL client. Uses the public api-web.nhle.com score endpoint (same
family of undocumented NHL endpoints used by falkyre/nhl-led-scoreboard).

This is a Phase 2 stub: the request/parse shape is sketched out but not
hardened against every game-state edge case yet (e.g. shootouts,
postponements) - tighten this once real data is flowing in Phase 2.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import requests

from src.data.base_client import LeagueClient
from src.data.models import Game, GameStatus, LeagueSnapshot, Team

SCORE_URL = "https://api-web.nhle.com/v1/score/{date}"

_STATE_MAP = {
    "LIVE": GameStatus.LIVE,
    "CRIT": GameStatus.LIVE,
    "FUT": GameStatus.SCHEDULED,
    "PRE": GameStatus.SCHEDULED,
    "OFF": GameStatus.FINAL,
    "FINAL": GameStatus.FINAL,
}


class NHLClient(LeagueClient):
    league = "nhl"

    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        day = on_date or date.today()
        resp = requests.get(SCORE_URL.format(date=day.isoformat()), timeout=10)
        resp.raise_for_status()
        payload = resp.json()

        games = [self._parse_game(g) for g in payload.get("games", [])]
        snapshot = LeagueSnapshot(
            league=self.league,
            games=games,
            fetched_at_utc=datetime.now(timezone.utc).isoformat(),
        )
        return self._mark_favorites(snapshot)

    @staticmethod
    def _parse_game(raw: dict) -> Game:
        away_raw, home_raw = raw["awayTeam"], raw["homeTeam"]
        status = _STATE_MAP.get(raw.get("gameState", ""), GameStatus.SCHEDULED)

        detail = raw.get("venue", {}).get("default", "")
        if status == GameStatus.LIVE:
            period = raw.get("periodDescriptor", {}).get("number")
            clock = raw.get("clock", {}).get("timeRemaining")
            detail = f"P{period} {clock}" if period and clock else "LIVE"
        elif status == GameStatus.SCHEDULED:
            detail = raw.get("startTimeUTC", "")

        return Game(
            league="nhl",
            game_id=str(raw.get("id")),
            status=status,
            status_detail=detail,
            start_time_utc=raw.get("startTimeUTC"),
            home=Team(
                league="nhl",
                code=home_raw.get("abbrev", ""),
                name=home_raw.get("name", {}).get("default", home_raw.get("abbrev", "")),
                score=home_raw.get("score", 0),
            ),
            away=Team(
                league="nhl",
                code=away_raw.get("abbrev", ""),
                name=away_raw.get("name", {}).get("default", away_raw.get("abbrev", "")),
                score=away_raw.get("score", 0),
            ),
        )
