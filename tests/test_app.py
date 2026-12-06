import unittest
from unittest.mock import patch

from app import app


class TestWeatherEndpoint(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_returns_all_fields(self, mock_fetch):
        mock_fetch.return_value = {
            "temperature_2m_max": 22.0,
            "apparent_temperature_max": 25.0,
            "precipitation_probability_max": 10,
            "uv_index_max": 6.0,
            "hourly_temperature_2m": [15.0, 16.0, 17.0, 20.0, 22.0, 24.0, 25.0, 26.0, 24.0, 22.0, 20.0, 18.0],
            "hourly_time": [
                "2024-01-01T06:00", "2024-01-01T07:00", "2024-01-01T08:00",
                "2024-01-01T12:00", "2024-01-01T13:00", "2024-01-01T14:00",
                "2024-01-01T15:00", "2024-01-01T16:00", "2024-01-01T17:00",
                "2024-01-01T18:00", "2024-01-01T19:00", "2024-01-01T20:00",
            ],
        }
        resp = self.client.get("/api/weather?lat=52.52&lon=13.405")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["temperature_c"], 22.0)
        self.assertEqual(data["feels_like_c"], 25.0)
        self.assertEqual(data["icon"], "sun")
        self.assertIn("t-shirt", data["suggestions"])
        self.assertIn("sunglasses", data["suggestions"])
        self.assertIsInstance(data["day_part_suggestions"], list)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_missing_coordinates(self, mock_fetch):
        resp = self.client.get("/api/weather")
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertIn("error", data)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_invalid_coordinates(self, mock_fetch):
        resp = self.client.get("/api/weather?lat=abc&lon=def")
        self.assertEqual(resp.status_code, 400)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_out_of_range(self, mock_fetch):
        resp = self.client.get("/api/weather?lat=91&lon=0")
        self.assertEqual(resp.status_code, 400)
        resp = self.client.get("/api/weather?lat=0&lon=181")
        self.assertEqual(resp.status_code, 400)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_service_unavailable(self, mock_fetch):
        mock_fetch.side_effect = Exception("network down")
        resp = self.client.get("/api/weather?lat=0&lon=0")
        self.assertEqual(resp.status_code, 500)
        data = resp.get_json()
        self.assertIn("error", data)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_malformed_payload(self, mock_fetch):
        mock_fetch.return_value = None
        resp = self.client.get("/api/weather?lat=0&lon=0")
        self.assertEqual(resp.status_code, 500)

    @patch("app.weather_client.fetch_daily_weather")
    def test_weather_endpoint_missing_fields(self, mock_fetch):
        mock_fetch.return_value = {"temperature_2m_max": 20.0}
        resp = self.client.get("/api/weather?lat=0&lon=0")
        self.assertEqual(resp.status_code, 500)


if __name__ == "__main__":
    unittest.main()
