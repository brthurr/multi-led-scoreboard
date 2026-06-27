"""Abstract interface every league client (nhl.py, mlb.py, nfl.py, nba.py,
ncaa.py) implements. The ticker renderer and main loop only ever talk to
this interface, never to a specific league module directly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from src.data.models import LeagueSnapshot


class LeagueClient(ABC):
    league: str

    def __init__(self, favorite_teams: list[str]):
        self.favorite_teams = set(favorite_teams)

    @abstractmethod
    def fetch_today(self, on_date: date | None = None) -> LeagueSnapshot:
        """Fetch and normalize today's games (or `on_date` if given)
        into a LeagueSnapshot. Implementations are responsible for
        marking Team.is_favorite based on self.favorite_teams."""
        raise NotImplementedError

    def _mark_favorites(self, snapshot: LeagueSnapshot) -> LeagueSnapshot:
        for game in snapshot.games:
            game.home.is_favorite = game.home.code in self.favorite_teams
            game.away.is_favorite = game.away.code in self.favorite_teams
        return snapshot
