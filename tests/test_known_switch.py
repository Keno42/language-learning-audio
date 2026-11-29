"""#643: a learner file follows the instructions' language it is generated with (``LearnerState.switch_known``), with the same items, schedule
and history; each taught sentence's meaning is read in the new language, and one the curriculum no longer makes is left out rather than said
in the old one. Another target language is still refused."""
import tempfile
import unittest
from pathlib import Path

from audiolesson.content import load_curriculum
from audiolesson.learner import LearnerState

ROOT = Path(__file__).resolve().parent.parent
HAETT = {"through": "thetta_er_adj", "answer": "Þetta er hættulegt.", "meaning": "This is dangerous."}
GONE = {"through": "hvernig_kemst_eg_ad", "answer": "Hvernig kemst ég að hótelinu?", "meaning": "How do I get to the hotel?"}  # #533 changed it


class KnownSwitchTests(unittest.TestCase):
    def test_a_learner_taught_in_english_switches_to_japanese(self):
        ja = load_curriculum(ROOT / "curricula" / "is-en", known_lang="ja")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "learner.json"
            ls = LearnerState("is", "en", "A1", lessons_completed=7, learned_wholes={"haett": dict(HAETT), "hotelinu": dict(GONE)})
            ls.save(path)
            back = LearnerState.load_or_create(path, "is", "ja")
            self.assertEqual(back.known_lang, "en", "loaded as it is; the switch is the caller's")
            self.assertEqual(back.switch_known(ja), "en")
            self.assertEqual((back.known_lang, back.lessons_completed), ("ja", 7))
            self.assertEqual(back.learned_wholes["haett"]["meaning"], ja.resolve_slots(ja.by_id["thetta_er_adj"], {"adj": ja.by_id["haett"]})[1])
            self.assertNotIn("hotelinu", back.learned_wholes, "no English sentence in a Japanese lesson: the part is asked through its current one")
            self.assertIsNone(back.switch_known(ja), "the same language: nothing to switch")

    def test_the_same_language_keeps_a_sentence_the_curriculum_no_longer_makes(self):
        from audiolesson.whole_meaning import localized
        en = load_curriculum(ROOT / "curricula" / "is-en")
        self.assertEqual(localized(en, {"hotelinu": GONE})["hotelinu"]["meaning"], GONE["meaning"])

    def test_another_target_language_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "learner.json"
            LearnerState("is", "en", "A1").save(path)
            with self.assertRaises(ValueError):
                LearnerState.load_or_create(path, "fr", "en")


if __name__ == "__main__":
    unittest.main()
