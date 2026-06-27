"""Loads and validates config/config.json, falling back to the sample
file's defaults for any missing keys so partial configs still work."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
DEFAULT_CONFIG_PATH = CONFIG_DIR / "config.json"
SAMPLE_CONFIG_PATH = CONFIG_DIR / "config.json.sample"


class ConfigError(Exception):
    pass


def _deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


class Config:
    """Dict-like wrapper around the merged config.

    Usage:
        config = Config.load()
        config["hardware"]["rows"]
    """

    def __init__(self, data: dict[str, Any]):
        self._data = data

    @classmethod
    def load(cls, path: Path | None = None) -> "Config":
        sample = cls._read_json(SAMPLE_CONFIG_PATH)
        config_path = path or DEFAULT_CONFIG_PATH
        user = cls._read_json(config_path) if config_path.exists() else {}
        merged = _deep_merge(sample, user)
        cls._validate(merged)
        return cls(merged)

    @staticmethod
    def _read_json(path: Path) -> dict:
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError as exc:
            raise ConfigError(f"Missing config file: {path}") from exc
        except json.JSONDecodeError as exc:
            raise ConfigError(f"Invalid JSON in {path}: {exc}") from exc

    @staticmethod
    def _validate(data: dict) -> None:
        required_top_level = ("hardware", "leagues", "rotation", "location")
        missing = [k for k in required_top_level if k not in data]
        if missing:
            raise ConfigError(f"config.json missing required section(s): {missing}")

        if not any(league.get("enabled") for league in data["leagues"].values()):
            raise ConfigError("At least one league must be enabled in config.json")

    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    @property
    def enabled_leagues(self) -> list[str]:
        return [name for name, cfg in self._data["leagues"].items() if cfg.get("enabled")]
