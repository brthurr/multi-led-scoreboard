#!/usr/bin/env python3
"""Phase 0 bench test: run this after wiring the panel chain and before
writing any scoreboard logic, to confirm the chain is wired correctly
and rpi-rgb-led-matrix (or the emulator) is configured correctly in
config/config.json.

Three checks, each runs for a few seconds:
  1. Solid color fill (whole chain should be one uniform color)
  2. Per-panel index gradient (confirms panel order/orientation - panel
     0 should be dimmest, panel N-1 brightest, no panel out of order)
  3. Scrolling text across the full chain width (confirms width/columns
     math and legibility)

Run from the repo root:
    sudo python3 tools/bench_test.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from src.config import Config  # noqa: E402
from src.matrix import build_matrix, total_height, total_width  # noqa: E402

STEP_SECONDS = 4


def fill(canvas, width, height, color):
    canvas.Clear()
    for y in range(height):
        for x in range(width):
            canvas.SetPixel(x, y, *color)


def panel_gradient(canvas, width, height, cols_per_panel):
    canvas.Clear()
    panel_count = max(width // cols_per_panel, 1)
    for x in range(width):
        panel_index = x // cols_per_panel
        brightness = int(255 * (panel_index + 1) / panel_count)
        for y in range(height):
            canvas.SetPixel(x, y, 0, brightness, 0)


def scroll_text(matrix, canvas, width, height, seconds):
    font = ImageFont.load_default()
    text = "BENCH TEST  " * 4
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    text_w = int(probe.textlength(text, font=font))

    strip = Image.new("RGB", (text_w, height))
    ImageDraw.Draw(strip).text((0, (height - 8) // 2), text, fill=(255, 255, 255), font=font)

    start = time.monotonic()
    offset = 0
    while time.monotonic() - start < seconds:
        frame = Image.new("RGB", (width, height))
        for x in range(width):
            src_x = (offset + x) % text_w
            frame.paste(strip.crop((src_x, 0, src_x + 1, height)), (x, 0))

        canvas.Clear()
        pixels = frame.load()
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                if r or g or b:
                    canvas.SetPixel(x, y, r, g, b)

        if hasattr(matrix, "SwapOnVSync"):
            canvas = matrix.SwapOnVSync(canvas)
        offset = (offset + 1) % text_w
        time.sleep(0.03)
    return canvas


def main() -> None:
    config = Config.load()
    matrix, _ = build_matrix(config)
    width, height = total_width(config), total_height(config)
    canvas = matrix.CreateFrameCanvas() if hasattr(matrix, "CreateFrameCanvas") else matrix
    cols_per_panel = config["hardware"]["cols"]

    print(f"Chain resolution: {width}x{height}")

    print("1/3 Solid red fill...")
    fill(canvas, width, height, (255, 0, 0))
    if hasattr(matrix, "SwapOnVSync"):
        canvas = matrix.SwapOnVSync(canvas)
    time.sleep(STEP_SECONDS)

    print("2/3 Per-panel gradient (panel 0 dim -> last panel bright)...")
    panel_gradient(canvas, width, height, cols_per_panel)
    if hasattr(matrix, "SwapOnVSync"):
        canvas = matrix.SwapOnVSync(canvas)
    time.sleep(STEP_SECONDS)

    print("3/3 Scrolling text across full chain width...")
    scroll_text(matrix, canvas, width, height, STEP_SECONDS * 2)

    print("Done. If any panel was dark, out of order, or flickering, "
          "re-check wiring/--led-chain/--led-gpio-mapping before continuing.")


if __name__ == "__main__":
    main()
