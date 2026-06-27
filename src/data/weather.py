"""Phase 4: current conditions for the idle screen.

Stub client for OpenWeatherMap's current-weather endpoint. Swap
provider by implementing the same WeatherSnapshot contract.
"""

from __future__ import annotations

from dataclasses import dataclass

import requests

CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


@dataclass
class WeatherSnapshot:
    temp: float
    condition: str
    icon: str


class OpenWeatherMapClient:
    def __init__(self, api_key: str, latitude: float, longitude: float, units: str = "imperial"):
        self.api_key = api_key
        self.latitude = latitude
        self.longitude = longitude
        self.units = units

    def fetch_current(self) -> WeatherSnapshot:
        params = {
            "lat": self.latitude,
            "lon": self.longitude,
            "appid": self.api_key,
            "units": self.units,
        }
        resp = requests.get(CURRENT_WEATHER_URL, params=params, timeout=10)
        resp.raise_for_status()
        payload = resp.json()

        return WeatherSnapshot(
            temp=payload["main"]["temp"],
            condition=payload["weather"][0]["main"],
            icon=payload["weather"][0]["icon"],
        )
