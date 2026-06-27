from src.data.models import Game, GameStatus, Team


def make_game(home_fav=False, away_fav=False) -> Game:
    return Game(
        league="nhl",
        game_id="1",
        status=GameStatus.LIVE,
        home=Team(league="nhl", code="DAL", name="Dallas Stars", score=2, is_favorite=home_fav),
        away=Team(league="nhl", code="NYR", name="New York Rangers", score=1, is_favorite=away_fav),
    )


def test_is_live():
    assert make_game().is_live is True


def test_has_favorite_true_when_either_team_is_favorite():
    assert make_game(home_fav=True).has_favorite is True
    assert make_game(away_fav=True).has_favorite is True


def test_has_favorite_false_when_neither_team_is_favorite():
    assert make_game().has_favorite is False
