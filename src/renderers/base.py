"""Contract every screen (ticker, idle, future standings board) implements
so src/main.py's loop can drive any of them identically."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Renderer(ABC):
    @abstractmethod
    def render_frame(self, canvas: Any) -> None:
        """Draw exactly one frame onto `canvas`. Called repeatedly by the
        main loop at config["rotation"]["frame_delay_ms"] intervals."""
        raise NotImplementedError

    def should_yield(self) -> bool:
        """Return True when this renderer is done and main.py should
        switch to the next screen (e.g. ticker finished one full scroll
        pass). Idle screens typically never yield on their own and are
        interrupted externally when live games appear."""
        return False
