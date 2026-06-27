"""Phase 1 scroll engine: takes a list of pre-rendered card images and
scrolls them continuously, left to right, across the full chain width.

Card *content* (team logos, favorite-team borders, odds sub-lines) is
layered on in Phase 2/3/4 via build_game_card(); this module only knows
how to stitch cards into one strip and scroll a window across it.
"""

from __future__ import annotations

from typing import Any

from PIL import Image, ImageDraw, ImageFont

from src.data.models import Game
from src.renderers.base import Renderer
from src.utils.color import FAVORITE_HIGHLIGHT

CARD_GAP_PX = 8
CARD_PADDING_PX = 4


class Ticker(Renderer):
    def __init__(self, width: int, height: int, cards: list[Image.Image], speed_px_per_frame: int = 1):
        self.width = width
        self.height = height
        self.speed = speed_px_per_frame
        self._strip = self._build_strip(cards)
        self._offset = 0
        self._completed_pass = False

    def _build_strip(self, cards: list[Image.Image]) -> Image.Image:
        if not cards:
            return Image.new("RGB", (self.width, self.height))

        total_width = sum(c.width for c in cards) + CARD_GAP_PX * len(cards)
        strip = Image.new("RGB", (max(total_width, self.width), self.height))
        x = 0
        for card in cards:
            strip.paste(card, (x, (self.height - card.height) // 2))
            x += card.width + CARD_GAP_PX
        return strip

    def render_frame(self, canvas: Any) -> None:
        strip_w = self._strip.width
        window = Image.new("RGB", (self.width, self.height))

        for x in range(self.width):
            src_x = (self._offset + x) % strip_w
            window.paste(self._strip.crop((src_x, 0, src_x + 1, self.height)), (x, 0))

        canvas.Clear()
        pixels = window.load()
        for y in range(self.height):
            for x in range(self.width):
                r, g, b = pixels[x, y]
                if r or g or b:
                    canvas.SetPixel(x, y, r, g, b)

        self._offset = (self._offset + self.speed) % strip_w
        self._completed_pass = self._offset < self.speed

    def should_yield(self) -> bool:
        return self._completed_pass


def build_text_card(text: str, height: int, color=(255, 255, 255), highlight: bool = False) -> Image.Image:
    """Minimal placeholder card: just rendered text, used for Phase 0/1
    bench testing before real game data/logos exist."""
    font = ImageFont.load_default()
    draw_probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    text_w = draw_probe.textlength(text, font=font)

    width = int(text_w) + CARD_PADDING_PX * 2
    card = Image.new("RGB", (width, height), (40, 0, 0) if highlight else (0, 0, 0))
    draw = ImageDraw.Draw(card)
    if highlight:
        draw.rectangle([0, 0, width - 1, height - 1], outline=FAVORITE_HIGHLIGHT)
    draw.text((CARD_PADDING_PX, (height - 8) // 2), text, fill=color, font=font)
    return card


def build_game_card(game: Game, height: int) -> Image.Image:
    """Phase 2 card: away @ home with score and status, highlighted if
    either team is a configured favorite. Logos are layered in during
    Phase 3 (assets/logos/<league>/<code>.png placed left of each team
    code once populated)."""
    text = f"{game.away.code} {game.away.score} - {game.home.score} {game.home.code}  {game.status_detail}"
    return build_text_card(text, height, highlight=game.has_favorite)
