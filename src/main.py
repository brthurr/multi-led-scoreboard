"""Entry point: builds the matrix, polls enabled leagues on an interval,
and alternates between the scrolling ticker and the clock/weather idle
screen. Run with: python -m src.main
"""

from __future__ import annotations

import signal
import time

from src.config import Config
from src.data.cache import TTLCache
from src.data.mlb import MLBClient
from src.data.models import Game
from src.data.ncaa import NCAAClient
from src.data.nba import NBAClient
from src.data.nfl import NFLClient
from src.data.nhl import NHLClient
from src.data.weather import OpenWeatherMapClient
from src.matrix import build_matrix, total_height, total_width
from src.renderers.idle import IdleScreen
from src.renderers.ticker import Ticker, build_game_card
from src.utils.logging import setup_logging

_CLIENT_CLASSES = {
    "nhl": NHLClient,
    "mlb": MLBClient,
    "nfl": NFLClient,
    "nba": NBAClient,
    "ncaa": NCAAClient,
}

_running = True


def _handle_shutdown(signum, frame):
    global _running
    _running = False


def build_clients(config: Config) -> dict:
    clients = {}
    for league in config.enabled_leagues:
        league_cfg = config["leagues"][league]
        cls = _CLIENT_CLASSES[league]
        if league == "ncaa":
            clients[league] = cls(league_cfg.get("favorite_teams", []), league_cfg.get("sports"))
        else:
            clients[league] = cls(league_cfg.get("favorite_teams", []))
    return clients


def fetch_all_games(clients: dict, cache: TTLCache, logger) -> list[Game]:
    games: list[Game] = []
    for league, client in clients.items():
        try:
            snapshot = cache.get_or_fetch(league, client.fetch_today)
            games.extend(snapshot.games)
        except Exception:
            logger.exception("Failed to fetch %s data; skipping this poll", league)
    return games


def build_weather_fn(config: Config):
    weather_cfg = config["weather"]
    if not weather_cfg.get("enabled"):
        return None

    location = config["location"]
    client = OpenWeatherMapClient(
        api_key=weather_cfg["api_key"],
        latitude=location["latitude"],
        longitude=location["longitude"],
        units=weather_cfg.get("units", "imperial"),
    )
    cache = TTLCache(ttl_seconds=600)
    return lambda: cache.get_or_fetch("current", client.fetch_current)


def main() -> None:
    config = Config.load()
    logger = setup_logging(config["logging"]["level"], config["logging"].get("file"))

    signal.signal(signal.SIGINT, _handle_shutdown)
    signal.signal(signal.SIGTERM, _handle_shutdown)

    matrix, _ = build_matrix(config)
    width, height = total_width(config), total_height(config)
    canvas = matrix.CreateFrameCanvas() if hasattr(matrix, "CreateFrameCanvas") else matrix

    clients = build_clients(config)
    rotation_cfg = config["rotation"]
    poll_cache = TTLCache(ttl_seconds=rotation_cfg["poll_interval_seconds"])
    weather_fn = build_weather_fn(config)
    idle_screen = IdleScreen(width, height, config["location"]["timezone"], weather_fn)
    frame_delay_s = rotation_cfg["frame_delay_ms"] / 1000.0

    logger.info("Starting main loop: %dx%d, leagues=%s", width, height, list(clients))

    while _running:
        games = fetch_all_games(clients, poll_cache, logger)
        live_games = [g for g in games if g.is_live]

        if not live_games and not games:
            renderer = idle_screen
        else:
            cards = [build_game_card(g, height) for g in (live_games or games)]
            renderer = Ticker(width, height, cards, rotation_cfg["scroll_speed_px_per_frame"])

        pass_start = time.monotonic()
        while _running and not renderer.should_yield():
            renderer.render_frame(canvas)
            if hasattr(matrix, "SwapOnVSync"):
                canvas = matrix.SwapOnVSync(canvas)
            time.sleep(frame_delay_s)

            if renderer is idle_screen and (time.monotonic() - pass_start) > 5:
                break  # re-check for live games every ~5s while idle

    logger.info("Shutdown requested, exiting cleanly")


if __name__ == "__main__":
    main()
