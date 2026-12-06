import unittest
from pathlib import Path


class TestFrontendPage(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).resolve().parent.parent / 'templates' / 'index.html'
        self.content = self.path.read_text(encoding='utf-8')

    def test_file_exists(self):
        self.assertTrue(self.path.exists())

    def test_has_heading(self):
        self.assertIn('<h1', self.content)

    def test_has_city_text_input(self):
        self.assertIn('<input type="text"', self.content)

    def test_has_submit_button(self):
        self.assertIn('<button', self.content)

    def test_has_result_card_area(self):
        self.assertIn('id="result"', self.content)

    def test_calls_geocode_endpoint(self):
        self.assertIn('/api/geocode', self.content)

    def test_calls_weather_endpoint(self):
        self.assertIn('/api/weather', self.content)

    def test_includes_svg_icons(self):
        self.assertIn('<svg', self.content)
        self.assertIn('sun', self.content.lower())
        self.assertIn('rain', self.content.lower())

    def test_mobile_viewport_meta(self):
        self.assertIn('viewport', self.content)

    def test_no_frontend_frameworks(self):
        lowered = self.content.lower()
        self.assertNotIn('react', lowered)
        self.assertNotIn('vue', lowered)
        self.assertNotIn('angular', lowered)


if __name__ == '__main__':
    unittest.main()
