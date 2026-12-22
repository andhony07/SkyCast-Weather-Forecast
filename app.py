"""SkyCAst – Lightweight weather forecast web application."""

from __future__ import annotations

import logging
import os
import re
from datetime import datetime
from typing import Any

import requests
from flask import Flask, jsonify, render_template, request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("skycast")

GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_API_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = (5, 10)  # (connect timeout, read timeout) in seconds

CITY_PATTERN = re.compile(r"^[\w\s.,'\-\u00C0-\u024F]+$", re.UNICODE)

# Spelling aliases for cities indexed under alternate names in Open-Meteo Geocoding
CITY_ALIASES: dict[str, str] = {
    "kanyakumari": "Kanniyakumari",
}

# WMO Weather Interpretation Codes used by Open-Meteo
WEATHER_CODE_MAP: dict[int, tuple[str, str]] = {
    0: ("Clear sky", "sun"),
    1: ("Mainly clear", "partly-cloudy"),
    2: ("Partly cloudy", "partly-cloudy"),
    3: ("Overcast", "cloudy"),
    45: ("Fog", "fog"),
    48: ("Depositing rime fog", "fog"),
    51: ("Light drizzle", "drizzle"),
    53: ("Moderate drizzle", "drizzle"),
    55: ("Dense drizzle", "drizzle"),
    56: ("Light freezing drizzle", "drizzle"),
    57: ("Dense freezing drizzle", "drizzle"),
    61: ("Slight rain", "rain"),
    63: ("Moderate rain", "rain"),
    65: ("Heavy rain", "rain"),
    66: ("Light freezing rain", "rain"),
    67: ("Heavy freezing rain", "rain"),
    71: ("Slight snowfall", "snow"),
    73: ("Moderate snowfall", "snow"),
    75: ("Heavy snowfall", "snow"),
    77: ("Snow grains", "snow"),
    80: ("Slight rain showers", "showers"),
    81: ("Moderate rain showers", "showers"),
    82: ("Violent rain showers", "showers"),
    85: ("Slight snow showers", "snow"),
    86: ("Heavy snow showers", "snow"),
    95: ("Thunderstorm", "thunderstorm"),
    96: ("Thunderstorm with slight hail", "thunderstorm"),
    99: ("Thunderstorm with heavy hail", "thunderstorm"),
}

app = Flask(__name__)


