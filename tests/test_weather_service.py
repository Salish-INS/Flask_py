from unittest.mock import Mock

import pytest
import requests

from weather_app.weather_service import (
    ConfigurationError,
    ProviderError,
    WeatherService,
)


def response(payload, status_code=200):
    result = Mock()
    result.json.return_value = payload
    result.raise_for_status.side_effect = (
        requests.HTTPError() if status_code >= 400 else None
    )
    return result


def test_find_locations_normalizes_matches():
    session = Mock()
    session.get.return_value = response([
        {"name": "Paris", "country": "FR", "state": "Ile-de-France", "lat": 48.8, "lon": 2.3}
    ])

    locations = WeatherService("key", session=session).find_locations(" Paris ")

    assert locations == [{"name": "Paris", "country": "FR", "state": "Ile-de-France", "lat": 48.8, "lon": 2.3}]
    session.get.assert_called_once()


def test_get_current_weather_normalizes_data():
    session = Mock()
    session.get.return_value = response({
        "name": "Paris", "sys": {"country": "FR"},
        "main": {"temp": 18.6, "feels_like": 17.9, "humidity": 65},
        "wind": {"speed": 3.4},
        "weather": [{"description": "light rain", "icon": "10d"}],
    })

    weather = WeatherService("key", session=session).get_current_weather({"lat": 48.8, "lon": 2.3})

    assert weather["temperature"] == 19
    assert weather["condition"] == "Light rain"
    assert weather["icon"] == "10d"


def test_missing_key_is_configuration_error():
    with pytest.raises(ConfigurationError):
        WeatherService("").find_locations("Paris")


def test_provider_http_failure_is_user_safe_error():
    session = Mock()
    session.get.side_effect = requests.Timeout()

    with pytest.raises(ProviderError, match="temporarily unavailable"):
        WeatherService("key", session=session).find_locations("Paris")
