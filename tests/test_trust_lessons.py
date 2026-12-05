"""The trust check in the lessons (the owner, 2026-11-28; G10, #631): the planner says only lines none of whose pairs of neighbouring words is
missing from every Icelandic text (``PlanConfig.trusted``, on by default; ``generate --untrusted`` turns it off). An item, a pattern's
sentence, the sentence a part is asked in, a theme level, a dialogue or a note with such a pair is passed over, a line the learner met before
the check came included; a pair not looked up yet holds nothing back."""

from __future__ import annotations

import dataclasses
import random
import unittest
from datetime import date, timedelta
from pathlib import Path

from audiolesson import trust
from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import LearnerState
from audiolesson.planner import PlanConfig, Planner, apply_to_learner
from audiolesson.prompts import Prompts
from audiolesson.themes import load_themes
from audiolesson.timing import Timing

IS = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


def course(cur, lessons: int, trusted: bool = True, themes=(), scenarios=(), priority=(), untrusted_first: int = 0) -> tuple[LearnerState, list]:
    """``untrusted_first``: lessons built with the check off before it is on, as for a learner taught before the table came."""
    learner, day, scripts = LearnerState("is", "en"), date(2026, 1, 5), []
    for n in range(lessons):
        cfg = PlanConfig(minutes=30, trusted=trusted and n >= untrusted_first, themes=list(themes), theme_scenarios=list(scenarios), priority=list(priority))
        sc = Planner(cur, learner, Prompts.load("en"), Timing(level="A1"), cfg, today=day).build()
        apply_to_learner(sc, learner, day)
        day += timedelta(days=1)
        scripts.append(sc)
    return learner, scripts


def said(scripts) -> list[str]:
    return [s.text for sc in scripts for s in sc.segments if s.type in ("speak", "answer") and (s.lang or "").startswith("is") and s.text]


class TrustInLessonsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(IS)
        cls.scenarios = load_cando(IS, cls.cur)
        cls.themes = load_themes(IS, cls.cur, cls.scenarios)

    def table(self, pairs: dict[str, int], confirmed: dict[str, str] | None = None):
        return dataclasses.replace(self.cur, trust=trust.Trust(pairs=pairs, confirmed=confirmed or {}))

    def planner(self, cur, trusted: bool = True) -> Planner:
        return Planner(cur, LearnerState("is", "en"), Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, trusted=trusted))

    def test_a_worked_example_takes_an_allowed_filling_or_none(self):
        """Review of #634: a worked example whose sentence the check refuses takes a filling the learner has that it allows; with none (every
        filler refused, or the part taken out next refused itself) there is no example, never the refused one."""
        from audiolesson.exercises import NoAllowedSentence

        pattern = self.cur.by_id["erud_thid_med"]  # «Eruð þið með {thing}?», example «mjólk»
        p = self.planner(self.table({"með mjólk": 0}))
        p.builder.in_lesson.update({"mjolk", "peysu"})
        self.assertEqual(p.builder.worked_example_fills(pattern)["thing"].id, "peysu", "the allowed one the learner has")
        p = self.planner(self.table({"með mjólk": 0, "með peysu": 0}))
        p.builder.in_lesson.update({"mjolk", "peysu"})
        self.assertIsNone(p.builder.worked_example_fills(pattern), "every filler the learner has is refused")
        p = self.planner(self.table({"með mjólk": 0}))
        p.builder.in_lesson.update({"mjolk", "peysu"})
        self.assertIsNone(p.builder.worked_example_fills(pattern, {"thing": self.cur.by_id["mjolk"]}), "the part taken out next is refused itself")
        with self.assertRaises(NoAllowedSentence):
            p2 = self.planner(self.table({"með mjólk": 0, "með peysu": 0}))
            p2.builder.in_lesson.update({"mjolk", "peysu"})
            from audiolesson.script import Script
            p2.builder.recall(Script(1, "t", "is", "en"), pattern, "meaning")

    def test_a_part_whose_first_sentence_is_unusual_is_asked_in_the_next_one(self):
        """#631: a part is asked in a sentence of a pattern the learner has (``review_wholes.whole_for``), and the trust check judges that sentence as
        it judges a worked example's: one it refuses is passed over for the next, the sentence the part was taught in included; with none left the
        part has no sentence. The written review asks the same one."""
        from audiolesson.review_wholes import refine_review

        has = {"hvad_kostar", "eg_aetla_ad_fa", "lambakjot"}
        part = self.cur.by_id["lambakjot"]

        def whole(pairs, trusted=True, taught=None):
            p = self.planner(self.table(pairs), trusted)
            p.builder.in_lesson.update(has)
            if taught:
                p.builder.wholes_taught["lambakjot"] = taught
            w = p.part_whole(p.builder, part)
            return w and w["answer"]

        self.assertEqual(whole({}), "Hvað kostar lambakjöt?", "the first sentence, with no pair refused")
        self.assertEqual(whole({"kostar lambakjöt": 0}), "Ég ætla að fá lambakjöt.", "the next one")
        self.assertEqual(whole({"kostar lambakjöt": 0}, trusted=False), "Hvað kostar lambakjöt?", "the check off: as before")
        self.assertIsNone(whole({"kostar lambakjöt": 0, "fá lambakjöt": 0}), "every sentence refused: none")
        taught = {"through": "mig_langar_i", "answer": "Mig langar í lambakjöt.", "meaning": "I'd like lamb."}
        self.assertEqual(whole({}, taught=taught), "Mig langar í lambakjöt.", "asked as taught while its pattern is not met (#262)")
        self.assertEqual(whole({"í lambakjöt": 0}, taught=taught), "Hvað kostar lambakjöt?", "a taught sentence refused is passed over too")

        cur = self.table({"kostar lambakjöt": 0})
        review = [{"items": ["lambakjot"], "prompt": "How do you say: lamb.", "answer": "lambakjöt"}]
        out, _ = refine_review(review, cur, has, Prompts.load("en"), usual=cur.trust.usual)
        self.assertEqual(out[0]["answer"], "Ég ætla að fá lambakjöt.", "the written review asks the same sentence")

    def test_a_pattern_with_no_allowed_example_waits(self):
        """With every sentence of «Eruð þið með {thing}?» refused, the pattern is never introduced nor said: its turn goes to the next item."""
        fillers = [i for i in self.cur.items_with_tag(self.cur.by_id["erud_thid_med"].slots["thing"], self.cur.by_id["erud_thid_med"])]
        refused = self.table({f"með {i.target.split()[0].lower()}": 0 for i in fillers})
        from audiolesson.themes import scenario_order

        for trusted in (True, False):
            learner, scripts = course(refused, 3, trusted=trusted, themes=self.themes, scenarios=scenario_order(self.scenarios))
            said_it = [t for t in said(scripts) if t.startswith("Eruð þið með")]
            if trusted:
                self.assertEqual(said_it, [])
                self.assertNotIn("erud_thid_med", learner.items)
            else:
                self.assertTrue(said_it, "the course does teach it without the check")

    def test_a_pattern_never_makes_a_sentence_with_a_pair_no_text_has(self):
        pattern = self.cur.by_id["erud_thid_med"]  # «Eruð þið með {thing}?»
        for trusted, expect in ((True, set()), (False, {"poka"})):
            p = self.planner(self.table({"með poka": 0}), trusted)
            p.builder.in_lesson.update({"poka", "peysu", "ulpu"})
            p.builder.rng = random.Random(3)
            made = {p.builder.generate(pattern, prefer_unused=False).fills["thing"].id for _ in range(40)}
            self.assertEqual(made & {"poka"}, expect, trusted)

    def test_a_worked_example_takes_another_filler_when_its_sentence_has_such_a_pair(self):
        pattern = self.cur.by_id["erud_thid_med"]  # the authored example is «mjólk»
        p = self.planner(self.table({"með mjólk": 0}))
        p.builder.in_lesson.update({"mjolk", "poka"})
        self.assertEqual(p.builder.worked_example_fills(pattern)["thing"].id, "poka")
        p = self.planner(self.table({"með mjólk": 0}), trusted=False)
        p.builder.in_lesson.update({"mjolk", "poka"})
        self.assertEqual(p.builder.worked_example_fills(pattern)["thing"].id, "mjolk")

    def test_an_item_whose_line_has_such_a_pair_is_not_taught(self):
        cur = self.table({"góðan daginn": 0})
        for trusted in (True, False):
            learner, _ = course(cur, 3, trusted)
            self.assertEqual(learner.has_met("godan_daginn"), not trusted, trusted)

    def test_a_theme_level_with_such_a_line_is_passed_over_until_a_native_speaker_confirms_it(self):
        # supermarket 1 opens on «Afsakið, eruð þið með skyr?»: with «með skyr» in no text the scene goes on at its second level; a teacher's
        # yes to the line (#631, ``trust/confirmed.toml``) plays it
        line = self.themes[[t.id for t in self.themes].index("supermarket")].levels[0].turns[0].say
        self.assertEqual(line, "Afsakið, eruð þið með skyr?")
        for pairs, confirmed, played in (({}, {}, True), ({"með skyr": 0}, {}, False), ({"með skyr": 0}, {line: "#673"}, True)):
            learner, _ = course(self.table(pairs, confirmed), 4, themes=self.themes, scenarios=[s.id for s in self.scenarios])
            self.assertEqual("supermarket:1" in learner.levels_last, played, (pairs, confirmed))

    def test_the_setting_is_recorded_and_can_be_turned_off(self):
        for trusted in (True, False):
            _, scripts = course(self.table({}), 1, trusted)
            self.assertEqual(scripts[0].meta["config"]["trusted"], trusted)
        _, scripts = course(dataclasses.replace(self.cur, trust=None), 1)
        self.assertFalse(scripts[0].meta["config"]["trusted"])  # a course without the table says everything

    def test_a_part_is_asked_only_in_a_sentence_the_check_allows(self):
        """A part's sentence (``review_wholes.whole_for``, the lesson's and the written review's) is one the check allows, the one it was taught
        in included: the next, or none (#631: on the replay of lesson 76's export, lessons 85–89 asked «banana» in «Ég þarf banana.»)."""
        from audiolesson.review_wholes import refine_review, whole_for

        cur, en = self.table({"þarf regnhlíf": 0}), Prompts.load("en")
        part, usual, met = cur.by_id["regnhlif"], cur.trust.usual, {"eg_tharf", "attu", "regnhlif"}
        self.assertEqual(whole_for(cur, part, met, en)["answer"], "Ég þarf regnhlíf.", "without the check")
        self.assertEqual(whole_for(cur, part, met, en, usual=usual)["answer"], "Áttu regnhlíf?")
        taught = {"answer": "Ég þarf regnhlíf.", "through": "eg_tharf", "meaning": "I need an umbrella."}
        self.assertEqual(whole_for(cur, part, {"attu", "regnhlif"}, en, taught)["answer"], "Ég þarf regnhlíf.", "its pattern not met: as taught")
        self.assertEqual(whole_for(cur, part, {"attu", "regnhlif"}, en, taught, usual)["answer"], "Áttu regnhlíf?")
        self.assertIsNone(whole_for(cur, part, {"eg_tharf", "regnhlif"}, en, taught, usual), "no sentence the check allows")
        question = {"items": ["regnhlif"], "prompt": "How do you say: An umbrella.", "answer": "regnhlíf"}
        self.assertEqual(refine_review([dict(question)], cur, met, en)[0][0]["answer"], "Ég þarf regnhlíf.")
        self.assertEqual(refine_review([dict(question)], cur, met, en, usual=usual)[0][0]["answer"], "Áttu regnhlíf?")

    def test_a_short_item_is_not_practised_inside_a_line_the_check_refuses(self):
        """#631: on the replay of lesson 76's export, lesson 92 practised «Hvar?» inside «Hvar er rútustöðin?» (``Planner.containing_items``)."""
        for pairs, holds in (({}, True), ({"er rútustöðin": 0}, False)):
            p = self.planner(self.table(pairs))
            p.builder.in_lesson.update({"hvar", "hvar_er_strætóstöðin"})
            self.assertEqual("hvar_er_strætóstöðin" in [w.id for w in p.containing_items(self.cur.by_id["hvar"])], holds, pairs)

    def test_no_line_the_learner_met_before_the_check_is_said_once_it_is_on(self):
        """#631: the learner met lines the check refuses before the table came: «Hvenær er útritun?» and its bridge, «regnhlíf» in «Ég þarf
        regnhlíf.». Once it is on, no lesson says one: not a part's sentence, not a short item's longer line, not the connect exchange (lesson
        90 on the replay of lesson 76's export with the other paths closed: «Hvenær er útritun?» → «Get ég geymt töskuna hérna?»)."""
        if self.cur.trust is None:
            self.skipTest("curricula/is-en/trust/pairs.json is not built yet: python tools/attest_pairs.py curricula/is-en")
        bridge = ["hvenaer", "hvenaer_er_utritun", "get_eg_geymt_toskuna_herna", "sundlaugin", "hvar_er", "hvar", "hvar_er_strætóstöðin"]
        for lessons, before, priority in ((14, 4, bridge), (22, 12, ())):
            learner, scripts = course(self.cur, lessons, priority=priority, untrusted_first=before)
            self.assertTrue(all(learner.has_met(i) for i in priority), "taught while the check was off")
            self.assertEqual(sorted({t for t in said(scripts[before:]) if not self.cur.trust.usual(t)}), [], (lessons, before))

    def test_the_lessons_say_no_line_the_courses_table_calls_unusual(self):
        if self.cur.trust is None:
            self.skipTest("curricula/is-en/trust/pairs.json is not built yet: python tools/attest_pairs.py curricula/is-en")
        _, scripts = course(self.cur, 20, themes=self.themes, scenarios=[s.id for s in self.scenarios])
        unusual = sorted({t for t in said(scripts) if not self.cur.trust.usual(t)})
        self.assertEqual(unusual, [])


if __name__ == "__main__":
    unittest.main()
