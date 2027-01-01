import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('refresh_hosts', Path(__file__).parents[1] / 'scripts/refresh_hosts.py')
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

class RefreshTest(unittest.TestCase):
    def test_filters_samsung_and_preserves_other_records(self):
        text = '# Title: StevenBlack/hosts\n' + ''.join(f'0.0.0.0 host{i}.example\n' for i in range(50000))
        text += '0.0.0.0 samsung.example keep.example # comment\n'
        output = refresh.build(text.encode(), 'a' * 40)
        self.assertNotIn('samsung.example', output)
        self.assertIn('0.0.0.0 keep.example # comment', output)
        self.assertIn('# Upstream commit: ' + 'a' * 40, output)

    def test_rejects_small_or_invalid_sources(self):
        with self.assertRaises(ValueError):
            refresh.build(b'# Title: StevenBlack/hosts\n0.0.0.0 samsung.example\n', 'a' * 40)
        with self.assertRaises(ValueError):
            refresh.build(b'bad data', 'not-a-sha')

if __name__ == '__main__':
    unittest.main()
