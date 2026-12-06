import unittest

from suggestion_engine import build_suggestions


class TestBuildSuggestions(unittest.TestCase):
    def test_cold_sunny(self):
        icon, suggestions = build_suggestions(5.0, 10, 3.0)
        self.assertEqual(icon, "sun")
        self.assertEqual(suggestions, ["coat"])

    def test_boundary_ten_is_light_jacket(self):
        _, suggestions = build_suggestions(10.0, 0, 0)
        self.assertEqual(suggestions, ["light jacket"])

    def test_boundary_twenty_is_light_jacket(self):
        _, suggestions = build_suggestions(20.0, 0, 0)
        self.assertEqual(suggestions, ["light jacket"])

    def test_above_twenty_is_t_shirt(self):
        _, suggestions = build_suggestions(21.0, 0, 0)
        self.assertEqual(suggestions, ["t-shirt"])

    def test_thirty_two_is_not_extreme_heat(self):
        _, suggestions = build_suggestions(32.0, 0, 0)
        self.assertEqual(suggestions, ["t-shirt"])

    def test_extreme_heat_adds_light_clothes_and_water(self):
        _, suggestions = build_suggestions(33.0, 0, 0)
        self.assertEqual(suggestions, ["t-shirt", "light clothes and water"])

    def test_rain_icon_and_umbrella_over_thirty(self):
        icon, suggestions = build_suggestions(15.0, 31, 0)
        self.assertEqual(icon, "rain")
        self.assertEqual(suggestions, ["light jacket", "umbrella"])

    def test_thirty_precip_is_sun_no_umbrella(self):
        icon, suggestions = build_suggestions(15.0, 30, 0)
        self.assertEqual(icon, "sun")
        self.assertEqual(suggestions, ["light jacket"])

    def test_uv_over_five_adds_sunglasses(self):
        _, suggestions = build_suggestions(15.0, 0, 5.1)
        self.assertEqual(suggestions, ["light jacket", "sunglasses"])

    def test_uv_five_is_no_sunglasses(self):
        _, suggestions = build_suggestions(15.0, 0, 5.0)
        self.assertEqual(suggestions, ["light jacket"])

    def test_all_conditions(self):
        icon, suggestions = build_suggestions(35.0, 40, 7.0)
        self.assertEqual(icon, "rain")
        self.assertEqual(
            suggestions,
            ["t-shirt", "light clothes and water", "umbrella", "sunglasses"],
        )


if __name__ == "__main__":
    unittest.main()
