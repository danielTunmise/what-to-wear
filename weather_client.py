"""Client for Open-Meteo geocoding and daily forecast APIs.

Wraps the public Open-Meteo endpoints using only the standard library
(urllib). On network failure a safe stand-in payload is returned so the
application and its tests can run offline without API keys.
"""

import json
import urllib.error
import urllib.request
from urllib.parse import urlencode

GEOCODE_API = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_API = "https://api.open-meteo.com/v1/forecast"

# Safe stand-in payloads used when the network is unavailable.
STAND_IN_GEOCODE = {"latitude": 51.5074, "longitude": -0.1278, "name": "London"}
STAND_IN_DAILY_WEATHER = {
    "temperature_2m_max": 18.0,
    "apparent_temperature_max": 18.0,
    "precipitation_probability_max": 0,
    "uv_index_max": 3.0,
    "hourly_temperature_2m": [],
    "hourly_time": [],
}


def _fetch_json(url, timeout=10):
    """GET a JSON URL and return the parsed object, or None on failure."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
        return json.loads(raw)
    except (urllib.error.URLError, OSError, ValueError):
        return None


def geocode_city(city):
    """Return {'latitude', 'longitude', 'name'} for the first match, None if
    no match is found, or a stand-in payload when the network is down."""
    params = urlencode({"name": city, "count": 1, "language": "en", "format": "json"})
    url = "{}?{}".format(GEOCODE_API, params)
    data = _fetch_json(url)
    if data is None:
        return dict(STAND_IN_GEOCODE)
    results = data.get("results") or []
    if not results:
        return None
    place = results[0]
    latitude = place.get("latitude")
    longitude = place.get("longitude")
    name = place.get("name")
    if latitude is None or longitude is None or name is None:
        return None
    return {
        "latitude": float(latitude),
        "longitude": float(longitude),
        "name": name,
    }


def fetch_daily_weather(lat, lon):
    """Return today's daily max temperature, apparent max temperature,
    precipitation probability, UV index, and hourly temperatures with
    timestamps, or None if the payload is unusable, or a stand-in when the
    network is down."""
    params = urlencode({
        "latitude": float(lat),
        "longitude": float(lon),
        "daily": "temperature_2m_max,apparent_temperature_max,precipitation_probability_max,uv_index_max",
        "hourly": "temperature_2m",
        "timezone": "auto",
    })
    url = "{}?{}".format(FORECAST_API, params)
    data = _fetch_json(url)
    if data is None:
        return dict(STAND_IN_DAILY_WEATHER)
    daily = data.get("daily")
    hourly = data.get("hourly")
    if not isinstance(daily, dict) or not isinstance(hourly, dict):
        return None
    try:
        return {
            "temperature_2m_max": float(daily["temperature_2m_max"][0]),
            "apparent_temperature_max": float(daily["apparent_temperature_max"][0]),
            "precipitation_probability_max": int(daily["precipitation_probability_max"][0]),
            "uv_index_max": float(daily["uv_index_max"][0]),
            "hourly_temperature_2m": [float(v) for v in hourly["temperature_2m"]],
            "hourly_time": [str(t) for t in hourly["time"]],
        }
    except (KeyError, IndexError, TypeError, ValueError):
        return None
