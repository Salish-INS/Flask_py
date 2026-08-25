from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests


class WeatherServiceError(Exception):
    """Base error for expected weather lookup failures."""


class ConfigurationError(WeatherServiceError):
    pass


class LocationNotFoundError(WeatherServiceError):
    pass


class ProviderError(WeatherServiceError):
    pass


@dataclass
class WeatherService:
    api_key: str
    timeout: int = 5
    session: Any = requests
    base_url: str = "https://api.openweathermap.org"

    def find_locations(self, city: str) -> List[Dict[str, Any]]:
        query = city.strip()
        if not query:
            raise ValueError("Enter a city name.")
        self._require_key()
        response = self._request(
            "/geo/1.0/direct",
            params={"q": query, "limit": 5},
        )
        locations = response.json()
        if not isinstance(locations, list):
            raise ProviderError("The location response was invalid.")
        return [self._normalize_location(location) for location in locations]

    def get_current_weather(self, location: Dict[str, Any]) -> Dict[str, Any]:
        self._require_key()
        try:
            latitude = float(location["lat"])
            longitude = float(location["lon"])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Choose a valid location.") from error

        response = self._request(
            "/data/2.5/weather",
            params={
                "lat": latitude,
                "lon": longitude,
                "units": "metric",
            },
        )
        try:
            data = response.json()
            condition = data["weather"][0]
            main = data["main"]
            wind = data.get("wind", {})
            return {
                "city": data["name"],
                "country": data.get("sys", {}).get("country", ""),
                "temperature": round(main["temp"]),
                "feels_like": round(main["feels_like"]),
                "humidity": main["humidity"],
                "wind_speed": round(wind.get("speed", 0)),
                "condition": condition["description"].capitalize(),
                "icon": condition["icon"],
            }
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise ProviderError("The weather response was invalid.") from error

    def _require_key(self) -> None:
        if not self.api_key:
            raise ConfigurationError("Weather service is not configured.")

    def _request(self, path: str, params: Dict[str, Any]) -> Any:
        try:
            response = self.session.get(
                f"{self.base_url}{path}",
                params={**params, "appid": self.api_key},
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response
        except requests.RequestException as error:
            raise ProviderError("Weather data is temporarily unavailable.") from error

    @staticmethod
    def _normalize_location(location: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return {
                "name": location["name"],
                "country": location.get("country", ""),
                "state": location.get("state", ""),
                "lat": float(location["lat"]),
                "lon": float(location["lon"]),
            }
        except (KeyError, TypeError, ValueError) as error:
            raise ProviderError("The location response was invalid.") from error
