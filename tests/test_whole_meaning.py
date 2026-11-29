"""#625: a part's taught sentence keeps the items it was made of (``fills``), so its meaning is read in the language the lesson is given in. A
learner taught in English who switches to Japanese hears «これは危険です。», not «This is dangerous.», for the sentence «Þetta er hættulegt.»."""
import unittest
from pathlib import Path

from audiolesson import whole_meaning as wm
from audiolesson.content import load_curriculum

ROOT = Path(__file__).resolve().parent.parent
HAETT = {"through": "thetta_er_adj", "answer": "Þetta er hættulegt.", "meaning": "This is dangerous."}


class WholeMeaningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en = load_curriculum(ROOT / "curricula" / "is-en")
        cls.ja = load_curriculum(ROOT / "curricula" / "is-en", known_lang="ja")

    def test_a_record_kept_without_its_fills_has_them_worked_out_from_its_answer(self):
        out = wm.localized(self.ja, {"haett": HAETT})["haett"]
        self.assertEqual(out["fills"], {"adj": "haett"})
        self.assertEqual(out["meaning"], self.ja.resolve_slots(self.ja.by_id["thetta_er_adj"], {"adj": self.ja.by_id["haett"]})[1])
        self.assertNotIn("dangerous", out["meaning"])
        self.assertEqual(wm.localized(self.en, {"haett": HAETT})["haett"]["meaning"], "This is dangerous.", "the same language: the same words")

    def test_a_sentence_after_a_slot_and_with_a_comma(self):
        whole = {"through": "dest_takk", "answer": "Í miðbæinn, takk.", "meaning": "To the town centre, please."}
        self.assertEqual(wm.localized(self.en, {"i_midbaeinn": whole})["i_midbaeinn"]["fills"], {"dest": "i_midbaeinn"})

    def test_a_line_means_what_the_line_means(self):
        whole = {"through": "thusund_kronur", "answer": "þúsund krónur", "meaning": "a thousand krónur"}
        self.assertEqual(wm.meaning(self.ja, whole), self.ja.by_id["thusund_kronur"].spoken_meaning)
        self.assertNotIn("fills", wm.localized(self.ja, {"kronur": whole})["kronur"], "a line has no fills to keep")

    def test_a_sentence_the_curriculum_no_longer_makes_keeps_its_meaning(self):
        whole = {"through": "hvernig_kemst_eg_ad", "answer": "Hvernig kemst ég að hótelinu?", "meaning": "How do I get to the hotel?"}
        self.assertEqual(wm.meaning(self.ja, whole), whole["meaning"])
        self.assertNotIn("fills", wm.localized(self.ja, {"hotelinu": whole})["hotelinu"])

    def test_a_course_keeps_the_fills_of_what_it_taught_and_reads_them_in_japanese(self):
        from tests import course_cache
        from tests.test_parts_listening import ListeningTaskTests
        steps = list(course_cache.take("listening-30", ListeningTaskTests._fresh_course, 9))
        learner = steps[-1][1]
        through_pattern = {i: w for i, w in learner.learned_wholes.items() if self.en.by_id[w["through"]].slots}
        self.assertTrue(through_pattern)
        for i, w in through_pattern.items():
            self.assertIn("fills", w, i)
            self.assertEqual(self.en.resolve_slots(self.en.by_id[w["through"]], {s: self.en.by_id[f] for s, f in w["fills"].items()})[0].rstrip("."),
                             w["answer"].rstrip("."), i)
        out = wm.localized(self.ja, learner.learned_wholes)
        self.assertEqual([i for i, w in out.items() if w["meaning"].isascii()], [], "every taught sentence has a Japanese meaning")

if __name__ == "__main__":
    unittest.main()
