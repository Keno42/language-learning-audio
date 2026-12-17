"""#759 option 2 (the owner, 2026-12-17: «as recommended»): once every ranked theme has played all its levels, no new level brings new material,
and the lesson's scene is a level played before. It is the one that says the most of the learner's weak items (open, reported hard, hesitated at
its latest ask, or with an ease fallen below the start), among rested themes, and a level so chosen rests ``weak_level_rest`` lessons."""
import unittest
from datetime import date
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import ItemState, LearnerState
from audiolesson.planner import PlanConfig, Planner, _Scenes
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

    def test_the_only_weak_level_resting_another_rested_level_plays(self):
        """Review of #782: at lesson 121, supermarket 5 is the only level with a weak item and was played in lesson 118. It rests its six lessons:
        the scene is a level played at least six lessons ago, not supermarket 5 again by the usual replay order."""
        l = LearnerState("is", "en", "A1")
        l.lessons_completed = 120
        for t in self.themes:
            l.themes_done[t.id] = len(t.levels)
            l.themes_last[t.id] = 110
            for n in range(len(t.levels)):
                l.levels_last[f"{t.id}:{n + 1}"] = 110
        market = next(t for t in self.themes if t.id == "supermarket")
        l.themes_last["supermarket"] = l.levels_last["supermarket:5"] = 118
        elsewhere = {i for t in self.themes for k, lv in enumerate(t.levels) if (t.id, k) != ("supermarket", 4) for i in lv.items}
        only_there = [i for i in market.levels[4].items if i not in elsewhere]
        self.assertTrue(only_there)
        for i in only_there:
            l.items[i] = ItemState(stage="meaning", failures=1, last_outcome="not_recalled")
        theme, n, _ = self.planner(l).pick_theme()
        self.assertNotEqual(theme.id, "supermarket", "the supermarket was played three lessons ago")
        self.assertGreaterEqual(121 - l.levels_last[f"{theme.id}:{n + 1}"], 6)

    def test_spare_time_hears_the_level_with_the_weak_items_again(self):
        """Review of #782: the level heard again in spare time is the one with the weak items (town 3), not the one played longest ago (café 1)."""
        l = self.learner(done_all=True)
        for t in self.themes:
            for n in range(len(t.levels)):
                l.levels_last[f"{t.id}:{n + 1}"] = 110
        l.levels_last["cafe:1"] = 60
        scenes = _Scenes(self.planner(l), None, None, ())
        theme, n = scenes.pick_heard_theme()
        self.assertEqual((theme.id, n), ("town", 2))

    def test_what_makes_an_item_weak(self):
        l = LearnerState("is", "en", "A1")
        l.items["a"] = ItemState(last_outcome="recalled")
        l.items["b"] = ItemState(last_outcome="hesitated")
        l.items["c"] = ItemState(last_outcome="recalled", ease=2.0)
        l.items["d"] = ItemState(last_outcome="recalled", reported_hard="2026-02-28")
        l.items["e"] = ItemState(last_outcome="not_recalled")
        p = self.planner(l)
        self.assertEqual([i for i in "abcdef" if p.item_weak(i)], ["b", "c", "d", "e"])
