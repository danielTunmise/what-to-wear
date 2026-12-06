import os
from flask import Flask, jsonify, request, send_from_directory

import weather_client
import suggestion_engine

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def index():
    return send_from_directory("templates", "index.html")


@app.route("/api/geocode", methods=["GET"])
def geocode_endpoint():
    city = request.args.get("city")
    if not city or not isinstance(city, str) or not city.strip():
        return jsonify({"error": "City not found"}), 404

    try:
        result = weather_client.geocode_city(city.strip())
    except Exception:
        return jsonify({"error": "Geocoding service unavailable"}), 500

    if result is None:
        return jsonify({"error": "City not found"}), 404

    if result == weather_client.STAND_IN_GEOCODE:
        return jsonify({"error": "Geocoding service unavailable"}), 500

    return jsonify(result), 200


@app.route("/api/weather", methods=["GET"])
def weather_endpoint():
    lat_str = request.args.get("lat")
    lon_str = request.args.get("lon")

    try:
        lat = float(lat_str)
        lon = float(lon_str)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid coordinates"}), 400

    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        return jsonify({"error": "Invalid coordinates"}), 400

    try:
        weather_data = weather_client.fetch_daily_weather(lat, lon)
    except Exception:
        return jsonify({"error": "Weather service unavailable"}), 500

    if weather_data is None:
        return jsonify({"error": "Weather service unavailable"}), 500

    try:
        temp_max = weather_data["temperature_2m_max"]
        apparent_temp_max = weather_data["apparent_temperature_max"]
        precip_prob_max = weather_data["precipitation_probability_max"]
        uv_max = weather_data["uv_index_max"]
        hourly_temperatures = weather_data["hourly_temperature_2m"]
        hourly_times = weather_data["hourly_time"]
    except (KeyError, TypeError):
        return jsonify({"error": "Weather service unavailable"}), 500

    icon, suggestions = suggestion_engine.build_suggestions(temp_max, precip_prob_max, uv_max)
    day_part_suggestions = suggestion_engine.build_layered_suggestions(
        temp_max, apparent_temp_max, hourly_temperatures, hourly_times
    )

    return jsonify({
        "temperature_c": temp_max,
        "feels_like_c": apparent_temp_max,
        "icon": icon,
        "suggestions": suggestions,
        "day_part_suggestions": day_part_suggestions,
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
