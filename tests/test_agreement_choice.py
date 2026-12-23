"""Lesson 95's remark («many colour words, and the forms that follow the gender are hard to get used to»): a pattern whose word follows its
noun's gender («Þetta er {colour} {noun}.») was practised in eight sentences of six colours, each form heard with no word on why it changed.
Once a lesson, the day such a pattern is practised, one of its words is said with a noun of each gender, the noun that decides named, and
each sentence asked again: the form is said as the choice its noun makes, as the number choice does (#439)."""
import unittest
from datetime import date, timedelta
from pathlib import Path

from audiolesson.content import load_curriculum
from audiolesson.exercises import Builder
from audiolesson.learner import ItemState, LearnerState
from audiolesson.planner import PlanConfig, Planner
from audiolesson.prompts import Prompts
from audiolesson.script import Script
from audiolesson.timing import Timing
from audiolesson.transitions import FORM_WORK_STAGES

TODAY = date(2026, 3, 1)
ROOT = Path(__file__).resolve().parent.parent
PATTERN = ["litur_noun", "blar", "bill", "bok", "hus", "thetta_er_noun"]


def _known(learner, ids, open_=False):
    for i in ids:
        learner.items[i] = ItemState(stage="meaning", durable_successes=2, successes=6, recalled=3, interval_days=30, introduced_lesson=5,
                                     last_outcome="not_recalled" if open_ else "recalled", due=(TODAY + timedelta(days=60)).isoformat(),
                                     last_practiced=(TODAY - timedelta(days=5)).isoformat())


class AgreementChoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT / "curricula" / "is-en")

    def planner(self, learner):
        return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=20, seed=1), today=TODAY)

    def test_one_word_in_a_noun_of_each_gender(self):
        learner = LearnerState("is", "en", "A1")
        _known(learner, PATTERN)
        found = {c.id: ls for c, ls in self.planner(learner).agreement_choice_candidates()}
        lines = found["litur_noun"]
        self.assertEqual([(s, noun, form) for s, _, noun, form, _ in lines],
                         [("Þetta er blár bíll.", "bíll", "blár"), ("Þetta er blá bók.", "bók", "blá"), ("Þetta er blátt hús.", "hús", "blátt")])
        self.assertEqual(lines[1][1], "This is a blue book.")
        self.assertEqual(lines[1][4], ["litur_noun", "bok", "blar"])

    def test_none_while_the_pattern_or_a_gender_is_missing_or_failing(self):
        learner = LearnerState("is", "en", "A1")
        _known(learner, [i for i in PATTERN if i != "hus"])
        self.assertNotIn("litur_noun", {c.id for c, _ in self.planner(learner).agreement_choice_candidates()}, "no neuter noun known")
        _known(learner, ["hus"])
        _known(learner, ["litur_noun"], open_=True)
        self.assertNotIn("litur_noun", {c.id for c, _ in self.planner(learner).agreement_choice_candidates()}, "a failing pattern is practised first")
        _known(learner, ["litur_noun"])
        p = self.planner(learner)
        self.assertIn("litur_noun", {c.id for c, _ in p.agreement_choice_candidates()})
        self.assertEqual(p.agreement_choice_candidates(practised=True), [], "only the day the pattern is practised")

    def test_the_exercise_names_the_noun_and_asks_each_again(self):
        learner = LearnerState("is", "en", "A1")
        _known(learner, PATTERN)
        construction, lines = next((c, ls) for c, ls in self.planner(learner).agreement_choice_candidates() if c.id == "litur_noun")
        b = Builder(self.cur, Prompts.load("en"), Timing(level="A1"), LearnerState("is", "en", "A1"))
        sc = Script(1, "t", "is", "en")
        ex = b.agreement_choice(sc, construction, lines)
        self.assertEqual((ex.kind, ex.stage), ("model", "agreement"))
        self.assertIn(ex.stage, FORM_WORK_STAGES, "the form work's way back closes it")
        narrated = [g.text for g in sc.segments if g.type == "narrate"]
        self.assertEqual(narrated[0], "One word, different forms: it follows the word it describes.")
        spoken = [g.text for g in sc.segments if g.type == "speak"]
        self.assertEqual(spoken, ["Þetta er blár bíll.", "bíll", "blár", "Þetta er blá bók.", "bók", "blá", "Þetta er blátt hús.", "hús", "blátt"],
                         "each sentence, then «With» the noun and the form it takes, in the Icelandic voice")
        self.assertEqual(narrated[1:4], ["With"] * 3)
        self.assertEqual([g.text for g in sc.segments if g.type == "answer"], ["Þetta er blá bók.", "Þetta er blátt hús.", "Þetta er blár bíll."],
                         "asked again in another order")


if __name__ == "__main__":
    unittest.main()
