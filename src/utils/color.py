"""Team/league color helpers shared by all renderers.

Per-team primary/secondary colors belong in src/data/<league>.py team
tables (Phase 2+); this module only holds generic color utilities and
the favorite-team highlight color used across every league.
"""

from __future__ import annotations

RGB = tuple[int, int, int]

FAVORITE_HIGHLIGHT: RGB = (255, 215, 0)  # gold border/background accent
DEFAULT_TEXT_COLOR: RGB = (255, 255, 255)
DEFAULT_BG_COLOR: RGB = (0, 0, 0)


def hex_to_rgb(value: str) -> RGB:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def dim(color: RGB, factor: float) -> RGB:
    """Scale a color's brightness by `factor` (0.0-1.0), used to fade
    non-favorite teams relative to highlighted ones."""
    factor = max(0.0, min(1.0, factor))
    return tuple(int(c * factor) for c in color)  # type: ignore[return-value]
