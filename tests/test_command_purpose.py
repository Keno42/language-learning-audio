"""#648 (lesson 72: «Byrjum á endanum.» reads as 'let's begin', not what the exercise does): an instruction whose words do not say what it is
for says it (``<key>_purpose``) once a lesson: when it is taught, and after its English in the next lesson, while the English follows it."""
import unittest
from datetime import date, timedelta
from pathlib import Path

from audiolesson.content import load_curriculum
from audiolesson.exercises import Builder
from audiolesson.learner import ItemState, LearnerState
from audiolesson.prompts import Prompts
from audiolesson.script import Script
from audiolesson.timing import Timing

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 3, 1)


def learner_taught(lesson_now: int, taught: int | None) -> LearnerState:
    ls = LearnerState("is", "en", "A1")
    ls.lessons_completed = lesson_now - 1
    if taught is not None:
        ls.items["byrjum_a_endanum_command"] = ItemState(stage="meaning", successes=1, recalled=1, last_outcome="recalled",
                                                         due=(TODAY + timedelta(days=3)).isoformat(), introduced_lesson=taught)
    return ls


class CommandPurposeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT / "curricula" / "is-en")
        cls.en = Prompts.load("en")
        cls.purpose = cls.en.get("build_up_lead_purpose")

    def narrated(self, b, calls=2):
        sc = Script(1, "t", "is", "en")
        for _ in range(calls):
            b._instruct(sc, sc.new_exercise("intro", "intro", [], "t"), "build_up_lead")
        return [g.text for g in sc.segments if g.type == "narrate"]

    def test_the_introduction_says_what_it_is_for(self):
        b = Builder(self.cur, self.en, Timing(level="A1"), LearnerState("is", "en", "A1"))
        sc = Script(1, "t", "is", "en")
        b.intro(sc, self.cur.by_id["byrjum_a_endanum_command"])
        said = [g.text for g in sc.segments if g.type == "narrate"]
        self.assertEqual(said.count(self.purpose), 1)
        self.assertEqual(said[said.index(self.purpose) - 1], self.en.get("command_means", meaning="Let's begin at the end."), "after «It means: …»")

    def test_the_next_lesson_says_it_once_after_the_english(self):
        said = self.narrated(Builder(self.cur, self.en, Timing(level="A1"), learner_taught(73, 72)))
        self.assertEqual(said, [self.en.get("build_up_lead"), self.purpose, self.en.get("build_up_lead")], "once a lesson")

    def test_once_the_english_has_gone_it_is_not_said(self):
        self.assertEqual(self.narrated(Builder(self.cur, self.en, Timing(level="A1"), learner_taught(80, 72))), [])

    def test_an_instruction_without_a_purpose_says_nothing_more(self):
        b = Builder(self.cur, self.en, Timing(level="A1"), learner_taught(73, 72))
        sc = Script(1, "t", "is", "en")
        b._instruct(sc, sc.new_exercise("intro", "intro", [], "t"), "repeat")
        self.assertNotIn(self.purpose, [g.text for g in sc.segments])

    def test_both_languages_have_it(self):
        self.assertTrue(Prompts.load("ja").get("build_up_lead_purpose"))


class MigLangarTests(unittest.TestCase):
    def test_the_pattern_s_english_reads_as_complete(self):
        """#648 (lesson 72: «I feel like …» leaves out «having»): its fillers are food and drink, so «having» fits each of them."""
        it = load_curriculum(ROOT / "curricula" / "is-en").by_id["mig_langar_i"]
        self.assertEqual((it.meaning, it.negative_meaning, it.question_meaning),
                         ("I feel like having {thing}.", "I don't feel like having {thing}.", "Do you feel like having {thing}?"))
        ja = load_curriculum(ROOT / "curricula" / "is-en", known_lang="ja").by_id["mig_langar_i"]
        self.assertNotIn("食べたい", ja.meaning, "«コーヒーが食べたい» for a drink: the Japanese says «欲しい», as its question and negative do")


if __name__ == "__main__":
    unittest.main()
