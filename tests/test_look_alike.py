"""#657 (the owner: «I need the literal hint when there is more than one possible similar answer for a sentence. "I'm doing well" and "I'm
ill" make me confused»): items whose English another of their group could answer (``Item.look_alike``) are asked with their word-for-word
words after the cue while the learner knows another of the group, in the lesson and in the written review's question."""
import unittest
from pathlib import Path

from audiolesson.content import CurriculumError, load_curriculum, validate
from audiolesson.exercises import Builder
from audiolesson.learner import ItemState, LearnerState
from audiolesson.prompts import Prompts
from audiolesson.review_wording import reword_review
from audiolesson.script import Script
from audiolesson.timing import Timing

ROOT = Path(__file__).resolve().parent.parent / "curricula" / "is-en"


def learner(*known: str) -> LearnerState:
    l = LearnerState("is", "en", "A1")
    for i in known:
        l.items[i] = ItemState(stage="meaning", successes=3, last_outcome="recalled", due="2099-01-01")
    return l


class LookAlikeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT)
        cls.prompts = Prompts.load("en")

    def said(self, l: LearnerState, item_id: str, stage: str = "meaning") -> list[str]:
        sc = Script(1, "t", "is", "en")
        Builder(self.cur, self.prompts, Timing(level="A1"), l).recall(sc, self.cur.by_id[item_id], stage)
        return [g.text for g in sc.segments if g.type == "narrate"]

    def test_the_cue_says_the_words_when_a_look_alike_is_known(self):
        hint = self.prompts.get("look_alike_hint", literal="I have it good.")
        said = self.said(learner("eg_hef_thad_gott", "eg_er_i_lagi"), "eg_hef_thad_gott")
        self.assertIn(hint, said)
        self.assertEqual(said.index(hint), len(said) - 1, "after the cue, before the answer")

    def test_no_hint_while_no_look_alike_is_known(self):
        said = self.said(learner("eg_hef_thad_gott"), "eg_hef_thad_gott")
        self.assertFalse(any(t.startswith("Word for word") for t in said))

    def test_an_item_of_a_group_with_no_words_of_its_own_says_nothing_more(self):
        """«Ég er veik.» is word for word «I'm ill.»: its English is its words, so it has no literal to add."""
        said = self.said(learner("eg_er_veik", "mer_lidur_illa"), "eg_er_veik")
        self.assertFalse(any(t.startswith("Word for word") for t in said))

    def test_the_review_question_carries_the_words(self):
        it = self.cur.by_id["mer_lidur_illa"]
        q = {"items": [it.id], "prompt": "Say you feel unwell.", "answer": it.target}
        out = reword_review([q, {**q, "answer": "Mér líður illa í dag."}], self.prompts, "is", self.cur)
        self.assertEqual(out[0]["prompt"], self.prompts.get("review_look_alike", prompt="Say you feel unwell.", literal=it.literal))
        self.assertEqual(out[1]["prompt"], "Say you feel unwell.", "a longer answer is not the item's own words")

    def test_a_partner_s_line_shown_in_the_question_decides_it_and_only_then(self):
        """Review of #732: «Ég hef það gott.» answers «Hvernig hefurðu það?». Its situation's question shows that line, which decides the answer,
        so no hint is added; a question from its meaning shows no partner line, so it gets the hint."""
        it = self.cur.by_id["eg_hef_thad_gott"]
        situation = {"items": [it.id], "prompt": it.situations[0], "answer": it.target}
        meaning = {"items": [it.id], "prompt": self.prompts.get("meaning", meaning=it.meaning, language="Icelandic"), "answer": it.target}
        by_situation, by_meaning = reword_review([situation, meaning], self.prompts, "is", self.cur)
        self.assertIn("Hvernig hefurðu það?", by_situation["prompt"])
        self.assertNotIn("Word for word", by_situation["prompt"])
        self.assertNotIn("Hvernig hefurðu það?", by_meaning["prompt"])
        self.assertTrue(by_meaning["prompt"].endswith("Word for word: " + it.literal), by_meaning["prompt"])

    def test_a_group_of_one_fails_validate(self):
        cur = load_curriculum(ROOT)
        cur.by_id["takk"].look_alike = "alone"
        with self.assertRaises(CurriculumError):
            validate(cur)

    def test_each_group_has_items_with_words_to_tell_them_apart(self):
        groups: dict[str, list] = {}
        for it in self.cur.items:
            if it.look_alike:
                groups.setdefault(it.look_alike, []).append(it)
        self.assertGreaterEqual(len(groups), 3)
        for name, items in groups.items():
            self.assertGreaterEqual(sum(1 for it in items if it.literal), 1, name)


if __name__ == "__main__":
    unittest.main()
