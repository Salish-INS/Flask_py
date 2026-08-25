import os

from flask import Flask

from .routes import weather_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        OPENWEATHERMAP_API_KEY=os.environ.get("OPENWEATHERMAP_API_KEY", ""),
        WEATHER_TIMEOUT=5,
        TESTING=False,
    )

    if test_config:
        app.config.update(test_config)

    app.register_blueprint(weather_bp)
    return app
