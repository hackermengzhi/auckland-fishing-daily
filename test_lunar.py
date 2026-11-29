"""Exercise lunar formatting without triggering weather/tide requests."""
import ast
from datetime import date, datetime
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo


class LunarFormattingTests(unittest.TestCase):
    def setUp(self):
        tree = ast.parse(Path(__file__).with_name('fetch.py').read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'lunar')
        namespace = {'obs': object(), 'DAY': date(2026, 11, 28), 'TZ': ZoneInfo('Pacific/Auckland')}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), 'fetch.py', 'exec'), namespace)
        self.lunar = namespace['lunar']

    def test_no_event_returns_dash(self):
        self.assertEqual(self.lunar(lambda *a, **kw: None), '—')

    def test_missing_event_exception_returns_dash(self):
        def absent(*a, **kw):
            raise ValueError('No moonrise on this date')
        self.assertEqual(self.lunar(absent), '—')

    def test_event_preserves_local_time(self):
        self.assertEqual(self.lunar(lambda *a, **kw: datetime(2026, 11, 28, 5, 42)), '05:42')


if __name__ == '__main__':
    unittest.main()
