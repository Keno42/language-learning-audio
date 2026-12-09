"""#327: a seasonal scenario's theme plays only on a trip in its season (``themes.in_season``): the holiday small talk (C2, winter holidays)
is not played to a learner travelling in summer, nor without a trip profile, when its items are not taught either."""
import unittest
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.themes import in_season, load_themes

ROOT = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


class ThemeSeasonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cur = load_curriculum(ROOT)
        cls.scenarios = load_cando(ROOT, cur)
        cls.themes = load_themes(ROOT, cur, cls.scenarios)

    def ids(self, season):
        return {t.id for t in in_season(self.themes, self.scenarios, season)}

    def test_the_holiday_scene_plays_in_its_season_only(self):
        self.assertIn("holidays", self.ids("winter-holidays"))
        self.assertNotIn("holidays", self.ids("summer"))
        self.assertNotIn("holidays", self.ids(None))

    def test_every_other_theme_plays_in_any_season(self):
        seasonal = {s.id for s in self.scenarios if s.season}
        everyday = {t.id for t in self.themes if t.scenario not in seasonal}
        self.assertTrue(everyday)
        for season in ("winter-holidays", "summer", None):
            self.assertLessEqual(everyday, self.ids(season), season)
