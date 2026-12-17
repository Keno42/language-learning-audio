"""#759 option 2 (the owner, 2026-12-17: «as recommended»): once every ranked theme has played all its levels, no new level brings new material,
and the lesson's scene is a level played before. It is the one that says the most of the learner's weak items (open, reported hard, hesitated at
its latest ask, or with an ease fallen below the start), among rested themes, and a level so chosen rests ``weak_level_rest`` lessons."""
import unittest
from datetime import date
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import ItemState, LearnerState
from audiolesson.planner import PlanConfig, Planner
from audiolesson.prompts import Prompts
from audiolesson.themes import load_themes, scenario_order
from audiolesson.timing import Timing

IS_EN = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


class WeakestLevelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(IS_EN)
        scen = load_cando(IS_EN)
        cls.themes = load_themes(IS_EN, cls.cur, scen)
        cls.order = scenario_order(scen)
        cls.town = next(t for t in cls.themes if t.id == "town")

    def planner(self, learner):
        cfg = PlanConfig(minutes=30, themes=self.themes, theme_scenarios=self.order)
        return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), cfg, today=date(2026, 3, 1))

    def learner(self, done_all: bool):
        l = LearnerState("is", "en", "A1")
        l.lessons_completed = 120
        for t in self.themes:
            l.themes_done[t.id] = len(t.levels) if done_all else max(0, len(t.levels) - 1)
            l.themes_last[t.id] = 100
        for i in self.town.levels[2].items:
            l.items[i] = ItemState(stage="meaning", failures=1, last_outcome="not_recalled")
        return l

    def test_no_new_level_left_the_scene_is_the_level_with_the_weak_items(self):
        p = self.planner(self.learner(done_all=True))
        self.assertTrue(p.themes_exhausted())
        theme, n, _ = p.pick_theme()
        self.assertEqual((theme.id, n), ("town", 2))

    def test_a_weak_level_played_lately_waits(self):
        l = self.learner(done_all=True)
        l.levels_last["town:3"] = l.next_lesson_number() - 2
        theme, n, _ = self.planner(l).pick_theme()
        self.assertNotEqual((theme.id, n), ("town", 2))

    def test_what_makes_an_item_weak(self):
        l = LearnerState("is", "en", "A1")
        l.items["a"] = ItemState(last_outcome="recalled")
        l.items["b"] = ItemState(last_outcome="hesitated")
        l.items["c"] = ItemState(last_outcome="recalled", ease=2.0)
        l.items["d"] = ItemState(last_outcome="recalled", reported_hard="2026-02-28")
        l.items["e"] = ItemState(last_outcome="not_recalled")
        p = self.planner(l)
        self.assertEqual([i for i in "abcdef" if p.item_weak(i)], ["b", "c", "d", "e"])
