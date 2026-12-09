"""#281 finding 1 (one decision, one place): the sentence a part is asked in, and how often a sentence was asked, are the planner's own methods
(``Planner.part_whole``, ``sentence_asks``, ``asked_times``, ``said_in_sentence``, ``holds_sentence``), read from the builder and the script
alone, so each step of the build loop gets one answer and each can be tested without building a lesson."""
import unittest
from datetime import date
from pathlib import Path

from audiolesson.content import load_curriculum
from audiolesson.exercises import Builder
from audiolesson.learner import LearnerState
from audiolesson.planner import PlanConfig, Planner, _BuildState
from audiolesson.prompts import Prompts
from audiolesson.script import Script
from audiolesson.timing import Timing

ROOT = Path(__file__).resolve().parent.parent


class PlannerPartsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT / "curricula" / "is-en")

    def setUp(self):
        self.learner = LearnerState("is", "en", "A1")
        self.planner = Planner(self.cur, self.learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30), today=date(2026, 3, 1))
        self.b = Builder(self.cur, Prompts.load("en"), Timing(level="A1"), self.learner)

    def test_a_part_is_asked_in_the_sentence_it_was_taught_in_today(self):
        taught = {"through": "thetta_er_adj", "answer": "Þetta er hættulegt.", "meaning": "This is dangerous."}
        self.b.wholes_taught["haett"] = taught
        whole = self.planner.part_whole(self.b, self.cur.by_id["haett"])
        self.assertEqual((whole["answer"], whole["through"]), (taught["answer"], taught["through"]), "the pattern is not met: asked as taught")

    def test_how_often_a_sentence_and_an_item_were_asked(self):
        sc = Script(1, "t", "is", "en")
        sc.new_exercise("recall", "meaning", ["takk"], "meaning: Takk.")
        sc.new_exercise("generative", "recombine", ["eg_aetla_ad_fa", "kaffi"], "recombine: Ég ætla að fá kaffi.")
        sc.new_exercise("recall", "meaning", ["takk_fyrir", "takk"], "meaning: Takk fyrir.")
        self.assertEqual(Planner.sentence_asks(sc, "takk"), 1, "by its words, whatever path asked it")
        self.assertEqual(Planner.sentence_asks(sc, "Ég ætla að fá kaffi."), 1)
        self.assertEqual(Planner.asked_times(sc, self.cur.by_id["takk"]), 2)
        self.assertTrue(Planner.said_in_sentence(sc, self.cur.by_id["kaffi"]), "in a generated sentence")
        self.assertTrue(Planner.said_in_sentence(sc, self.cur.by_id["takk"]), "inside a whole that holds it")
        self.assertFalse(Planner.said_in_sentence(sc, self.cur.by_id["takk_fyrir"]), "asked as itself, not inside a sentence")


    def test_a_pattern_s_sentence_asked_to_its_cap_is_spent(self):
        """#336: a part is not asked through a pattern's sentence past ``construction_asks_per_filling``, nor bare in its place (#270); not while
        the bare cap has lapsed (``state.bare_cap`` 0)."""
        whole = {"through": "thetta_er_adj", "answer": "Þetta er hættulegt.", "meaning": "This is dangerous."}
        self.b.wholes_taught["haett"] = whole
        sc = Script(1, "t", "is", "en")
        state = _BuildState(bare_cap=self.planner.cfg.max_bare_uses, sc=sc, b=self.b)
        cap = self.planner.cfg.construction_asks_per_filling
        for k in range(cap):
            self.assertFalse(self.planner.whole_spent(sc, state, whole), k)
            sc.new_exercise("recall", "meaning", ["thetta_er_adj"], "meaning: Þetta er hættulegt.")
        self.assertTrue(self.planner.whole_spent(sc, state, whole))
        self.assertTrue(self.planner.part_sentence_capped(self.b, sc, state, self.cur.by_id["haett"]))
        self.assertFalse(self.planner.whole_spent(sc, _BuildState(bare_cap=0, sc=sc, b=self.b), whole), "the bare cap lapsed: nothing else is left")
        self.assertFalse(self.planner.whole_spent(sc, state, {"through": "takk", "answer": "Takk.", "meaning": "Thanks."}), "a line, not a pattern")


if __name__ == "__main__":
    unittest.main()
