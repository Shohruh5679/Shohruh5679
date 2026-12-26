from datetime import date, timedelta
import importlib.util
from pathlib import Path
import unittest
from xml.etree import ElementTree

SPEC = importlib.util.spec_from_file_location("generate_stats", Path(__file__).resolve().parents[1] / "scripts" / "generate_stats.py")
stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stats)


class StreakTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 27)
        self.start = self.today - timedelta(days=364)

    def test_unfinished_today_keeps_yesterdays_streak(self):
        days = {self.today - timedelta(days=offset): 1 for offset in (1, 2, 3)}
        self.assertEqual(stats.streaks(days, self.today, self.start), (3, 3))

    def test_gap_breaks_current_but_preserves_longest(self):
        days = {self.today - timedelta(days=offset): 1 for offset in (2, 3, 4)}
        self.assertEqual(stats.streaks(days, self.today, self.start), (0, 3))

    def test_window_excludes_older_activity(self):
        days = {self.today - timedelta(days=offset): 1 for offset in range(500)}
        self.assertEqual(stats.streaks(days, self.today, self.start), (365, 365))

    def test_today_continues_yesterdays_streak(self):
        days = {self.today: 2, self.today - timedelta(days=1): 1}
        self.assertEqual(stats.streaks(days, self.today, self.start), (2, 2))

    def test_cards_remain_valid_with_empty_language_data(self):
        data = {"today": self.today, "start": self.start, "days": {}, "repos": 0, "stars": 0, "followers": 0, "languages": {}, "colors": {}}
        cards = stats.build_cards(data)
        self.assertEqual(len(cards), 4)
        for value in cards.values():
            ElementTree.fromstring(value)
        self.assertIn("No public language data", cards["languages.svg"])


if __name__ == "__main__":
    unittest.main()