class WeatherServiceError(Exception):
    """Domain error with a safe, user-facing message and HTTP status code."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def validate_city_name(raw_city: str | None) -> str:
    """Validate and normalize the requested city query."""
    city = (raw_city or "").strip()
    if not city:
        raise WeatherServiceError("Please enter a city name.", status_code=400)
    if len(city) > 100:
        raise WeatherServiceError(
            "City name is too long. Please enter 100 characters or fewer.",
            status_code=400,
        )
    if not CITY_PATTERN.match(city):
        raise WeatherServiceError(
            "Please enter a valid city name using letters, spaces, or basic punctuation.",
            status_code=400,
        )
    return city


def describe_weather_code(code: int | None) -> tuple[str, str]:
    """Map an Open-Meteo WMO weather code to a label and icon identifier."""
    if isinstance(code, int) and code in WEATHER_CODE_MAP:
        return WEATHER_CODE_MAP[code]
    return ("Unknown conditions", "cloudy")


def format_updated_time(raw_time: str | None) -> str:
    """Format an ISO timestamp returned by Open-Meteo for clean display."""
    if not raw_time:
        return "Unavailable"
    try:
        dt = datetime.fromisoformat(raw_time)
        return dt.strftime("%b %d, %Y · %I:%M %p").replace(" 0", " ")
    except ValueError:
        return raw_time


def _fetch_json(url: str, params: dict[str, Any], source_name: str) -> dict[str, Any]:
    """Perform an HTTP GET request with timeout and robust error handling."""
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        logger.warning("%s request timed out: %s", source_name, exc)
        raise WeatherServiceError(
            "The weather service timed out. Please try again in a moment.",
            status_code=504,
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        logger.warning("%s connection error: %s", source_name, exc)
        raise WeatherServiceError(
            "Unable to reach the weather service. Please check your internet connection.",
            status_code=502,
        ) from exc
    except requests.exceptions.HTTPError as exc:
        logger.warning("%s HTTP error: %s", source_name, exc)
        raise WeatherServiceError(
            "The weather service returned an unexpected response. Please try again.",
            status_code=502,
        ) from exc
    except requests.exceptions.RequestException as exc:
        logger.warning("%s request failed: %s", source_name, exc)
        raise WeatherServiceError(
            "Could not retrieve weather data right now. Please try again later.",
            status_code=502,
        ) from exc

    try:
        payload = response.json()
    except ValueError as exc:
        logger.warning("%s returned invalid JSON.", source_name)
        raise WeatherServiceError(
            "Received invalid data from the weather service.",
            status_code=502,
        ) from exc

    if not isinstance(payload, dict):
        logger.warning("%s returned unexpected payload type: %s", source_name, type(payload))
        raise WeatherServiceError(
            "Received an unexpected format from the weather service.",
            status_code=502,
        )

    return payload


def geocode_city(city: str) -> dict[str, Any]:
    """Resolve a city name to coordinates using the Open-Meteo Geocoding API."""
    lookup_name = CITY_ALIASES.get(city.lower(), city)
    payload = _fetch_json(
        GEOCODING_API_URL,
        params={
            "name": lookup_name,
            "count": 1,
            "language": "en",
            "format": "json",
        },
        source_name="Open-Meteo Geocoding",
    )

    results = payload.get("results")
    if not results or not isinstance(results, list):
        raise WeatherServiceError(
            f'No matching city found for "{city}". Try checking the spelling or adding a country.',
            status_code=404,
        )

    match = results[0]
    latitude = match.get("latitude")
    longitude = match.get("longitude")
    if latitude is None or longitude is None:
        raise WeatherServiceError(
            "Location coordinates were missing from the geocoding response.",
            status_code=502,
        )

    return {
        "name": match.get("name") or city,
        "region": match.get("admin1") or "",
        "country": match.get("country") or "",
        "country_code": match.get("country_code") or "",
        "latitude": latitude,
        "longitude": longitude,
    }


def fetch_current_weather(latitude: float, longitude: float) -> dict[str, Any]:
    """Fetch current weather conditions using the Open-Meteo Forecast API."""
    payload = _fetch_json(
        FORECAST_API_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "apparent_temperature,"
                "is_day,"
                "weather_code,"
                "wind_speed_10m"
            ),
            "wind_speed_unit": "kmh",
            "timezone": "auto",
        },
        source_name="Open-Meteo Forecast",
    )

    current = payload.get("current")
    if not isinstance(current, dict):
        raise WeatherServiceError(
            "Current weather data was missing from the forecast response.",
            status_code=502,
        )

    required_fields = (
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "wind_speed_10m",
        "weather_code",
    )
    if any(current.get(field) is None for field in required_fields):
        raise WeatherServiceError(
            "Incomplete weather metrics received for this location.",
            status_code=502,
        )

    return {
        "current": current,
        "timezone": payload.get("timezone_abbreviation") or payload.get("timezone") or "",
    }


def get_weather_for_city(raw_city: str | None) -> dict[str, Any]:
    """Validate input, geocode the city, and return normalized current weather."""
    city = validate_city_name(raw_city)
    location = geocode_city(city)
    forecast = fetch_current_weather(location["latitude"], location["longitude"])
    current = forecast["current"]

    weather_code = current.get("weather_code")
    condition, icon = describe_weather_code(weather_code)

    return {
        "city": location["name"],
        "region": location["region"],
        "country": location["country"],
        "country_code": location["country_code"],
        "latitude": round(float(location["latitude"]), 2),
        "longitude": round(float(location["longitude"]), 2),
        "temperature": round(float(current["temperature_2m"]), 1),
        "feels_like": round(float(current["apparent_temperature"]), 1),
        "humidity": int(round(float(current["relative_humidity_2m"]))),
        "wind_speed": round(float(current["wind_speed_10m"]), 1),
        "weather_code": weather_code,
        "condition": condition,
        "icon": icon,
        "is_day": bool(current.get("is_day", 1)),
        "updated_at": format_updated_time(current.get("time")),
        "timezone": forecast["timezone"],
    }


@app.route("/")
def index() -> str:
    """Render the SkyCAst web application."""
    return render_template("index.html")


@app.route("/api/weather", methods=["GET"])
def api_weather():
    """Return real-time weather JSON for the requested city."""
    city = request.args.get("city", "")
    try:
        data = get_weather_for_city(city)
        return jsonify(data), 200
    except WeatherServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    except Exception:
        logger.exception("Unexpected error while fetching weather data.")
        return (
            jsonify({"error": "An unexpected server error occurred. Please try again later."}),
            500,
        )


@app.route("/health", methods=["GET"])
def health():
    """Lightweight health check endpoint for deployment monitoring."""
    return jsonify({"status": "ok", "service": "SkyCAst"}), 200


@app.errorhandler(404)
def handle_not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Requested endpoint was not found."}), 404
    return render_template("index.html"), 404


@app.errorhandler(500)
def handle_internal_error(_error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "An unexpected server error occurred."}), 500
    return (
        "Internal server error. Please try again later.",
        500,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
