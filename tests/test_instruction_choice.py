"""#429 (owner, 2026-11-14): replacing the lessons' instructions with Icelandic ones is the learner's choice, asked once by the bot around the
tenth lesson: «gradual» or «off». Not answered yet («pending»), a learner who has met no instruction phrase hears none; one who has goes on."""
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from audiolesson.content import for_instructions, load_curriculum
from audiolesson.learner import ItemState, LearnerState
from audiolesson.planner import PlanConfig, Planner
from audiolesson.prompts import Prompts
from audiolesson.timing import Timing

TODAY = date(2026, 3, 1)
ROOT = Path(__file__).resolve().parent.parent
COMMANDS = ["endurtaktu", "hlustadu", "haegt_command", "hlustadu_aftur", "edlilegum_hrada_command", "svarid_command", "aftur_ad_tala_command",
            "samtalinu_lokid_command", "stutt_samtal_command", "segdu_command", "hvernig_segir_madur_command",
            "klaradu_setninguna_command", "eitthvad_nytt_command", "segdu_hverja_setningu_command", "aefingunni_lokid_command", "sma_utudur_command", "aftur_ad_efninu_command",
            "thessi_ord_command", "byrjum_a_endanum_command", "thetta_ord_command", "ur_ordum_command", "samtalid_aftur_command",
            "hlustadu_og_segdu_command", "hvada_numer_command", "hvad_er_hitinn_command", "hlustadu_tima_command", "hlustadu_verd_command", "hlustadu_numer_command", "hlustadu_klukkan_command", "hlustadu_hiti_command",
            "fyrsta_ordid_command", "her_segir_madur_command", "notadu_thad_i_setningu_command",
            "hluti_af_samtali_command", "nog_af_samtali_command", "svaradu_nuna_command",
            "ad_lokum_forum_command", "thetta_laerum_vid_command", "hann_svarar_command", "hun_svarar_command",
            "thetta_aefum_vid_command", "aefing_dagsins_aftur_command", "annad_stutt_samtal_command",
            "komid_ad_ther_command", "bua_til_setninguna_command", "setning_sem_thu_kannt_command",
            "sem_karlmadur_command", "sem_kona_command", "ein_tala_olikar_myndir_command",
            "eitt_nafnord_tvaer_myndir_command", "ein_sogn_adrir_gerendur_command", "sognin_er_command", "med_ordinu_command", "breytist_i_command",
            "her_er_thad_command", "nu_kemur_annad_command", "thu_kannt_thetta_command", "eins_og_command",
            "i_annarri_setningu_command", "svaradu_thegar_command", "stutt_svor_command", "svaradu_stutt_svor_command",
            "ordid_breytist_command", "setning_sem_thu_hefur_ekki_heyrt_command"]


class InstructionChoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT / "curricula" / "is-en")

    def learner(self, met=()):
        learner = LearnerState("is", "en", "A1")
        for i in self.cur.items:
            if i.order < self.cur.by_id["tvaer"].order and not i.command:
                learner.items[i.id] = ItemState(stage="meaning", durable_successes=2, successes=6, recalled=3, interval_days=30, last_outcome="recalled",
                                                due=(TODAY + timedelta(days=60)).isoformat(), last_practiced=(TODAY - timedelta(days=5)).isoformat())
        for i in met:
            learner.items[i] = ItemState(stage="meaning", successes=2, recalled=1, last_outcome="recalled", introduced_lesson=20, due=TODAY.isoformat())
        learner.lessons_completed = 30
        return learner

    def build(self, learner, mode):
        cur, resolved, withdrawn = for_instructions(self.cur, learner, mode)
        sc = Planner(cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1), today=TODAY).build()
        return sc, resolved, withdrawn

    def test_the_modes_resolve(self):
        self.assertEqual(for_instructions(self.cur, self.learner(), "pending")[1:], ("off", COMMANDS), "not answered, none met: none")
        self.assertEqual(for_instructions(self.cur, self.learner(["endurtaktu"]), "pending")[1:], ("gradual", []), "not answered, already started: go on")
        self.assertEqual(for_instructions(self.cur, self.learner(), "gradual")[1:], ("gradual", []))
        cur, mode, withdrawn = for_instructions(self.cur, self.learner(["endurtaktu"]), "off")
        self.assertEqual((mode, withdrawn), ("off", COMMANDS))
        self.assertFalse(any(i.command for i in cur.items))
        with self.assertRaises(ValueError):
            for_instructions(self.cur, self.learner(), "sometimes")

    def test_off_teaches_none_says_none_and_asks_none(self):
        """«off» chosen after two instructions were taught: the lesson says every instruction in English, teaches no new one, and neither its
        review nor its recalls ask the two phrases (their cards are withdrawn from the written review)."""
        sc, _, withdrawn = self.build(self.learner(["endurtaktu", "hlustadu"]), "off")
        self.assertFalse(any(g.role in ("command", "command_support") for g in sc.segments), "no instruction in Icelandic")
        self.assertFalse(any(e.label.startswith("new instruction") for e in sc.exercises), "none taught")
        self.assertFalse(set(COMMANDS) & {i for e in sc.exercises for i in e.item_ids}, "none asked")
        self.assertFalse(set(COMMANDS) & {i for q in sc.review_questions() for i in q.get("items", [])}, "none in the review")
        self.assertIn("Repeat.", [g.text for g in sc.segments if g.type == "narrate"])
        self.assertEqual(withdrawn, COMMANDS)

    def test_gradual_goes_on_as_before(self):
        sc, _, _ = self.build(self.learner(), "gradual")
        self.assertEqual([e.label for e in sc.exercises if e.label.startswith("new instruction")], ["new instruction: Endurtaktu."])

    def test_generate_writes_the_choice_and_the_withdrawn_items_to_the_plan(self):
        from audiolesson.cli import main

        with tempfile.TemporaryDirectory() as d:
            learner = self.learner(["endurtaktu"])
            path = Path(d) / "learner.json"
            learner.save(path)
            rc = main(["generate", "-c", str(ROOT / "curricula" / "is-en"), "-l", str(path), "-o", d, "-m", "5", "--no-audio",
                       "--instructions", "off", "--date", TODAY.isoformat()])
            self.assertEqual(rc, 0)
            plan = json.loads(next(Path(d).glob("*.plan.json")).read_text(encoding="utf-8"))
            self.assertEqual((plan["instructions"], plan["withdrawn_items"]), ("off", COMMANDS))

    def test_the_cli_lists_the_instruction_phrases_for_the_bot(self):
        """Review of site_update_notifier#224: «off» chosen, the written review before the next lesson still asked «Repeat.» → «Endurtaktu.»;
        the bot reads the phrases before its review, not from the next plan."""
        import contextlib
        import io

        from audiolesson.cli import main

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["instructions", str(ROOT / "curricula" / "is-en")]), 0)
        self.assertEqual(json.loads(out.getvalue()), {"items": COMMANDS + ["ad_lokum_command", "markmid_dagsins_command", "aefing_dagsins_command"]})

    def test_a_retired_instruction_is_withdrawn_and_never_a_live_item(self):
        """site_update_notifier#291: «Markmið dagsins:» became «Þetta lærum við í dag.» under another id, and a learner who chose «off» kept the
        old card in the written review, since the bot withdraws only the ids the CLI lists. A retired id is listed; a live one can't be retired."""
        from audiolesson.content import CurriculumError, curriculum_from_dict

        cur = load_curriculum(ROOT / "curricula" / "is-en")
        self.assertIn("markmid_dagsins_command", cur.retired_commands)
        self.assertIn("aefing_dagsins_command", cur.retired_commands, "#790: «Æfing dagsins:» became «Þetta æfum við í dag.» under another id")
        self.assertFalse(set(cur.retired_commands) & set(cur.by_id))
        raw = {"curriculum": {"name": "t", "target_lang": "is", "known_lang": "en", "retired_commands": ["ja"]},
               "items": [{"id": "ja", "kind": "vocab", "target": "já", "meaning": "yes"}]}
        with self.assertRaises(CurriculumError):
            curriculum_from_dict(raw)


if __name__ == "__main__":
    unittest.main()
