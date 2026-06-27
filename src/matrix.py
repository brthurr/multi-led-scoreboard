"""Factory for the LED matrix canvas: real hardware via rpi-rgb-led-matrix's
`rgbmatrix` bindings, or RGBMatrixEmulator when developing off-Pi.

Both libraries expose the same RGBMatrix/RGBMatrixOptions/Canvas API, so
nothing downstream needs to know which one is in use.
"""

from __future__ import annotations

from src.config import Config


def build_matrix(config: Config):
    """Returns an (RGBMatrix, options) pair matching config["hardware"]."""
    hw = config["hardware"]

    if hw.get("emulator"):
        from RGBMatrixEmulator import RGBMatrix, RGBMatrixOptions
    else:
        from rgbmatrix import RGBMatrix, RGBMatrixOptions

    options = RGBMatrixOptions()
    options.rows = hw["rows"]
    options.cols = hw["cols"]
    options.chain_length = hw["chain_length"]
    options.parallel = hw["parallel"]
    options.hardware_mapping = hw["hardware_mapping"]
    options.gpio_slowdown = hw["gpio_slowdown"]
    options.pwm_bits = hw["pwm_bits"]
    options.brightness = hw["brightness"]
    options.scan_mode = hw["scan_mode"]
    if hw.get("pixel_mapper"):
        options.pixel_mapper_config = hw["pixel_mapper"]

    matrix = RGBMatrix(options=options)
    return matrix, options


def total_width(config: Config) -> int:
    hw = config["hardware"]
    return hw["cols"] * hw["chain_length"]


def total_height(config: Config) -> int:
    hw = config["hardware"]
    return hw["rows"] * hw["parallel"]
