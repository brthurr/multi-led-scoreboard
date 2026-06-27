import json
from pathlib import Path

import pytest

from src.config import Config, ConfigError


def test_sample_config_loads_with_no_user_overrides(tmp_path, monkeypatch):
    nonexistent = tmp_path / "config.json"
    config = Config.load(path=nonexistent)

    assert config.enabled_leagues  # sample has at least nhl/mlb/nfl enabled
    assert "hardware" in config._data


def test_user_config_overrides_merge_over_sample(tmp_path):
    user_config = {"hardware": {"brightness": 50}}
    path = tmp_path / "config.json"
    path.write_text(json.dumps(user_config))

    config = Config.load(path=path)

    assert config["hardware"]["brightness"] == 50
    assert config["hardware"]["rows"] == 32  # inherited from sample


def test_no_enabled_leagues_raises(tmp_path):
    user_config = {
        "leagues": {
            "nhl": {"enabled": False},
            "mlb": {"enabled": False},
            "nfl": {"enabled": False},
            "nba": {"enabled": False},
            "ncaa": {"enabled": False},
        }
    }
    path = tmp_path / "config.json"
    path.write_text(json.dumps(user_config))

    with pytest.raises(ConfigError):
        Config.load(path=path)
