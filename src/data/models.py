"""League-agnostic data contract. Every src/data/<league>.py client
normalizes its upstream API response into these dataclasses so
src/renderers/ticker.py never has to branch on league.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class GameStatus(str, Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINAL = "final"
    POSTPONED = "postponed"


@dataclass
class Team:
    league: str
    code: str  # e.g. "DAL", "NYY" - short code used for logo filename lookup
    name: str
    score: int = 0
    is_favorite: bool = False


@dataclass
class Odds:
    favorite_team_code: str | None = None
    spread: float | None = None  # e.g. -3.5, favors favorite_team_code
    over_under: float | None = None


@dataclass
class Game:
    league: str
    game_id: str
    status: GameStatus
    home: Team
    away: Team
    # Free-form clock/period text as displayed, e.g. "P2 14:32",
    # "Top 7th", "Q4 0:42", "7:05 PM ET" for scheduled games.
    status_detail: str = ""
    odds: Odds | None = None
    start_time_utc: str | None = None  # ISO 8601

    @property
    def is_live(self) -> bool:
        return self.status == GameStatus.LIVE

    @property
    def has_favorite(self) -> bool:
        return self.home.is_favorite or self.away.is_favorite


@dataclass
class LeagueSnapshot:
    """Result of one poll of a league client."""

    league: str
    games: list[Game] = field(default_factory=list)
    fetched_at_utc: str = ""
