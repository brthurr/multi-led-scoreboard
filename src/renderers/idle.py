"""Phase 4: clock + weather screen shown whenever no enabled league has
a live game. Stays on screen until main.py swaps back to the ticker.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from PIL import Image, ImageDraw, ImageFont
from zoneinfo import ZoneInfo

from src.data.weather import WeatherSnapshot
from src.renderers.base import Renderer


class IdleScreen(Renderer):
    def __init__(self, width: int, height: int, timezone: str, weather_fn=None):
        self.width = width
        self.height = height
        self.tz = ZoneInfo(timezone)
        self.weather_fn = weather_fn  # callable -> WeatherSnapshot | None

    def render_frame(self, canvas: Any) -> None:
        frame = Image.new("RGB", (self.width, self.height))
        draw = ImageDraw.Draw(frame)
        font = ImageFont.load_default()

        now = datetime.now(self.tz)
        draw.text((2, 2), now.strftime("%-I:%M %p"), fill=(255, 255, 255), font=font)
        draw.text((2, self.height - 10), now.strftime("%a %b %-d"), fill=(160, 160, 160), font=font)

        weather: WeatherSnapshot | None = self.weather_fn() if self.weather_fn else None
        if weather:
            text = f"{round(weather.temp)} deg {weather.condition}"
            text_w = draw.textlength(text, font=font)
            draw.text((self.width - text_w - 2, 2), text, fill=(120, 200, 255), font=font)

        canvas.Clear()
        pixels = frame.load()
        for y in range(self.height):
            for x in range(self.width):
                r, g, b = pixels[x, y]
                if r or g or b:
                    canvas.SetPixel(x, y, r, g, b)

    def should_yield(self) -> bool:
        # Idle never yields on its own; main.py interrupts it when a
        # live game appears in any enabled league.
        return False
