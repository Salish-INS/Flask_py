from unittest.mock import Mock

from weather_app import create_app
from weather_app.routes import _service


def test_home_page_renders_search_form():
    client = create_app({"TESTING": True}).test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Check weather" in response.data


def test_single_location_renders_weather(monkeypatch):
    service = Mock()
    service.find_locations.return_value = [{"name": "Paris", "country": "FR", "state": "", "lat": 48.8, "lon": 2.3}]
    service.get_current_weather.return_value = {"city": "Paris", "country": "FR", "temperature": 19, "feels_like": 18, "humidity": 65, "wind_speed": 3, "condition": "Clear sky", "icon": "01d"}
    monkeypatch.setattr("weather_app.routes._service", lambda: service)
    client = create_app({"TESTING": True}).test_client()

    response = client.post("/", data={"city": "Paris"})

    assert b"Paris, FR" in response.data
    assert b"19" in response.data
    service.get_current_weather.assert_called_once()


def test_multiple_locations_are_presented(monkeypatch):
    service = Mock()
    service.find_locations.return_value = [
        {"name": "Springfield", "country": "US", "state": "Illinois", "lat": 1, "lon": 2},
        {"name": "Springfield", "country": "US", "state": "Missouri", "lat": 3, "lon": 4},
    ]
    monkeypatch.setattr("weather_app.routes._service", lambda: service)
    client = create_app({"TESTING": True}).test_client()

    response = client.post("/", data={"city": "Springfield"})

    assert b"Illinois" in response.data
    assert b"Missouri" in response.data
    service.get_current_weather.assert_not_called()
