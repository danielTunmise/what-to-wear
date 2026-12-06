import json
import unittest
from unittest.mock import MagicMock, patch

import urllib.error

from weather_client import (
    STAND_IN_DAILY_WEATHER,
    STAND_IN_GEOCODE,
    fetch_daily_weather,
    geocode_city,
)


def _mock_json_response(payload):
    mock = MagicMock()
    mock.read.return_value = json.dumps(payload).encode("utf-8")
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False
    return mock


class TestWeatherClient(unittest.TestCase):
    @patch("weather_client.urllib.request.urlopen")
    def test_geocode_city_returns_first_result(self, mock_urlopen):
        mock_urlopen.return_value = _mock_json_response({
            "results": [
                {"latitude": 52.52, "longitude": 13.405, "name": "Berlin"}
            ]
        })
        result = geocode_city("Berlin")
        self.assertEqual(
            result,
            {"latitude": 52.52, "longitude": 13.405, "name": "Berlin"},
        )
        self.assertIn("name=Berlin", mock_urlopen.call_args[0][0])

    @patch("weather_client.urllib.request.urlopen")
    def test_geocode_city_returns_none_when_no_results(self, mock_urlopen):
        mock_urlopen.return_value = _mock_json_response({"results": []})
        self.assertIsNone(geocode_city("Nowhere"))

    @patch("weather_client.urllib.request.urlopen")
    def test_geocode_city_returns_stand_in_on_network_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("network down")
        result = geocode_city("Anywhere")
        self.assertEqual(result, STAND_IN_GEOCODE)
        self.assertIsNot(result, STAND_IN_GEOCODE)

    @patch("weather_client.urllib.request.urlopen")
    def test_fetch_daily_weather_returns_today_values(self, mock_urlopen):
        hourly_temps = [
            14.0, 13.5, 13.0, 12.5, 12.0, 12.5, 14.0, 16.0, 18.0, 20.0,
            21.5, 22.5, 22.0, 21.0, 20.0, 19.0, 18.0, 17.0, 16.0, 15.5,
            15.0, 14.5, 14.0, 13.5,
        ]
        hourly_times = [
            "2024-01-15T{:02d}:00".format(hour) for hour in range(24)
        ]
        mock_urlopen.return_value = _mock_json_response({
            "daily": {
                "temperature_2m_max": [22.5],
                "apparent_temperature_max": [24.0],
                "precipitation_probability_max": [10],
                "uv_index_max": [6.0],
            },
            "hourly": {
                "temperature_2m": hourly_temps,
                "time": hourly_times,
            },
        })
        result = fetch_daily_weather(52.52, 13.405)
        self.assertEqual(
            result,
            {
                "temperature_2m_max": 22.5,
                "apparent_temperature_max": 24.0,
                "precipitation_probability_max": 10,
                "uv_index_max": 6.0,
                "hourly_temperature_2m": hourly_temps,
                "hourly_time": hourly_times,
            },
        )
        url = mock_urlopen.call_args[0][0]
        self.assertIn("timezone=auto", url)
        self.assertIn("temperature_2m_max", url)

    @patch("weather_client.urllib.request.urlopen")
    def test_fetch_daily_weather_returns_stand_in_on_network_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("network down")
        result = fetch_daily_weather(0, 0)
        self.assertEqual(result, STAND_IN_DAILY_WEATHER)
        self.assertIsNot(result, STAND_IN_DAILY_WEATHER)

    @patch("weather_client.urllib.request.urlopen")
    def test_fetch_daily_weather_returns_none_on_bad_payload(self, mock_urlopen):
        mock_urlopen.return_value = _mock_json_response({"daily": {}})
        self.assertIsNone(fetch_daily_weather(52.52, 13.405))


if __name__ == "__main__":
    unittest.main()

