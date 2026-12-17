"""#775: a pick-out turn is tired by its numbers and, until it has rested twice ``pick_out_rested_lessons``, by the lessons it still lacks. Tired by its
numbers alone, a turn with none was never tired: lesson 88's learner heard small talk's «Ég er frá Akureyri, en ég bý í Reykjavík.» every fourth lesson,
the lesson its rest ended, and was bored by it."""
import copy
import unittest
from datetime import date, timedelta
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import LearnerState
from audiolesson.planner import PlanConfig, Planner, apply_to_learner, pick_out_turn_order, rest_tired
from audiolesson.prompts import Prompts
from audiolesson.themes import load_themes, scenario_order
from audiolesson.timing import Timing

TODAY = date(2026, 3, 1)
IS_EN = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


class RestTiredTests(unittest.TestCase):
    def test_a_turn_is_tired_by_the_lessons_it_lacks_of_three_rests(self):
        # building lesson 92 with a rest of 3: heard in lesson 88, the turn lacks 5 of its 9 lessons; heard in 83 or before, or never, it lacks none
        self.assertEqual(rest_tired(88, 92, 3), 5)
        self.assertEqual(rest_tired(86, 92, 3), 3)
        self.assertEqual(rest_tired(83, 92, 3), 0)
        self.assertEqual(rest_tired(60, 92, 3), 0)
        self.assertEqual(rest_tired(0, 92, 3), 0, "never heard")
        self.assertEqual(rest_tired(0, 5, 3), 0, "never heard, early in the course: 0 is no lesson, not a recent one")

    def test_rested_once_it_waits_behind_a_turn_with_a_number_said_once(self):
        """The case lesson 88 found: a turn with no number, rested its three lessons, against a turn whose number the lesson said once and rested
        long. Ordered by numbers alone the first won every time its rest ended."""
        no_number = 0 + rest_tired(88, 92, 3)
        one_number = 1 + rest_tired(80, 92, 3)
        self.assertGreater(no_number, one_number)

    def test_the_turn_order_puts_a_numberless_turn_rested_once_behind_a_long_rested_one(self):
        """Review of #776: the planner's own sort key, at lesson 92 with a rest of 3. A turn with no number, last heard in lesson 88, against a turn
        last heard in lesson 80 whose value says one number the lesson has said: the second comes first. Without the rest's penalty the first did."""
        no_number = pick_out_turn_order(88, (0, (1, 0)), (), (), 92, 3)
        one_number = pick_out_turn_order(80, (1, (1, 0)), (), (), 92, 3)
        self.assertLess(one_number, no_number)
        self.assertLess(pick_out_turn_order(0, (0, (1, 0)), (), (), 92, 3), pick_out_turn_order(80, (1, (1, 0)), (), (), 92, 3), "never heard first")
        self.assertGreater(pick_out_turn_order(90, (0, (1, 0)), (), (), 92, 3), one_number, "heard in the last three lessons: after every other")


class PickOutRestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(IS_EN)
        scen = load_cando(IS_EN)
        cls.themes = load_themes(IS_EN, cls.cur, scen)
        cls.order = scenario_order(scen)

    def build(self, learner, day):
        cfg = PlanConfig(minutes=30, new_target=8, themes=self.themes, theme_scenarios=self.order)
        return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), cfg, today=day).build()

    @staticmethod
    def turns(sc) -> list[tuple[str, str]]:
        """(turn, answer) of each pick-out, in the order the lesson asks them; the turn as the listening log keys it («theme:smalltalk:1:4»)."""
        out = []
        for e in sc.exercises:
            if e.kind == "pick_out" and e.label.startswith("theme:"):
                said = [g.text for g in sc.segments if g.exercise == e.index and g.type == "answer" and g.text]
                if said:
                    out.append((":".join(e.label.split(":")[:4]), said[0]))
        return out

    def test_a_turn_rested_once_waits_for_the_long_rested(self):
        """The same lesson built twice from one learner state: the second time, the lesson's first pick-out turn, last heard longer ago or never, is
        logged as heard four lessons before (rested once, not twice). It is asked later, or not at all; its numbers are as tired."""
        cfg = PlanConfig()
        l, day = LearnerState("is", "en", "A1"), TODAY
        checked = moved = 0
        for k in range(1, 31):
            sc = self.build(l, day)
            if k >= 18:
                plain = self.build(copy.deepcopy(l), day)
                asked = self.turns(plain)
                first = asked[0][0] if len(asked) > 1 else None
                rested_once = l.next_lesson_number() - (cfg.pick_out_rested_lessons + 1)
                if first is not None and l.listening_log.get(first, 0) < rested_once:
                    fresh = copy.deepcopy(l)
                    fresh.listening_log[first] = rested_once
                    again = [turn for turn, _ in self.turns(self.build(fresh, day))]
                    at = lambda turns: turns.index(first) if first in turns else len(turns)
                    before = [turn for turn, _ in asked]
                    self.assertGreaterEqual(at(again), at(before), f"lesson {k}: {first} rested once, asked sooner")
                    moved += at(again) > at(before)
                    checked += 1
            apply_to_learner(sc, l, day)
            l.report([], [], day + timedelta(days=1), lesson_number=k, recalled=sc.meta["new_items"])
            day += timedelta(days=1)
        self.assertGreater(checked, 3, "lessons with pick-outs (a test over none proves nothing)")
        self.assertGreater(moved, 0, "and in some the turn rested once waited for others")


if __name__ == "__main__":
    unittest.main()
