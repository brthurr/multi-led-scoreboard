"""Shared parsing for the ESPN site API scoreboard endpoint, which NFL,
NBA, and NCAA clients all sit on top of (same response shape across
sports - only the URL path differs). Not a public/documented API; treat
field names as best-effort and re-verify if ESPN changes their payload.
"""

from __future__ import annotations

from datetime import datetime, timezone

import requests

from src.data.models import Game, GameStatus, LeagueSnapshot, Team

SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"

_STATE_MAP = {
    "in": GameStatus.LIVE,
    "pre": GameStatus.SCHEDULED,
    "post": GameStatus.FINAL,
}


def fetch_espn_snapshot(sport: str, espn_league: str, league_tag: str, favorites: set[str]) -> LeagueSnapshot:
    resp = requests.get(SCOREBOARD_URL.format(sport=sport, league=espn_league), timeout=10)
    resp.raise_for_status()
    payload = resp.json()

    games = [_parse_event(event, league_tag) for event in payload.get("events", [])]
    for game in games:
        game.home.is_favorite = game.home.code in favorites
        game.away.is_favorite = game.away.code in favorites

    return LeagueSnapshot(
        league=league_tag,
        games=games,
        fetched_at_utc=datetime.now(timezone.utc).isoformat(),
    )


def _parse_event(event: dict, league_tag: str) -> Game:
    competition = event["competitions"][0]
    status_type = competition.get("status", {}).get("type", {})
    status = _STATE_MAP.get(status_type.get("state", "pre"), GameStatus.SCHEDULED)
    detail = status_type.get("shortDetail", "")

    competitors = {c["homeAway"]: c for c in competition["competitors"]}
    home_raw, away_raw = competitors["home"], competitors["away"]

    return Game(
        league=league_tag,
        game_id=str(event.get("id")),
        status=status,
        status_detail=detail,
        start_time_utc=event.get("date"),
        home=_parse_team(home_raw, league_tag),
        away=_parse_team(away_raw, league_tag),
    )


def _parse_team(raw: dict, league_tag: str) -> Team:
    team = raw["team"]
    return Team(
        league=league_tag,
        code=team.get("abbreviation", ""),
        name=team.get("displayName", team.get("abbreviation", "")),
        score=int(raw.get("score", 0) or 0),
    )
