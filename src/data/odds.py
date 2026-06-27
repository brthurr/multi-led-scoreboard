"""Phase 4: attaches spread/over-under to Game objects.

Left as an interface stub - odds aggregators generally require a paid
API key and team-name reconciliation against whatever each league
client already returns, so the concrete provider is deferred until
Phase 4 when a key is actually configured.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.data.models import Game, Odds


class OddsProvider(ABC):
    @abstractmethod
    def fetch_odds_for_game(self, game: Game) -> Odds | None:
        """Look up odds for a single game. Return None if no line is
        available (e.g. game already final, or provider has no match)."""
        raise NotImplementedError


class NullOddsProvider(OddsProvider):
    """Default no-op provider used while config["odds"]["enabled"] is
    false or no provider has been implemented yet."""

    def fetch_odds_for_game(self, game: Game) -> Odds | None:
        return None


def attach_odds(games: list[Game], provider: OddsProvider) -> None:
    for game in games:
        game.odds = provider.fetch_odds_for_game(game)
