from flask import Blueprint, current_app, render_template, request

from .weather_service import (
    ConfigurationError,
    LocationNotFoundError,
    ProviderError,
    WeatherService,
)

weather_bp = Blueprint("weather", __name__)


def _service():
    return WeatherService(
        api_key=current_app.config["OPENWEATHERMAP_API_KEY"],
        timeout=current_app.config["WEATHER_TIMEOUT"],
        base_url=current_app.config.get("WEATHER_BASE_URL", "https://api.openweathermap.org"),
    )


@weather_bp.route("/", methods=["GET", "POST"])
def index():
    city = request.values.get("city", "").strip()
    locations = []
    weather = None
    error = None

    if request.method == "POST":
        selected_location = request.form.get("location")
        if selected_location:
            try:
                location = {
                    key: value for key, value in
                    (part.split("=", 1) for part in selected_location.split("|"))
                }
                weather = _service().get_current_weather(location)
            except (ConfigurationError, ProviderError, ValueError) as exception:
                error = str(exception)
        else:
            try:
                locations = _service().find_locations(city)
                if not locations:
                    error = "No matching city was found."
                elif len(locations) == 1:
                    weather = _service().get_current_weather(locations[0])
                    locations = []
            except (ConfigurationError, ProviderError, ValueError) as exception:
                error = str(exception)

    return render_template(
        "index.html",
        city=city,
        locations=locations,
        weather=weather,
        error=error,
    )
