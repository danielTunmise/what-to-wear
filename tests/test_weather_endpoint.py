import unittest
from unittest.mock import patch

from app import app


class TestWeatherEndpoint(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("app.suggestion_engine.build_layered_suggestions")
    @patch("app.suggestion_engine.build_suggestions")
    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_returns_all_fields(
        self, mock_fetch, mock_build_suggestions, mock_build_layered
    ):
        mock_fetch.return_value = {
            "temperature_2m_max": 22.0,
            "apparent_temperature_max": 25.0,
            "precipitation_probability_max": 10,
            "uv_index_max": 3.0,
            "hourly_temperature_2m": [10.0, 11.0, 20.0, 21.0, 22.0, 15.0, 14.0],
            "hourly_time": [
                "2024-01-01T06:00",
                "2024-01-01T07:00",
                "2024-01-01T12:00",
                "2024-01-01T13:00",
                "2024-01-01T14:00",
                "2024-01-01T18:00",
                "2024-01-01T19:00",
            ],
        }
        mock_build_suggestions.return_value = ("sun", ["t-shirt"])
        mock_build_layered.return_value = ["light jacket for morning, remove later"]

        response = self.client.get("/api/weather?lat=52.52&lon=13.405")

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["temperature_c"], 22.0)
        self.assertEqual(data["feels_like_c"], 25.0)
        self.assertEqual(data["icon"], "sun")
        self.assertEqual(data["suggestions"], ["t-shirt"])
        self.assertEqual(
            data["day_part_suggestions"],
            ["light jacket for morning, remove later"],
        )

        mock_fetch.assert_called_once_with(52.52, 13.405)
        mock_build_suggestions.assert_called_once_with(22.0, 10, 3.0)
        mock_build_layered.assert_called_once_with(
            22.0,
            25.0,
            [10.0, 11.0, 20.0, 21.0, 22.0, 15.0, 14.0],
            [
                "2024-01-01T06:00",
                "2024-01-01T07:00",
                "2024-01-01T12:00",
                "2024-01-01T13:00",
                "2024-01-01T14:00",
                "2024-01-01T18:00",
                "2024-01-01T19:00",
            ],
        )

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_invalid_coordinates(self, mock_fetch):
        response = self.client.get("/api/weather?lat=not-a-number&lon=13.405")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "Invalid coordinates")
        mock_fetch.assert_not_called()

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_missing_coordinates(self, mock_fetch):
        response = self.client.get("/api/weather")
        self.assertEqual(response.status_code, 400)
        mock_fetch.assert_not_called()

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_service_unavailable(self, mock_fetch):
        mock_fetch.return_value = None
        response = self.client.get("/api/weather?lat=52.52&lon=13.405")
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["error"], "Weather service unavailable")

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_malformed_payload(self, mock_fetch):
        mock_fetch.return_value = {"temperature_2m_max": 22.0}
        response = self.client.get("/api/weather?lat=52.52&lon=13.405")
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["error"], "Weather service unavailable")


if __name__ == "__main__":
    unittest.main()
