"""Review of #779: the post office is scenario B8, and its levels are a theme of their own («post»), so a trip profile that boosts B8 ranks them.
The town keeps its seven levels, so a learner's ``themes_done["town"]`` still counts the same levels."""
import unittest
from datetime import date
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import LearnerState
from audiolesson.planner import PlanConfig, Planner
from audiolesson.prompts import Prompts
from audiolesson.themes import load_themes, scenario_order
from audiolesson.timing import Timing

IS_EN = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


class PostThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(IS_EN)
        cls.scen = load_cando(IS_EN)
        cls.themes = load_themes(IS_EN, cls.cur, cls.scen)

    def target(self, boost=(), done=None):
        learner = LearnerState("is", "en", "A1")
        learner.themes_done.update(done or {})
        cfg = PlanConfig(minutes=30, themes=self.themes, theme_scenarios=scenario_order(self.scen, list(boost)))
        t = Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), cfg, today=date(2026, 3, 1)).theme_target()
        return (t[0].id, t[1]) if t else None

    def test_the_post_office_is_its_own_theme_of_b8(self):
        post = next(t for t in self.themes if t.id == "post")
        town = next(t for t in self.themes if t.id == "town")
        self.assertEqual(post.scenario, "B8")
        self.assertEqual(len(post.levels), 2)
        self.assertTrue(all("pakka" in " ".join(x.say for x in lv.turns) for lv in post.levels))
        self.assertEqual(len(town.levels), 7, "the town's levels stay as they were")
        self.assertFalse(any("pakka" in x.say for lv in town.levels for x in lv.turns))
        b8 = next(s for s in self.scen if s.id == "B8")
        self.assertIn("ma_eg_borga_med_korti", b8.items, "its success says it pays by card")
        self.assertFalse({"eg_er_med_pakka_sem_eg_aetla_ad_senda_til_japan", "er_posthusid_opid_i_dag"} & set(next(s for s in self.scen if s.id == "A8").items))

    def test_a_trip_that_boosts_b8_brings_the_post_office_first(self):
        self.assertEqual(self.target(boost=["B8"]), ("post", 0))
        self.assertNotEqual(self.target()[0], "post", "without the boost a Tier A theme comes first")

    def test_a_learner_part_way_through_the_town_goes_on_with_it(self):
        """The main learner had played six town levels by lesson 86: the town's next level is still its seventh."""
        self.assertEqual(self.target(done={t.id: len(t.levels) for t in self.themes if t.id not in ("town", "post")} | {"town": 6, "post": 2}), ("town", 6))
