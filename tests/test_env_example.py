import os
import unittest

ENV_EXAMPLE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), '.env.example'
)


class TestEnvExample(unittest.TestCase):
    def test_env_example_exists(self):
        self.assertTrue(
            os.path.isfile(ENV_EXAMPLE_PATH),
            '.env.example must exist at the project root',
        )

    def test_env_example_contains_required_settings(self):
        with open(ENV_EXAMPLE_PATH, 'r', encoding='utf-8') as handle:
            content = handle.read()
        self.assertIn('FLASK_ENV', content)
        self.assertIn('PORT=5000', content)

    def test_env_example_contains_no_secrets(self):
        with open(ENV_EXAMPLE_PATH, 'r', encoding='utf-8') as handle:
            content = handle.read().upper()
        for token in ('API_KEY', 'TOKEN', 'PASSWORD', 'SECRET'):
            self.assertNotIn(token, content)


if __name__ == '__main__':
    unittest.main()
