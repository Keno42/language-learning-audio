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
        # review of #806: each sentence is asked from its meaning, the learner is given time to say it, then hears it
        asked = sc.segments[next(k for k, g in enumerate(sc.segments) if g.text == "Say each sentence."):]
        turns = [(g.type, g.role if g.type == "pause" else g.text) for g in asked if g.type in ("narrate", "answer") or (g.type == "pause" and g.role == "answer")]
        self.assertEqual(turns[1:], [("narrate", "Say: This is a blue book."), ("pause", "answer"), ("answer", "Þetta er blá bók."),
                                     ("narrate", "Say: This is a blue house."), ("pause", "answer"), ("answer", "Þetta er blátt hús."),
                                     ("narrate", "How do you say: This is a blue car."), ("pause", "answer"), ("answer", "Þetta er blár bíll.")],
                         "a cue, an answer pause and the Icelandic answer for each, in another order")

    def test_japanese_cues_say_the_colour_as_an_adjective(self):
        """Review of #806: in a sentence a colour is said as the adjective («これは青い本です»), not as its name («これは青本です»)."""
        cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang="ja")
        pattern = cur.by_id["litur_noun"]
        for colour, noun, meaning in (("blar", "bok", "これは青い本です。"), ("graenn", "hus", "これは緑の家です。"), ("raudur", "bill", "これは赤い車です。")):
            self.assertEqual(cur.resolve_slots(pattern, {"colour": cur.by_id[colour], "noun": cur.by_id[noun]})[1], meaning)
        self.assertEqual(cur.by_id["blar"].meaning, "青", "the word alone keeps its name")

    def test_a_lesson_that_practises_the_pattern_plays_one_and_records_it(self):
        """Review of #806: built whole, a lesson whose due reviews ask the pattern plays the choice once, after the pattern is asked, and the
        plan records it; without the pattern due, none."""
        from audiolesson.cli import _plan

        def build(due_pattern: bool):
            learner = LearnerState("is", "en", "A1")
            _known(learner, [i.id for i in self.cur.items if i.order <= max(self.cur.by_id[p].order for p in PATTERN)])
            if due_pattern:
                learner.items["litur_noun"].due = TODAY.isoformat()
            learner.lessons_completed = 60
            return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1, new_items=2, new_target=2.0),
                           today=TODAY).build()

        sc = build(True)
        chosen = [e for e in sc.exercises if e.stage == "agreement"]
        self.assertEqual(len(chosen), 1, [e.label for e in sc.exercises])
        self.assertEqual(sc.meta["agreement_choices"], [chosen[0].label])
        self.assertEqual(_plan(sc, self.cur)["agreement_choices"], [chosen[0].label], "plan.json records it")
        first_ask = next(e.index for e in sc.exercises if "litur_noun" in e.item_ids)
        self.assertLess(first_ask, chosen[0].index, "after the pattern is asked")
        self.assertEqual([e for e in build(False).exercises if e.stage == "agreement"], [], "not on a day the pattern is not practised")


if __name__ == "__main__":
    unittest.main()
