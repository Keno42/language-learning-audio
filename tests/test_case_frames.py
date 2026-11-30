"""#548 step 2 (the owner, 2026-11-20: the «why» of a form goes to the Discord bot as text, not into the audio): the anchor frames a native teacher
gave the owner («Hér er bankinn / um bankann / frá bankanum / til bankans»), and, for a phrase whose word takes another form, the frame whose noun
takes the same one (``Item.like``). The plan carries both for the day's new items; the lessons say nothing of them."""
import dataclasses
import unittest
from pathlib import Path

from audiolesson.cli import _case_frames
from audiolesson.content import CASE_FRAMES, CurriculumError, load_curriculum, validate

ROOT = Path(__file__).resolve().parent.parent
IS_EN = ROOT / "curricula" / "is-en"


class CaseFrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(IS_EN)

    def test_the_anchor_frames_are_one_noun_with_the_small_word_changed(self):
        anchors = self.cur.case_anchors
        self.assertEqual([f["frame"] for f in anchors["frames"]], ["", *CASE_FRAMES])
        self.assertEqual([f["line"] for f in anchors["frames"]], ["Hér er bankinn.", "um bankann", "frá bankanum", "til bankans"])
        ja = load_curriculum(IS_EN, known_lang="ja").case_anchors
        self.assertEqual(ja["frames"][2]["meaning"], "銀行から")
        for text in (anchors["lead"], ja["lead"]):
            self.assertFalse([t for t in ("accusative", "dative", "genitive", "対格", "与格", "属格") if t in text], "no grammatical term")

    def test_a_phrase_points_its_form_to_a_frame(self):
        self.assertEqual(self.cur.by_id["get_eg_fengid_reikninginn"].like, {"reikninginn": "um"})
        self.assertEqual(self.cur.by_id["eg_er_med_ofnaemi_fyrir_hnetum"].like, {"hnetum": "frá"})
        self.assertEqual(self.cur.by_id["hvad_heitir_thetta_a_islensku"].like, {"íslensku": "frá"}, "«á íslensku»: the frá form, not tala's")
        self.assertEqual(self.cur.by_id["eg_tala_sma_islensku"].like, {"íslensku": "um"})
        self.assertEqual(self.cur.by_id["eg_spila_fotbolta"].like, {"fótbolta": "um"}, "review of #598: spila's object is accusative, as «um bankann»")
        self.assertGreaterEqual(sum(1 for i in self.cur.items if i.like), 25)

    def test_a_like_names_a_word_of_the_target_and_a_frame(self):
        it = self.cur.by_id["get_eg_fengid_reikninginn"]
        for bad in ({"bankann": "um"}, {"reikninginn": "fyrir"}):
            cur = dataclasses.replace(self.cur, items=[dataclasses.replace(it, like=bad) if i.id == it.id else i for i in self.cur.items])
            with self.assertRaises(CurriculumError):
                validate(cur)

    def test_the_plan_carries_the_day_s_forms_and_the_anchors(self):
        out = _case_frames(self.cur, ["get_eg_fengid_reikninginn", "takk", "get_eg_fengid_reikninginn"])
        self.assertEqual(out["anchors"], self.cur.case_anchors)
        self.assertEqual(list(out["items"]), ["get_eg_fengid_reikninginn"])
        self.assertEqual(out["items"]["get_eg_fengid_reikninginn"]["like"], {"reikninginn": "um"})
        self.assertEqual(_case_frames(self.cur, ["takk"]), {}, "no form of the day: nothing for the card")


    def test_a_form_its_verb_sets_has_its_line_for_the_card(self):
        """Lessons 58 and 63–64: «Fluginu er seinkað.», «Mér líður illa.»: no frame explains a form its verb sets. Its one line goes to the card,
        in the course's known language; the lesson says nothing."""
        out = _case_frames(self.cur, ["flugid_er_seinkad", "mer_lidur_illa", "takk"])
        self.assertEqual(list(out["items"]), ["flugid_er_seinkad", "mer_lidur_illa"])
        self.assertIn("«fluginu»", out["items"]["flugid_er_seinkad"]["why"])
        self.assertEqual(out["items"]["flugid_er_seinkad"]["like"], {})
        ja = load_curriculum(ROOT / "curricula" / "is-en", known_lang="ja")
        self.assertIn("«mér»", _case_frames(ja, ["mer_lidur_illa"])["items"]["mer_lidur_illa"]["why"])
        self.assertIn("私に", ja.by_id["mer_lidur_illa"].form_why)
        bad = dataclasses.replace(self.cur, items=[dataclasses.replace(i, form_why="no word named") if i.id == "takk" else i for i in self.cur.items])
        with self.assertRaises(CurriculumError):
            validate(bad)


    def test_an_adjective_s_short_ending_has_its_line_for_the_card(self):
        """Lesson 64 (the bot's 解説: «Næsta の変化について»): «næsti / næsta», «fyrsta», and a word that describes one with «the» on its end
        («Heita vatnið», «Bláa lónið») take the short ending, by the word they go with: «-i» before a «hann» word, «-a» otherwise. Named by those
        pronouns, not by grammatical terms (the owner, 2026-11-16)."""
        ids = ["hvar_er_naesti_hradbanki", "hvar_er_naesta_apotek", "naesta_stopp", "eg_er_her_i_fyrsta_sinn", "heitt_vatn_er_okeypis",
               "eg_vil_fara_i_blaa_lonid"]
        out = _case_frames(self.cur, ids)
        self.assertEqual(list(out["items"]), ids)
        ja = load_curriculum(IS_EN, known_lang="ja")
        for i in ids:
            for cur in (self.cur, ja):
                why = cur.by_id[i].form_why
                self.assertTrue("«-a»" in why or "«næsta»" in why, (i, why))
                self.assertNotRegex(why.lower(), r"masculine|feminine|neuter|weak|definite|男性|女性|中性", i)
        self.assertIn("«næsti»", self.cur.by_id["hvar_er_naesta_apotek"].form_why, "the other form, beside its word")
        for i in ("hvar_er_naesti_hradbanki", "hvar_er_naesta_apotek", "naesta_stopp"):
            # review of site_update_notifier#263: «næsti» is only the form a «hann» word takes as the one the sentence is about; after «tek» it is
            # «næsta», so the line names both, with an example of each
            for cur in (self.cur, ja):
                self.assertIn("«Ég tek næsta strætó»", cur.by_id[i].form_why, i)

    def test_a_why_line_says_some_feelings_not_every_feeling(self):
        """Review of #607: «Ég er svöng» says the one who feels with «ég»; a line about feelings says «some», in both languages."""
        for lang, generic, some in (("en", "feelings happen to you", "Some feelings"), ("ja", "「自分に起こる」", "中には")):
            cur = load_curriculum(IS_EN, known_lang=lang)
            for it in cur.items:
                if generic in it.form_why:
                    self.assertIn(some, it.form_why, (lang, it.id))
        self.assertIn("«líða»", self.cur.by_id["hvernig_lidur_ther"].form_why, "not every way of asking how someone is («Hvernig hefurðu það?»)")


if __name__ == "__main__":
    unittest.main()
