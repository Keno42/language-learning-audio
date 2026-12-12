"""#672: the cards that check whether the learner understands a partner's line worded as no lesson has said it."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from audiolesson.cando import load_cando
from audiolesson.content import load_curriculum
from audiolesson.learner import LearnerState
from audiolesson.listen_cards import CHOICES, listen_cards
from audiolesson.numbers import number_words
from audiolesson.text import norm_utterance
from audiolesson.themes import load_themes

ROOT = Path(__file__).resolve().parent.parent
CUR = ROOT / "curricula" / "is-en"


class ListenCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(CUR)
        cls.themes = load_themes(CUR, cls.cur, load_cando(CUR, cls.cur))

    def learner(self, done: dict[str, int], heard: set[str] = frozenset()) -> LearnerState:
        learner = LearnerState("is", "en", "A1")
        learner.themes_done.update(done)
        learner.heard_utterances.update(heard)
        return learner

    def test_only_the_levels_played_and_no_number(self):
        cards = listen_cards(self.themes, self.cur, self.learner({"cafe": 2}))
        self.assertTrue(cards)
        self.assertEqual({c["theme"] for c in cards}, {"cafe"})
        self.assertTrue(all(c["level"] <= 2 for c in cards))
        self.assertFalse([c["say"] for c in cards if number_words(c["say"])], "the pick-outs hear numbers (#451)")
        self.assertEqual(listen_cards(self.themes, self.cur, self.learner({})), [])

    def test_a_wording_heard_is_not_asked(self):
        cards = listen_cards(self.themes, self.cur, self.learner({"cafe": 2}))
        heard = {norm_utterance(cards[0]["say"])}
        again = listen_cards(self.themes, self.cur, self.learner({"cafe": 2}, heard))
        self.assertNotIn(cards[0]["id"], {c["id"] for c in again})
        self.assertEqual(len(again), len(cards) - 1)

    def test_four_distinct_meanings_the_right_one_among_them_and_the_same_each_time(self):
        learner = self.learner({"cafe": 3, "hotel": 2})
        cards = listen_cards(self.themes, self.cur, learner)
        for c in cards:
            self.assertEqual(len(c["choices"]), CHOICES)
            self.assertEqual(len(set(c["choices"])), CHOICES, c)
            self.assertEqual(c["choices"][c["answer"]], c["meaning"])
        self.assertEqual(cards, listen_cards(self.themes, self.cur, learner), "a card offers the same choices every time")

    def test_a_change_to_the_theme_moves_a_card_s_choices_only_where_it_ranks_and_the_key_says_so(self):
        import copy

        from audiolesson.listen_cards import _rank

        learner = self.learner({"cafe": 2})
        before = {c["id"]: c for c in listen_cards(self.themes, self.cur, learner)}
        card = next(iter(before.values()))
        wrong = [m for k, m in enumerate(card["choices"]) if k != card["answer"]]
        themes = copy.deepcopy(self.themes)
        cafe = next(t for t in themes if t.id == "cafe")
        partner = next(t for lv in cafe.levels[2:] for t in lv.turns if t.who == "partner" and not t.repeat)
        # a meaning that ranks below the card's three other choices: the card is unchanged
        low = next(m for m in (f"A new line {n}." for n in range(1000)) if _rank(card["id"], m) > max(_rank(card["id"], w) for w in wrong))
        partner.variants = [*partner.variants, {"say": "Nýtt.", "meaning": low}]
        after = {c["id"]: c for c in listen_cards(themes, self.cur, learner)}
        self.assertEqual(after[card["id"]], card)
        # one that ranks above them: the choices change, and so does the key, the id staying the same
        high = next(m for m in (f"Another line {n}." for n in range(1000)) if _rank(card["id"], m) < min(_rank(card["id"], w) for w in wrong))
        partner.variants = [*partner.variants, {"say": "Annað nýtt.", "meaning": high}]
        changed = {c["id"]: c for c in listen_cards(themes, self.cur, learner)}[card["id"]]
        self.assertIn(high, changed["choices"])
        self.assertEqual(changed["choices"][changed["answer"]], card["meaning"])
        self.assertNotEqual(changed["choices_key"], card["choices_key"])

    def test_another_wording_of_the_same_turn_is_never_a_wrong_choice(self):
        for c in listen_cards(self.themes, self.cur, self.learner({t.id: len(t.levels) for t in self.themes})):
            theme = next(t for t in self.themes if t.id == c["theme"])
            turn = theme.levels[c["level"] - 1].turns[c["turn"] - 1]
            same = {x.meaning for x in turn.lines()}
            wrong = [m for k, m in enumerate(c["choices"]) if k != c["answer"]]
            self.assertFalse(same & set(wrong), c["id"])

    def test_the_meanings_in_japanese(self):
        ja = load_curriculum(CUR, known_lang="ja")
        cards = listen_cards(self.themes, ja, self.learner({"cafe": 2}), known="ja")
        self.assertTrue(cards)
        self.assertTrue(all(any("぀" <= ch <= "ヿ" or "一" <= ch <= "鿿" for ch in c["meaning"]) for c in cards))

    def test_the_command(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "learner.json"
            self.learner({"cafe": 1}).save(path)
            out = subprocess.run([sys.executable, "-m", "audiolesson.cli", "listen-cards", str(CUR), "--learner", str(path)],
                                 capture_output=True, text=True, cwd=ROOT, check=True).stdout
            self.assertIn('"id": "listen:cafe:1:', out)
            missing = subprocess.run([sys.executable, "-m", "audiolesson.cli", "listen-cards", str(CUR), "--learner", str(Path(d) / "none.json")],
                                     capture_output=True, text=True, cwd=ROOT, check=True).stdout
            self.assertEqual(missing.strip(), "[]")


if __name__ == "__main__":
    unittest.main()
