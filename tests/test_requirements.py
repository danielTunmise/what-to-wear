import os
import unittest


class TestRequirementsFile(unittest.TestCase):
    def test_requirements_contains_only_pinned_flask(self):
        root = os.path.dirname(os.path.dirname(__file__))
        path = os.path.join(root, 'requirements.txt')
        with open(path, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip()]
        self.assertEqual(lines, ['Flask==3.0.3'])


if __name__ == '__main__':
    unittest.main()
