"""#429, the long run's first step (the owner, 2026-11-09: «when in the hell the questions become Icelandic?»): every instruction was in the learner's
language. A pilot teaches two instructions in Icelandic, «Endurtaktu.» (repeat) and «Hlustaðu.» (listen), one a lesson from the tenth lesson on, as
material; then each is said in an Icelandic voice in every exercise that says it, with the learner's own after it in the lesson that teaches it and
the next (the owner after lesson 56: no complaint, which comes only in a lesson's feedback, is understanding), and again after a failure."""
import re
import unittest
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

from audiolesson.content import CurriculumError, load_curriculum, validate
from audiolesson.exercises import COMMAND_VOICE, Builder
from audiolesson.learner import ItemState, LearnerState
from audiolesson.planner import PlanConfig, Planner
from audiolesson.prompts import Prompts
from audiolesson.script import Script
from audiolesson.timing import Timing

TODAY = date(2026, 3, 1)
ROOT = Path(__file__).resolve().parent.parent


def builder(cur, lang="en", learner=None):
    return Builder(cur, Prompts.load(lang), Timing(level="A1"), learner or LearnerState("is", lang, "A1"))


class CommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cur = load_curriculum(ROOT / "curricula" / "is-en")

    def instruct(self, learner=None, in_lesson=()):
        b = builder(self.cur, learner=learner)
        b.in_lesson.update(in_lesson)
        sc = Script(1, "t", "is", "en")
        b._instruct(sc, sc.new_exercise("recall", "meaning", [], "x"), "repeat")
        return [(g.type, g.speaker, g.text) for g in sc.segments if g.type != "pause"]

    def test_the_instruction_follows_what_the_learner_has(self):
        self.assertEqual(self.instruct(), [("narrate", "instructor", "Repeat.")], "not taught: the learner's own")
        self.assertEqual(self.instruct(in_lesson=["endurtaktu"]), [("speak", COMMAND_VOICE, "Endurtaktu."), ("narrate", "instructor", "Repeat.")],
                         "taught: in Icelandic, the English after it")
        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 11
        learner.items["endurtaktu"] = ItemState(stage="meaning", recalled=0, last_outcome="recalled", introduced_lesson=10)
        self.assertEqual(self.instruct(learner), [("speak", COMMAND_VOICE, "Endurtaktu.")], "the third lesson from the one that taught it: Icelandic alone")
        learner.items["endurtaktu"] = ItemState(stage="meaning", recalled=2, failures=1, last_outcome="not_recalled", introduced_lesson=10)
        self.assertEqual(len(self.instruct(learner)), 2, "a failure brings the English back")

    def test_it_is_taught_as_material(self):
        for lang, intro in (("en", "From now on, this instruction is in Icelandic:"), ("ja", "これからは、この指示をアイスランド語で言います：")):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            b = builder(cur, lang)
            sc = Script(1, "t", "is", lang)
            ex = b.intro(sc, cur.by_id["endurtaktu"])
            self.assertEqual(ex.kind, "intro")
            narrated = [g.text for g in sc.segments if g.type == "narrate"]
            self.assertEqual(narrated[0], intro)
            self.assertIn({"en": "It means: Repeat.", "ja": "意味は「繰り返してください」です。"}[lang], narrated)
            # #666: the introduction is as it was (the owner's option 3: «introduces it as now»); the review asks what it means
            self.assertEqual([g.text for g in sc.segments if g.type == "answer"], ["Endurtaktu."], "a first retrieval, in the introduction only")

    def test_a_command_names_an_instruction_the_lessons_say(self):
        import dataclasses
        bad = dataclasses.replace(self.cur, items=[dataclasses.replace(i, command="build_up") if i.id == "endurtaktu" else i for i in self.cur.items])
        with self.assertRaises(CurriculumError):
            validate(bad)

    def lesson(self, completed: int):
        learner = LearnerState("is", "en", "A1")
        for i in self.cur.items:
            if i.order < self.cur.by_id["tvaer"].order:
                learner.items[i.id] = ItemState(stage="meaning", durable_successes=2, successes=6, recalled=3, interval_days=30, last_outcome="recalled",
                                                due=(TODAY + timedelta(days=60)).isoformat(), last_practiced=(TODAY - timedelta(days=5)).isoformat())
        learner.lessons_completed = completed
        self.planner = Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1), today=TODAY)
        return self.planner.build()

    def test_one_a_lesson_first_from_the_tenth_lesson_then_heard(self):
        sc = self.lesson(30)
        intros = [e for e in sc.exercises if e.kind == "intro" and e.label.startswith("new instruction")]
        self.assertEqual([e.label for e in intros], ["new instruction: Endurtaktu."], "one a lesson, in course order")
        first_intro = min(e.index for e in sc.exercises if e.kind == "intro")
        self.assertEqual(intros[0].index, first_intro, "first, ahead of the day's new material")
        after = [g for g in sc.segments if g.exercise is not None and g.exercise > intros[0].index]
        self.assertTrue(any(g.role == "command" and g.text == "Endurtaktu." for g in after), "then heard where «Repeat.» was said")
        self.assertFalse(any(g.type == "narrate" and g.text == "Repeat." and g.role != "command_support" for g in after), "never «Repeat.» alone")
        # review of #507: charged at 0, so the caps that read the charged costs (``arc_size``, the new-item cap) do not count it as 1
        self.assertEqual(self.planner.component_by_item.get("endurtaktu"), 0.0)
        self.assertFalse(any(e.label.startswith("new instruction") for e in self.lesson(5).exercises), "not before the tenth lesson")

    def test_an_instruction_is_introduced_and_never_asked_to_be_said(self):
        """#666 (lesson 75's remark: an instruction in Icelandic is heard many times through the instructions, so it needs no practice like other
        expressions; the owner chose option 3 on 2026-12-03): the lesson introduces an instruction as before and asks no other recall of it, then
        or in a later lesson, due or failed. The written review asks a failed one, what it means, and the pace does not count a due one as a
        review the lesson could ask."""
        from audiolesson.cli import _plan

        sc = self.lesson(30)
        self.assertEqual(sc.meta["doses"]["endurtaktu"], "intro")
        self.assertEqual([e.label for e in sc.exercises if e.kind in ("recall", "generative", "connect") and "endurtaktu" in e.item_ids], [],
                         "no cloze, no closing recall")
        self.assertNotIn("endurtaktu", sc.meta["closing_left"], "nor counted as new material the closing left out")

        learner = LearnerState("is", "en", "A1")
        for i in self.cur.items:
            if i.order < self.cur.by_id["tvaer"].order and not i.command:
                learner.items[i.id] = ItemState(stage="meaning", durable_successes=2, successes=6, recalled=3, interval_days=30, last_outcome="recalled",
                                                due=(TODAY + timedelta(days=60)).isoformat(), last_practiced=(TODAY - timedelta(days=5)).isoformat())
        week_ago = (TODAY - timedelta(days=7)).isoformat()
        learner.items["endurtaktu"] = ItemState(stage="meaning", successes=3, recalled=2, interval_days=3, last_outcome="recalled", introduced_lesson=20,
                                                due=TODAY.isoformat(), last_practiced=week_ago)
        learner.items["haegt_command"] = ItemState(stage="meaning", successes=3, recalled=2, interval_days=3, last_outcome="recalled", introduced_lesson=22,
                                                   due=TODAY.isoformat(), last_practiced=week_ago)
        learner.items["hlustadu"] = ItemState(stage="meaning", successes=2, recalled=1, failures=1, last_outcome="not_recalled", introduced_lesson=21,
                                              due=TODAY.isoformat(), last_practiced=week_ago,
                                              history=[{"lesson": 30, "stages": ["meaning"], "ok": False, "outcome": "not_recalled"}])
        learner.lessons_completed = 30
        self.assertEqual(learner.open_items(), ["hlustadu"])
        later = Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1), today=TODAY).build()
        commands = {i.id for i in self.cur.items if i.command}
        self.assertEqual([e.label for e in later.exercises if e.kind in ("recall", "generative", "connect") and commands & set(e.item_ids)], [],
                         "neither the due ones nor the failed one")
        self.assertFalse(commands & set(later.meta["reviewed_items"]))
        self.assertEqual((later.meta["open_items"], later.meta["open_not_fitted"]), ([], ["hlustadu"]), "the written review asks it")
        everything = learner.due_count(TODAY, frozenset(self.cur.by_id))
        self.assertEqual(later.meta["due_at_start"], learner.due_count(TODAY, self.cur.lesson_review_ids))
        self.assertGreaterEqual(everything - later.meta["due_at_start"], 2, "the pace reads the reviews the lesson can ask, the instructions apart")
        asked = {q["items"][0]: q for q in _plan(later, self.cur)["review"] if len(q["items"]) == 1}
        self.assertEqual({k: asked["hlustadu"][k] for k in ("prompt", "answer", "listen")},
                         {"prompt": "What does this instruction mean?\nHlustaðu.", "answer": "Listen", "listen": "Hlustaðu."})

    def test_the_written_review_asks_what_an_instruction_means(self):
        """#666: the review shows the instruction's Icelandic, which the bot plays (``listen``), and its answer is the instruction's own words
        (#583), in plan.json, the ``questions`` command (a queued question of one item) and ``refine-review`` (the bot's queue, where a question of
        lesson 75 asks a sentence with its part). It is never asked from its meaning, so no other right line or literal words go with it."""
        import argparse
        import contextlib
        import io
        import json
        import sys

        from audiolesson.cli import _plan, cmd_refine_review, main

        sc = self.lesson(30)
        q = next(q for q in _plan(sc, self.cur)["review"] if "endurtaktu" in q["items"])
        self.assertEqual({k: q[k] for k in ("items", "prompt", "answer", "listen", "also", "literal")},
                         {"items": ["endurtaktu"], "prompt": "What does this instruction mean?\nEndurtaktu.", "answer": "Repeat", "listen": "Endurtaktu.",
                          "also": [], "literal": ""}, "the lesson that teaches it")
        queued = [{"items": ["segdu_hverja_setningu_command", "segdu_command"], "prompt": "How do you say: x", "answer": "Segðu hverja setningu."},
                  {"items": ["takk"], "prompt": "Thank someone.", "answer": "Takk."}]
        for lang, prompt, answer in (("en", "What does this instruction mean?\nSegðu hverja setningu.", "Say each sentence"),
                                     ("ja", "この指示の意味は？\nSegðu hverja setningu.", "それぞれの文を言ってください")):
            stdin, sys.stdin = sys.stdin, io.StringIO(json.dumps({"review": queued, "met": ["segdu_hverja_setningu_command", "segdu_command", "takk"]}))
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    cmd_refine_review(argparse.Namespace(curriculum=ROOT / "curricula" / "is-en", known=lang, learner=None))
            finally:
                sys.stdin = stdin
            first, other = json.loads(buf.getvalue())["review"]
            self.assertEqual((first["prompt"], first["answer"], first["listen"]), (prompt, answer, "Segðu hverja setningu."), lang)
            self.assertEqual((other["answer"], other.get("listen", "")), ("Takk.", ""), "any other question is asked as it was")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(["questions", str(ROOT / "curricula" / "is-en"), "--known", lang, "--ids", "segdu_hverja_setningu_command,takk"])
            got = json.loads(buf.getvalue())
            self.assertEqual(got["segdu_hverja_setningu_command"], {"prompt": prompt, "answer": answer, "cues": [prompt], "also": [], "literal": "",
                                                                     "listen": "Segðu hverja setningu."}, lang)
            self.assertEqual(got["takk"]["listen"], "", "nothing to play before the answer")

    def test_slowly_and_listen_again_are_said_in_icelandic_once_taught(self):
        """Lesson 54 («アイスランド語の指示文が増えなかった»): #429's second step. «Hægt.» where «Slowly.» was, joined to its line; «Hlustaðu aftur.» where a
        pick-out said «Listen again.», a framing line, so a beat follows it with the English after it or without."""
        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 56
        for i, taught in (("haegt_command", 56), ("hlustadu_aftur", 55)):
            learner.items[i] = ItemState(stage="meaning", successes=2, recalled=0, last_outcome="recalled", due=(TODAY + timedelta(days=3)).isoformat(),
                                         introduced_lesson=taught)
        b = Builder(self.cur, Prompts.load("en"), Timing(level="A1"), learner)
        sc = Script(1, "t", "is", "en")
        ex = sc.new_exercise("intro", "intro", [], "t")
        b._instruct(sc, ex, "slowly")
        self.assertEqual([(g.type, g.text, g.role) for g in sc.segments], [("speak", "Hægt.", "command"), ("narrate", "Slowly.", "command_support")])
        sc = Script(1, "t", "is", "en")
        ex = sc.new_exercise("intro", "intro", [], "t")
        b._instruct(sc, ex, "pick_out_again", frame=True)
        self.assertEqual([(g.type, g.text) for g in sc.segments[:1]], [("speak", "Hlustaðu aftur.")])
        self.assertEqual([g.type for g in sc.segments], ["speak", "pause"], "taught two lessons before: the English has faded, a beat before the line")
        fresh = Builder(self.cur, Prompts.load("en"), Timing(level="A1"), LearnerState("is", "en", "A1"))
        sc = Script(1, "t", "is", "en")
        ex = sc.new_exercise("intro", "intro", [], "t")
        fresh._instruct(sc, ex, "pick_out_again", frame=True)
        self.assertEqual([(g.type, g.text, g.role) for g in sc.segments if g.type != "pause"], [("narrate", "Listen again.", "frame")], "not taught: as before")
        self.assertEqual(sc.segments[-1].type, "pause")

    def test_the_english_goes_from_the_third_lesson_after_the_one_that_teaches_it(self):
        """The owner after lesson 56 («the instructions in both languages never end»; «no complaint should be treated as understood … the third
        lesson, because there is no feedback given during a lesson»): «Hlustaðu aftur.», taught in lesson 56, has its English in lessons 56 and
        57 and is said alone from lesson 58, whatever the written review has recalled. Lesson 56 had said «Endurtaktu. / Repeat.» seven times,
        four lessons after lesson 52 taught it: the fade waited for two recalls in the review."""
        self.assertEqual(len(self.instruct(in_lesson=["endurtaktu"])), 2, "the lesson that teaches it")
        for lesson, said in ((53, 2), (54, 1), (60, 1)):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = lesson - 1
            learner.items["endurtaktu"] = ItemState(stage="meaning", successes=2, recalled=0, last_outcome="recalled", introduced_lesson=52)
            self.assertEqual(len(self.instruct(learner)), said, f"lesson {lesson}, taught in 52")

    def themed_lesson(self, taught_in: int = 20, completed: int = 40):
        """A themed lesson of a learner who knows the course up to «Ég er að leita að …» and was taught every instruction in lesson ``taught_in``."""
        from audiolesson.cando import load_cando
        from audiolesson.themes import load_themes, scenario_order

        learner = LearnerState("is", "en", "A1")
        upto = self.cur.by_id["eg_er_ad_leita_ad"].order
        for i in self.cur.items:
            if i.order <= upto:
                learner.items[i.id] = ItemState(stage="meaning", durable_successes=2, successes=6, recalled=3, interval_days=30, last_outcome="recalled",
                                                due=(TODAY + timedelta(days=60)).isoformat(), last_practiced=(TODAY - timedelta(days=5)).isoformat())
            if i.command:
                learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", due=(TODAY + timedelta(days=30)).isoformat(),
                                                introduced_lesson=taught_in)
        learner.lessons_completed = completed
        path = ROOT / "curricula" / "is-en"
        scenarios = load_cando(path, self.cur)
        cfg = PlanConfig(minutes=30, seed=1, new_target=8, themes=load_themes(path, self.cur, scenarios), theme_scenarios=scenario_order(scenarios))
        return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), cfg, today=TODAY).build(), learner

    def test_the_next_lines_are_said_in_icelandic_once_taught(self):
        """Lesson 57 (all four taught: «no new Icelandic instruction came; without about one each lesson the switch will not progress»): #429
        step 1, the lines said most after them. «Og á eðlilegum hraða.» where a slow model said «And at natural speed.», «Svarið:» before a
        pick-out's answer, and the ways back «Aftur að tala.» and «Samtalinu er lokið.», written on the finished script, each still the last
        line of its task (``unmarked_turns``)."""
        from audiolesson.listening_tasks import ListeningTask, _build
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        sc, learner = self.themed_lesson()
        for key in ("natural", "listening_back", "conversation_back"):
            item = next(i for i in self.cur.items if i.command == key)
            self.assertTrue(any(g.speaker == COMMAND_VOICE and g.text == item.target for g in sc.segments), key)
            self.assertFalse(any(g.type == "narrate" and g.text == en.get(key) for g in sc.segments), f"never «{en.get(key)}» once taught, twenty lessons ago")
        self.assertEqual(unmarked_turns(sc, en), [], "a way back in Icelandic is still the task's last line")
        # #429 step 2 (lesson 56): no line says a taught instruction inside its English («… Listen, then repeat.», «… Repeat each part.»)
        whole = {en.get(k) for k in ("build_up", "split_slowly", "slow_word_break_down", "note_pieces", "embed_sentence", "instance_sentence",
                                     "instance_form_question", "instance_form_negative")}
        self.assertFalse([g.text for g in sc.segments if g.type == "narrate" and g.text in whole])
        lead = [k for k, g in enumerate(sc.segments) if g.text == "Byrjum á endanum."]
        self.assertTrue(lead, "the lesson builds a sentence up, its lead in Icelandic once taught (#429 step 8)")
        self.assertFalse(any(g.text == en.get("build_up_lead") for g in sc.segments), "and never in English twenty lessons after")
        self.assertEqual(next(g.text for g in sc.segments[lead[0] + 1:] if g.type != "pause"), "Endurtaktu.", "its instruction after it")
        b = Builder(self.cur, en, Timing(level="A1"), learner)
        pick = Script(1, "t", "is", "en")
        _build(b, pick, ListeningTask("pick_out", "x", "", "Safnið lokar klukkan fimm.", "klukkan fimm", "Five o'clock.", "pick_out_time"))
        answer = next(k for k, g in enumerate(pick.segments) if g.type == "answer")
        self.assertEqual([(g.type, g.text) for g in pick.segments[answer - 2 : answer + 1]], [("speak", "Svarið:"), ("pause", None), ("answer", "klukkan fimm")],
                         "«Svarið:» alone, a beat before the answer")
        intro = Script(1, "t", "is", "en")
        builder(self.cur).intro(intro, self.cur.by_id["svarid_command"])
        self.assertIn("It means: The answer.", [g.text for g in intro.segments], "not «The answer:.»")

    def test_a_conversation_opens_in_icelandic_once_taught(self):
        """#429 step 3: «Now a short conversation.» is the next line of #429's list by how often a lesson says it (lesson 57: 4 times). Once
        «Nú kemur stutt samtal.» is taught a conversation opens with it: with the English after it in the lesson that teaches it and the
        next, then alone, a beat before the scene's setting. A part's «Now part of a conversation.» (#429 step 16) and «Now another short
        conversation.» (#429 step 21) have their own phrases."""
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        start = en.get("dialogue_start")
        item = next(i for i in self.cur.items if i.command == "dialogue_start")
        self.assertEqual(item.target, "Nú kemur stutt samtal.")

        def openings(sc):
            """Each conversation the lesson opens with the line: the segments from the line to the scene's setting, pauses by their role."""
            out = []
            for e in (e for e in sc.exercises if e.kind == "dialogue"):
                segs = [g for g in sc.segments if g.exercise == e.index]
                k = next((k for k, g in enumerate(segs) if g.text in (start, item.target)), None)
                if k is not None:
                    self.assertEqual(k, 0, f"{e.label}: the conversation's first line")
                    out.append([(g.type, g.role if g.type == "pause" else g.text, g.speaker) for g in segs[: k + 4]])
            return out

        alone, _ = self.themed_lesson()  # taught twenty lessons ago
        opened = openings(alone)
        self.assertGreater(len(opened), 1, "the lesson opens conversations")
        for segs in opened:
            self.assertEqual(segs[:2], [("speak", item.target, COMMAND_VOICE), ("pause", "beat", None)], "in Icelandic alone, then a beat")
            self.assertEqual((segs[2][0], segs[2][2]), ("narrate", "instructor"), "then the setting, in the learner's language")
        self.assertFalse(any(g.text == start for g in alone.segments), "never «Now a short conversation.» once taught, twenty lessons ago")
        self.assertEqual(unmarked_turns(alone, en), [], "a conversation that opens in Icelandic still opens with its own line")

        supported, _ = self.themed_lesson(taught_in=40)  # taught in the lesson before
        opened = openings(supported)
        self.assertGreater(len(opened), 1)
        for segs in opened:
            self.assertEqual([s for s in segs if s[0] != "pause"][:2], [("speak", item.target, COMMAND_VOICE), ("narrate", start, "instructor")],
                             "the lesson after the one that teaches it: the English after it")
        self.assertFalse(any(g.text == start and g.role != "command_support" for g in supported.segments))


        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 40
        untaught = Builder(self.cur, en, Timing(level="A1"), learner)
        self.assertIsNone(untaught.command_segments("dialogue_start", 0), "not taught: the line as it was")

    def test_a_part_of_a_conversation_and_a_catch_s_replay_are_said_in_icelandic_once_taught(self):
        """#429 step 16 (lessons 72–79 on the replay of lesson 72's export: «Now part of a conversation.» in every lesson, «Now listen again.» in
        six of eight): a part's opening is «Nú kemur hluti af samtali.», written on the finished script as «Nú kemur stutt samtal.» is, and a
        catch's replay says the pick-out's «Hlustaðu aftur.», which the learner already has; before either is taught, the English as it was."""
        from audiolesson.listening_tasks import ListeningTask, _build
        from audiolesson.transitions import OPENING_SAID

        en = Prompts.load("en")
        self.assertIn("dialogue_start_part", OPENING_SAID)
        item = next(i for i in self.cur.items if i.command == "dialogue_start_part")
        self.assertEqual(item.target, "Nú kemur hluti af samtali.")
        _, learner = self.themed_lesson()
        b = Builder(self.cur, en, Timing(level="A1"), learner)
        self.assertEqual([g.text for g in b.command_segments("dialogue_start_part", 0)], [item.target], "taught twenty lessons ago: alone")

        def catch(learner):
            sc = Script(1, "t", "is", "en")
            _build(Builder(self.cur, en, Timing(level="A1"), learner), sc,
                   ListeningTask("catch_unknown", "x", "", "Ég fer út að ganga.", "ganga", "walk", "catch_unknown_pointer", cue="the last word"))
            replay = next(k for k, g in enumerate(sc.segments) if g.role == "listening_replay")
            return [(g.type, g.text) for g in sc.segments[:replay] if g.type != "pause"][-1]

        self.assertEqual(catch(learner), ("speak", "Hlustaðu aftur."))
        untaught = LearnerState("is", "en", "A1")
        untaught.lessons_completed = 40
        self.assertEqual(catch(untaught), ("narrate", en.get("catch_unknown_again")), "not taught: the English as it was")
        self.assertIsNone(Builder(self.cur, en, Timing(level="A1"), untaught).command_segments("dialogue_start_part", 0))

    def test_a_conversation_right_after_another_opens_in_icelandic_once_taught(self):
        """#429 step 21 (lessons 77–83 on the replay of lesson 77's export: «Now another short conversation.» in five of seven, the most frequent
        opening still in English): a conversation right after another opens «Nú kemur annað stutt samtal.», written on the finished script as
        «Nú kemur stutt samtal.» is, with the English after it in the lesson that teaches it and the next and alone from the third; before it is
        taught, the English as it was."""
        from audiolesson.transitions import OPENING_SAID

        en = Prompts.load("en")
        self.assertIn("dialogue_start_another", OPENING_SAID)
        item = next(i for i in self.cur.items if i.command == "dialogue_start_another")
        self.assertEqual(item.target, "Nú kemur annað stutt samtal.")
        _, learner = self.themed_lesson()
        b = Builder(self.cur, en, Timing(level="A1"), learner)
        self.assertEqual([g.text for g in b.command_segments("dialogue_start_another", 0)], [item.target], "taught twenty lessons ago: alone")
        _, learner = self.themed_lesson(taught_in=40)
        b = Builder(self.cur, en, Timing(level="A1"), learner)
        self.assertEqual([g.text for g in b.command_segments("dialogue_start_another", 0) if g.type != "pause"],
                         [item.target, en.get("dialogue_start_another")], "the lesson after the one that teaches it: the English after it")
        untaught = LearnerState("is", "en", "A1")
        untaught.lessons_completed = 40
        self.assertIsNone(Builder(self.cur, en, Timing(level="A1"), untaught).command_segments("dialogue_start_another", 0), "not taught: as it was")

    def test_a_part_s_way_back_and_a_contrast_s_answer_are_said_in_icelandic_once_taught(self):
        """#429 step 17 (lessons 73–80 on the replay of lesson 73's export: a part's way back in every lesson, a contrast's turn to the learner in
        seven of eight): a part of a conversation ends «Nóg af þessu samtali.», written on the finished script as «Samtalinu er lokið.» is and
        keeping the role ``conversation_back``, so it is still the part's last line (``unmarked_turns``); a contrast's «Answer now.» is «Svaraðu
        núna.». The English says the same words (#624). Before either is taught, the English as it was."""
        from audiolesson.cando import load_cando
        from audiolesson.themes import load_themes, scenario_order
        from audiolesson.transitions import WAYS_BACK_SAID, close_tasks, unmarked_turns

        en = Prompts.load("en")
        self.assertIn("conversation_part_back", WAYS_BACK_SAID)
        back = next(i for i in self.cur.items if i.command == "conversation_part_back")
        answer = next(i for i in self.cur.items if i.command == "contrast_answer")
        self.assertEqual((back.target, answer.target), ("Nóg af þessu samtali.", "Svaraðu núna."))
        self.assertEqual((en.get("conversation_part_back"), en.get("contrast_answer")), ("Enough of this conversation.", "Answer now."))
        path = ROOT / "curricula" / "is-en"
        scenarios = load_cando(path, self.cur)
        cfg = PlanConfig(minutes=30, new_target=8, themes=load_themes(path, self.cur, scenarios), theme_scenarios=scenario_order(scenarios))

        def part(taught_in):
            """A part of a conversation, then a drill: its lines as said, pauses left out, and the script's unmarked turns."""
            learner = LearnerState("is", "en", "A1")
            for i in ("attu_thetta_i_staerra", "thetta_er_of_litid"):
                learner.items[i] = ItemState(stage="meaning", durable_successes=2, successes=6, interval_days=7, recalled=3, last_outcome="recalled",
                                             due=(TODAY + timedelta(days=5)).isoformat(), last_practiced=(TODAY - timedelta(days=2)).isoformat())
            if taught_in is not None:
                learner.items[back.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            learner.lessons_completed = 40
            p = Planner(self.cur, learner, en, Timing(level="A1"), cfg, today=TODAY)
            dlg, turn_items, _, _, lead = p.scene_line_of(self.cur.by_id["attu_thetta_i_staerra"], set())
            self.assertTrue(dlg.part)
            sc = Script(41, "t", "is", "en")
            p.builder.close_conversations = True
            ex = p.builder.dialogue(sc, dlg, translate=True, turn_items=turn_items, heard_turns=frozenset(lead), lead_turns=frozenset(k for k, v in lead.items() if v))
            p.builder._instruct(sc, sc.new_exercise("recall", "meaning", [], "x"), "repeat")
            close_tasks(sc, en, p.builder.timing, "en")
            p.said_in_target(sc, p.builder)
            return [(g.type, g.text, g.role) for g in sc.segments if g.exercise == ex.index and g.type != "pause"][-2:], unmarked_turns(sc, en)

        lines, unmarked = part(20)
        self.assertEqual(lines[-1], ("speak", back.target, "conversation_back"), "taught twenty lessons ago: alone, the part's last line")
        self.assertEqual(unmarked, [])
        lines, _ = part(40)
        self.assertEqual(lines, [("speak", back.target, "conversation_back"), ("narrate", en.get("conversation_part_back"), "conversation_back")],
                         "the lesson after the one that teaches it: the English after it")
        lines, _ = part(None)
        self.assertEqual(lines[-1], ("narrate", en.get("conversation_part_back"), "conversation_back"), "not taught: the English as it was")

        def contrast(taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 40
            if taught_in is not None:
                learner.items[answer.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            c = self.cur.contrasts[0]
            sc = Script(41, "t", "is", "en")
            builder(self.cur, learner=learner).contrast_choice(sc, c, [None] * len(c.lines))
            texts = [g.text for g in sc.segments if g.type != "pause"]
            k = texts.index(c.lines[1].ask)
            return texts[k - 2 : k]

        self.assertEqual(contrast(20)[-1], answer.target, "taught: «Svaraðu núna.» before the first question")
        self.assertEqual(contrast(40), [answer.target, en.get("contrast_answer")], "the English after it the lesson after")
        self.assertEqual(contrast(None)[-1], en.get("contrast_answer"), "not taught: the English as it was")

    def test_a_line_that_ends_on_an_instruction_says_it_as_a_line_of_its_own(self):
        """#429 step 2, lesson 56: «"Repeat" was learned in Icelandic, but some instructions still say it only in English» («A sentence from a
        pattern you know. Listen, then repeat.», «Let's begin at the end. Repeat each part.»). Once taught, the lead is said in English
        and the instruction in Icelandic; before, the line as it was."""
        def said(learner, whole_key, key, frame):
            b = builder(self.cur, learner=learner)
            sc = Script(1, "t", "is", "en")
            b._lead_instruct(sc, sc.new_exercise("model", "intro", [], "x"), whole_key, key, frame=frame)
            return [(g.type, g.text) for g in sc.segments]

        en = Prompts.load("en")
        self.assertEqual(said(None, "build_up", "repeat", False), [("narrate", en.get("build_up"))], "not taught: as before")
        self.assertEqual(said(None, "instance_sentence", "listen", True), [("narrate", en.get("instance_sentence")), ("pause", None)])
        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 60
        for i in ("endurtaktu", "hlustadu"):
            learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=52)
        self.assertEqual(said(learner, "build_up", "repeat", False), [("narrate", "Let's begin at the end."), ("speak", "Endurtaktu."), ("pause", None)])
        self.assertEqual(said(learner, "instance_sentence", "listen", True), [("narrate", "A sentence from a pattern you know."), ("speak", "Hlustaðu."),
                                                                               ("pause", None)], "a framing line keeps its beat")

    def test_a_variant_introduction_still_says_repeat_before_its_sentence_is_repeated(self):
        """Review of #551: «In another sentence. Listen, then repeat.» became «In another sentence.» «Hlustaðu.», and ``_intro_variant``
        (unlike ``embed`` and ``pattern_instance``) says no repeat before the sentence comes again for the learner to repeat. It says
        «Endurtaktu.» there once the line is split; before, the line as it was, with nothing added."""
        item = self.cur.by_id["god"]

        def said(taught):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            for i in self.cur.items:
                if i.order < item.order or (taught and i.command):
                    learner.items[i.id] = ItemState(stage="meaning", successes=6, recalled=3, last_outcome="recalled", introduced_lesson=20)
            sc = Script(1, "t", "is", "en")
            builder(self.cur, learner=learner)._intro_variant(sc, item, self.cur.by_id[item.variant_of])
            return [g.text for g in sc.segments if g.type != "pause"]

        lines = said(True)
        sentence = lines.index("Hlustaðu.") + 1
        self.assertEqual(lines[sentence + 2 : sentence + 4], ["Endurtaktu.", lines[sentence]], "repeat, then the sentence to repeat")
        plain = said(False)
        self.assertIn(Prompts.load("en").get("embed_sentence"), plain, "not taught: «In another sentence. Listen, then repeat.» as before")
        self.assertNotIn("Repeat.", plain[plain.index(Prompts.load("en").get("embed_sentence")):], "and nothing added")

    def test_a_cue_s_frame_is_said_in_icelandic_once_taught(self):
        """#429 step 4 (lesson 59: «Say: …» 40 times and «How do you say: …» 18 times, the English lines left; the authored phrases run out in
        lesson 62): the cue's frame between its lead and what to say, «Segðu:» and «Hvernig segir maður:»; what to say stays in the learner's
        language. Not in the exercise that asks for the frame's own phrase, whose cue would say the answer."""
        def framed(lang, text, taught=("segdu_command", "hvernig_segir_madur_command"), asked=()):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=50)
            b = builder(cur, lang, learner)
            sc = Script(1, "t", "is", lang)
            b._narr(sc, sc.new_exercise("recall", "meaning", list(asked), "x"), text)
            out = [(g.type, g.text) for g in sc.segments]
            return None if out == [("narrate", text)] else out

        self.assertEqual(framed("en", "Now something you haven't heard yet. Say: I'm looking for the bank."),
                         [("narrate", "Now something you haven't heard yet."), ("speak", "Segðu:"), ("narrate", "I'm looking for the bank.")])
        self.assertEqual(framed("en", "In Icelandic, say: It's minus eight degrees."), [("speak", "Segðu:"), ("narrate", "It's minus eight degrees.")])
        self.assertEqual(framed("en", "How do you say: Where is the gate?"), [("speak", "Hvernig segir maður:"), ("narrate", "Where is the gate?")])
        self.assertEqual(framed("ja", "アイスランド語で「門はどこですか」と言ってください。"), [("speak", "Segðu:"), ("narrate", "「門はどこですか」")])
        self.assertEqual(framed("ja", "「門はどこですか」は、何と言いますか？"), [("speak", "Hvernig segir maður:"), ("narrate", "「門はどこですか」")])
        self.assertIsNone(framed("en", "Complete the sentence to say: I have one bag."), "a cloze's frame is not «Say:»")
        self.assertIsNone(framed("en", "Say: Hi.", taught=()), "not taught: the cue as it was")
        self.assertIsNone(framed("en", "Say: the instruction \"Say\".", asked=("segdu_command",)), "«Segðu:» would say the answer")
        self.assertEqual(framed("en", "How do you say: the instruction \"Say\".", asked=("segdu_command",))[0], ("speak", "Hvernig segir maður:"),
                         "another frame gives nothing away")

    def test_a_hinted_cue_s_last_words_are_said_in_icelandic_once_taught(self):
        """#429 step 12 (lessons 68–75 on the replay of lesson 68's export: «It starts with:» 46 times, the most frequent English instruction
        left): a hinted cue's «It starts with:» is said as «Fyrsta orðið er:», a line of its own after what to say and before the first word. Not
        in the exercise that asks for that phrase, whose first word the hint would give away."""
        def framed(lang, text, taught=("segdu_command", "fyrsta_ordid_command"), asked=()):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=50)
            sc = Script(1, "t", "is", lang)
            builder(cur, lang, learner)._narr(sc, sc.new_exercise("recall", "hinted", list(asked), "x"), text)
            return [(g.type, g.text) for g in sc.segments]

        self.assertEqual(framed("en", "Say: I go to work. The first word is:"),
                         [("speak", "Segðu:"), ("narrate", "I go to work."), ("speak", "Fyrsta orðið er:")])
        self.assertEqual(framed("ja", "「仕事に行きます」と言ってください。最初の単語は…"),
                         [("speak", "Segðu:"), ("narrate", "「仕事に行きます」"), ("speak", "Fyrsta orðið er:")])
        self.assertEqual(framed("en", "Say: I go to work. The first word is:", taught=("segdu_command",)),
                         [("speak", "Segðu:"), ("narrate", "I go to work. The first word is:")], "not taught: the English as before")
        self.assertEqual(framed("en", "Say: An instruction: The first word is. The first word is:", asked=("fyrsta_ordid_command",))[-1],
                         ("narrate", "An instruction: The first word is. The first word is:"), "«Fyrsta orðið er:» would give the answer's first word")

    def test_a_cue_s_lead_with_its_own_phrase_is_said_in_icelandic_once_taught(self):
        """#429 step 14 (lessons 70–79 on the replay of lesson 70's export: «Use it in a sentence.» 18 times, the most frequent English instruction
        left): a part's sentence right after its practice opens «Notaðu það í setningu.» before «Segðu:», with the English after it in the lesson
        that teaches it and the next; any other lead stays in the learner's language."""
        def framed(lang, text, taught=("segdu_command", "notadu_thad_i_setningu_command"), introduced=50):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == "notadu_thad_i_setningu_command" else 50)
            sc = Script(1, "t", "is", lang)
            builder(cur, lang, learner)._narr(sc, sc.new_exercise("generative", "recombine", [], "x"), text)
            return [(g.type, g.text) for g in sc.segments]

        self.assertEqual(framed("en", "Use it in a sentence. Say: That isn't a woman."),
                         [("speak", "Notaðu það í setningu."), ("speak", "Segðu:"), ("narrate", "That isn't a woman.")])
        self.assertEqual(framed("ja", "文の中で使ってください。「女性ではありません」と言ってください。"),
                         [("speak", "Notaðu það í setningu."), ("speak", "Segðu:"), ("narrate", "「女性ではありません」")])
        self.assertEqual(framed("en", "Use it in a sentence. Say: That isn't a woman.", introduced=61),
                         [("speak", "Notaðu það í setningu."), ("narrate", "Use it in a sentence."), ("speak", "Segðu:"), ("narrate", "That isn't a woman.")],
                         "the lesson after the one that teaches it: the English follows")
        self.assertEqual(framed("en", "Use it in a sentence. Say: That isn't a woman.", taught=("segdu_command",))[0],
                         ("narrate", "Use it in a sentence."), "not taught: the English as before")
        self.assertEqual(framed("en", "Now something you haven't heard yet. Say: I need a taxi.")[0],
                         ("narrate", "Now something you haven't heard yet."), "another lead has no phrase of its own")

    def test_a_recombine_cue_s_your_turn_is_said_in_icelandic_once_taught(self):
        """#429 step 22 (lessons 78–83 on the replay of lesson 78's export: the recombine cue's leads, the most frequent cue lead left in English):
        «Your turn.» opens «Nú er komið að þér.» before «Segðu:», with the English after it in the lesson that teaches it and the next."""
        def framed(lang, text, taught=("segdu_command", "komid_ad_ther_command"), introduced=50):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == "komid_ad_ther_command" else 50)
            sc = Script(1, "t", "is", lang)
            builder(cur, lang, learner)._narr(sc, sc.new_exercise("generative", "recombine", [], "x"), text)
            return [(g.type, g.text) for g in sc.segments]

        en, ja = Prompts.load("en"), Prompts.load("ja")
        self.assertIn(en.get("recombine_turn_lead") + " Say: {meaning}", en.data["recombine"], "the lead is the cue's own words")
        self.assertIn(ja.get("recombine_turn_lead") + "「{meaning}」と言ってください。", ja.data["recombine"])
        self.assertEqual(framed("en", "Your turn. Say: I need a taxi."),
                         [("speak", "Nú er komið að þér."), ("speak", "Segðu:"), ("narrate", "I need a taxi.")])
        self.assertEqual(framed("ja", "あなたの番です。「タクシーが必要です」と言ってください。"),
                         [("speak", "Nú er komið að þér."), ("speak", "Segðu:"), ("narrate", "「タクシーが必要です」")])
        self.assertEqual(framed("en", "Your turn. Say: I need a taxi.", introduced=61),
                         [("speak", "Nú er komið að þér."), ("narrate", "Your turn."), ("speak", "Segðu:"), ("narrate", "I need a taxi.")],
                         "the lesson after the one that teaches it: the English follows")
        self.assertEqual(framed("en", "Your turn. Say: I need a taxi.", taught=("segdu_command",))[0],
                         ("narrate", "Your turn."), "not taught: the English as before")

    def test_a_new_recombination_s_lead_is_said_in_icelandic_once_taught(self):
        """#429 step 40: a new recombination's lead, «Now something you haven't heard yet.», opens «Nú kemur setning sem þú hefur ekki heyrt.»
        before «Segðu:», with the English after it in the lesson that teaches it and the next; before a scene's line it is said alone, with a beat."""
        item = next(i for i in self.cur.items if i.command == "recombine_new_lead")

        def framed(lang, text, taught=("segdu_command", item.id), introduced=50, scene=False):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == item.id else 50)
            sc = Script(1, "t", "is", lang)
            b = builder(cur, lang, learner)
            ex = sc.new_exercise("generative", "recombine", [], "x")
            if scene:
                b.lead_line(sc, ex, text, alone=True)
            else:
                b._narr(sc, ex, text)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        en, ja = Prompts.load("en"), Prompts.load("ja")
        self.assertEqual(en.get("recombine_new"), en.get("recombine_new_lead") + " Say: {meaning}", "the lead is the cue's own words")
        self.assertEqual(ja.get("recombine_new"), ja.get("recombine_new_lead") + "「{meaning}」と言ってください。")
        self.assertEqual(framed("en", "Now something you haven't heard yet. Say: I need a taxi."),
                         [("speak", item.target), ("speak", "Segðu:"), ("narrate", "I need a taxi.")])
        self.assertEqual(framed("ja", "まだ聞いたことのない文です。「タクシーが必要です」と言ってください。"),
                         [("speak", item.target), ("speak", "Segðu:"), ("narrate", "「タクシーが必要です」")])
        self.assertEqual(framed("en", "Now something you haven't heard yet. Say: I need a taxi.", introduced=61),
                         [("speak", item.target), ("narrate", "Now something you haven't heard yet."), ("speak", "Segðu:"),
                          ("narrate", "I need a taxi.")], "the lesson after the one that teaches it: the English follows")
        self.assertEqual(framed("en", "Now something you haven't heard yet. Say: I need a taxi.", taught=("segdu_command",))[0],
                         ("narrate", "Now something you haven't heard yet."), "not taught: the English as before")
        self.assertEqual(framed("en", "Now something you haven't heard yet.", scene=True), [("speak", item.target)],
                         "before a scene's line, which takes the place of «Say: …»: the phrase alone")

    def test_a_recombine_cue_s_put_it_together_is_said_in_icelandic_once_taught(self):
        """#429 step 23: the recombine cue's other lead, «Put it together yourself.», opens «Búðu til setninguna.» ('make the sentence',
        words that name no listener's gender) before «Segðu:», with the English after it in the lesson that teaches it and the next."""
        def framed(lang, text, taught=("segdu_command", "bua_til_setninguna_command"), introduced=50):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == "bua_til_setninguna_command" else 50)
            sc = Script(1, "t", "is", lang)
            builder(cur, lang, learner)._narr(sc, sc.new_exercise("generative", "recombine", [], "x"), text)
            return [(g.type, g.text) for g in sc.segments]

        en, ja = Prompts.load("en"), Prompts.load("ja")
        self.assertIn(en.get("recombine_build_lead") + " Say: {meaning}", en.data["recombine"], "the lead is the cue's own words")
        self.assertIn(ja.get("recombine_build_lead") + "「{meaning}」。", ja.data["recombine"])
        self.assertEqual(framed("en", "Put it together yourself. Say: I need a taxi."),
                         [("speak", "Búðu til setninguna."), ("speak", "Segðu:"), ("narrate", "I need a taxi.")])
        self.assertEqual(framed("en", "Put it together yourself. Say: I need a taxi.", introduced=61),
                         [("speak", "Búðu til setninguna."), ("narrate", "Put it together yourself."), ("speak", "Segðu:"),
                          ("narrate", "I need a taxi.")], "the lesson after the one that teaches it: the English follows")
        self.assertEqual(framed("en", "Put it together yourself. Say: I need a taxi.", taught=("segdu_command",))[0],
                         ("narrate", "Put it together yourself."), "not taught: the English as before")
        self.assertEqual(framed("en", "Your turn. Say: I need a taxi.")[0],
                         ("narrate", "Your turn."), "each lead is its own phrase: «Your turn.» waits for «Nú er komið að þér.»")

    def test_the_speaker_s_form_is_said_in_icelandic_once_taught(self):
        """#429 step 25: a cue's lead that names the speaker's form, «As a man:» / «As a woman:», opens «Sem karlmaður:» / «Sem kona:» before
        «Segðu:», with the English after it in the lesson that teaches it and the next; a lead it opens («As a woman: Put it together yourself.»)
        is said after it, as a lead of its own."""
        def framed(lang, text, taught=("segdu_command", "sem_kona_command", "sem_karlmadur_command"), introduced=50):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 60
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == "sem_kona_command" else 50)
            sc = Script(1, "t", "is", lang)
            builder(cur, lang, learner)._narr(sc, sc.new_exercise("generative", "recombine", [], "x"), text)
            return [(g.type, g.text) for g in sc.segments]

        en, ja = Prompts.load("en"), Prompts.load("ja")
        for g in ("m", "f"):
            self.assertEqual(en.get(f"speak_as_{g}", prompt="Say: x"), en.get(f"speak_as_{g}_lead") + " Say: x", "the lead is the cue's own words")
            self.assertEqual(ja.get(f"speak_as_{g}", prompt="x"), ja.get(f"speak_as_{g}_lead") + "x")
        self.assertEqual(framed("en", "As a woman: Say: I'm tired."),
                         [("speak", "Sem kona:"), ("speak", "Segðu:"), ("narrate", "I'm tired.")])
        self.assertEqual(framed("en", "As a man: Say: I'm tired."),
                         [("speak", "Sem karlmaður:"), ("speak", "Segðu:"), ("narrate", "I'm tired.")])
        self.assertEqual(framed("en", "As a woman: Say: I'm tired.", introduced=61),
                         [("speak", "Sem kona:"), ("narrate", "As a woman:"), ("speak", "Segðu:"), ("narrate", "I'm tired.")],
                         "the lesson after the one that teaches it: the English follows")
        self.assertEqual(framed("en", "As a woman: Say: I'm tired.", taught=("segdu_command",))[0],
                         ("narrate", "As a woman:"), "not taught: the English as before")
        self.assertEqual(framed("en", "As a woman: Put it together yourself. Say: I'm tired."),
                         [("speak", "Sem kona:"), ("narrate", "Put it together yourself."), ("speak", "Segðu:"), ("narrate", "I'm tired.")],
                         "the lead it opens is said after it, in English until it has its own phrase")
        self.assertEqual(framed("en", "As a woman: Put it together yourself. Say: I'm tired.", taught=("segdu_command",))[0],
                         ("narrate", "As a woman: Put it together yourself."), "not taught: the lead as one line, as before")

    def test_a_form_work_block_opens_in_icelandic_once_taught(self):
        """#429 step 26: the opening line of the number choice («One number, different forms: …») and of the authored contrast («One noun, two
        forms.») is said «Ein tala, ólíkar myndir: …» / «Eitt nafnorð, tvær myndir.» once taught, the English after it in the lesson that teaches
        it and the next; it stays the block's own framing line, so the form work does not open abruptly (lesson 62). Another instruction said
        first («Endurtaktu.») is not that line: the check still finds the block's opening missing."""
        from audiolesson.numbers import ChoiceLine
        from audiolesson.script import Segment
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        number = next(i for i in self.cur.items if i.command == "number_choice_intro")
        noun = next(i for i in self.cur.items if i.command == "contrast_intro")

        def opening(kind, taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                for i in (number, noun):
                    learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            if kind == "number":
                b.number_choice(sc, [ChoiceLine("Tvo miða, takk.", "Two tickets, please.", 2, "Tvo", "miða", "masc", ("count_mida_takk", "tvo_acc")),
                                     ChoiceLine("Ég á tvö börn.", "I have two children.", 2, "tvö", "börn", "neut", ("eg_a_tvo_born",))])
            else:
                c = self.cur.contrasts[0]
                b.contrast_choice(sc, c, [None] * len(c.lines))
            said = [(g.type, g.text) for g in sc.segments if g.type != "pause"]
            return said[:2], unmarked_turns(sc, en), sc

        for kind, item, key in (("number", number, "number_choice_intro"), ("noun", noun, "contrast_intro")):
            lines, unmarked, sc = opening(kind, 50)
            self.assertEqual(lines[0], ("speak", item.target), f"{kind}: taught ten lessons ago, the opening alone in Icelandic")
            self.assertNotEqual(lines[1], ("narrate", en.get(key)))
            self.assertEqual(unmarked, [], f"{kind}: the Icelandic opening is the block's own line")
            first = next(k for k, g in enumerate(sc.segments) if g.type != "pause")
            sc.segments.insert(first, Segment("speak", COMMAND_VOICE, "Endurtaktu.", "is", 1.0, 1.0, "command", sc.segments[first].exercise))
            self.assertTrue(any("opens with no line of its own" in u for u in unmarked_turns(sc, en)),
                            f"{kind}: an unrelated instruction said first is not the block's opening")
            lines, _, _ = opening(kind, 60)
            self.assertEqual(lines, [("speak", item.target), ("narrate", en.get(key))], f"{kind}: the lesson after: the English after it")
            lines, unmarked, _ = opening(kind, None)
            self.assertEqual(lines[0], ("narrate", en.get(key)), f"{kind}: not taught, the English as before")
            self.assertEqual(unmarked, [])

    def test_the_subject_choice_says_its_lines_in_icelandic_once_taught(self):
        """#429 step 27: the subject choice's opening («One verb, other subjects: …») is said «Ein sögn, aðrir gerendur: …» once taught, and stays
        the block's own framing line (lesson 62); the verb's form it names («The verb is «förum».») is said «Sögnin er:» and the form. The English
        follows each in the lesson that teaches it and the next. A form kept («The verb stays «fer».») is said in English."""
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        intro = next(i for i in self.cur.items if i.command == "subjects_intro")
        verb = next(i for i in self.cur.items if i.command == "subject_verb")

        def said(taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                for i in (intro, verb):
                    learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            b.subject_choice(sc, self.cur.by_id["eg_fer"], ["we", "she"])
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"], unmarked_turns(sc, en)

        lines, unmarked = said(50)
        self.assertEqual(lines[0], ("speak", intro.target), "taught ten lessons ago: the opening alone in Icelandic")
        self.assertEqual(lines[1], ("speak", "Ég fer á morgun."))
        self.assertEqual(unmarked, [], "the Icelandic opening is the block's own line")
        k = lines.index(("speak", verb.target))
        self.assertEqual(lines[k + 1], ("speak", "förum"), "«Sögnin er:» and the form")
        self.assertNotIn(("narrate", en.get("subject_verb", form="förum")), [(t, x) for t, x in lines])
        self.assertTrue(any(t == "narrate" and x.startswith("The verb stays") for t, x in lines), "a form kept is said in English")
        self.assertEqual(sum(1 for line in lines if line == ("speak", verb.target)), 1, "«Sögnin er:» only where the form changes")

        lines, _ = said(60)
        self.assertEqual(lines[:2], [("speak", intro.target), ("narrate", en.get("subjects_intro"))], "the lesson after: the English after it")
        k = lines.index(("speak", verb.target))
        self.assertEqual(lines[k + 1], ("narrate", "The verb is"), "the lesson after: the English line after «Sögnin er:»")

        lines, unmarked = said(None)
        self.assertEqual(lines[0], ("narrate", en.get("subjects_intro")), "not taught: the English as before")
        self.assertNotIn(("speak", verb.target), lines)
        self.assertEqual(unmarked, [])

    def test_a_form_choice_says_the_word_it_turns_on_in_icelandic_once_taught(self):
        """#429 step 28: the word a form choice turns on, «With «við», we:» and «With «miða»: «tvo».», is said «Með orðinu:» and the word (and the
        form) once taught, the English line after it in the lesson that teaches it and the next. A form that changes from the one it comes from
        («With «miða», «þrír» becomes «þrjá».») stays in English. Its teaching says what it means without the slot («It means: With the word.»)."""
        from audiolesson.numbers import ChoiceLine

        en = Prompts.load("en")
        item = next(i for i in self.cur.items if i.command == "with_word")
        lines = [ChoiceLine("Tvo miða, takk.", "Two tickets, please.", 2, "Tvo", "miða", "masc", ("count_mida_takk", "tvo_acc")),
                 ChoiceLine("Ég á tvö börn.", "I have two children.", 2, "tvö", "börn", "neut", ("eg_a_tvo_born",)),
                 ChoiceLine("Þrjá miða, takk.", "Three tickets, please.", 3, "Þrjá", "miða", "masc", ("count_mida_takk",), case="acc", nominative="þrír")]

        def said(kind, taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            if kind == "number":
                b.number_choice(sc, lines)
            else:
                b.subject_choice(sc, self.cur.by_id["eg_fer"], ["we", "she"])
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        got = said("subjects", 50)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1:k + 3], [("speak", "við"), ("speak", "Við förum á morgun.")], "«Með orðinu:» «við», then the sentence")
        self.assertNotIn(("narrate", ", we:"), got)
        self.assertEqual(sum(1 for g in got if g == ("speak", item.target)), 2, "once for each subject")
        got = said("number", 50)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1:k + 3], [("speak", "miða"), ("speak", "tvo")], "«Með orðinu:» «miða» «tvo»")
        self.assertEqual(sum(1 for g in got if g == ("speak", item.target)), 2, "not before a form that changes")
        self.assertIn(("narrate", "becomes"), got, "a changed form is said in English")
        got = said("subjects", 60)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1:k + 3], [("narrate", "With"), ("speak", "við")], "the lesson after: the English line after it")
        for kind in ("subjects", "number"):
            got = said(kind, None)
            self.assertNotIn(("speak", item.target), got, f"{kind}: not taught, the English as before")
            self.assertIn(("narrate", "With"), got)

        learner = LearnerState("is", "en", "A1")
        b = builder(self.cur, learner=learner)
        sc = Script(61, "t", "is", "en")
        b._intro_command(sc, item)
        means = [g.text for g in sc.segments if g.type == "narrate" and g.text.startswith("It means")]
        self.assertEqual(means, ["It means: With the word."])
        self.assertEqual(b.command_words("subject_verb"), "The verb is", "a slot is not said in the teaching")

    def test_a_number_form_that_changes_is_said_as_a_sentence_in_icelandic_once_taught(self):
        """#429 step 29: a number's form that changes with the word it counts, «With «miða», «þrír» becomes «þrjá».», is said «Með orðinu:» «miða»,
        then «þrír» «breytist í» «þrjá» once both instructions are taught, the English line after it while either is new; before, the English line
        alone. Its teaching says what it means without the slot («It means: Becomes.»)."""
        from audiolesson.numbers import ChoiceLine

        lead = next(i for i in self.cur.items if i.command == "with_word")
        becomes = next(i for i in self.cur.items if i.command == "form_becomes")
        lines = [ChoiceLine("Tvo miða, takk.", "Two tickets, please.", 2, "Tvo", "miða", "masc", ("count_mida_takk", "tvo_acc")),
                 ChoiceLine("Þrjá miða, takk.", "Three tickets, please.", 3, "Þrjá", "miða", "masc", ("count_mida_takk",), case="acc", nominative="þrír")]

        def said(lead_in, becomes_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            for item, taught_in in ((lead, lead_in), (becomes, becomes_in)):
                if taught_in is not None:
                    learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            b.number_choice(sc, lines)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        got = said(40, 50)
        k = got.index(("speak", becomes.target))
        self.assertEqual(got[k - 3:k + 2], [("speak", lead.target), ("speak", "miða"), ("speak", "þrír"), ("speak", becomes.target), ("speak", "þrjá")])
        self.assertNotIn(("narrate", "becomes"), got, "taught two lessons ago: no English")
        got = said(40, 60)
        self.assertIn(("speak", becomes.target), got)
        self.assertIn(("narrate", "becomes"), got, "the lesson after it is taught: the English line after it")
        for lead_in, becomes_in in ((None, 50), (40, None)):
            got = said(lead_in, becomes_in)
            self.assertNotIn(("speak", becomes.target), got, "both taught, or the English as before")
            self.assertIn(("narrate", "becomes"), got)

        b = builder(self.cur, learner=LearnerState("is", "en", "A1"))
        sc = Script(61, "t", "is", "en")
        b._intro_command(sc, becomes)
        self.assertEqual([g.text for g in sc.segments if g.type == "narrate" and g.text.startswith("It means")], ["It means: Becomes."])

    def test_a_noun_choice_says_the_form_it_names_in_icelandic_once_taught(self):
        """#429 step 30: the form a noun choice names after its sentence, «Here it is «bankanum».», is said «Hér er það» and the form once taught,
        the English line after it in the lesson that teaches it and the next; before, the English line alone. Its teaching says what it means
        without the slot («It means: Here it is.»)."""
        item = next(i for i in self.cur.items if i.command == "noun_choice_form")
        bank = [(self.cur.by_id["bankinn"], "nom", "Hvar er bankinn?", "How do you say: Where is the bank?", None),
                (self.cur.by_id["bankanum"], "dat", "Ég er að leita að bankanum.", "How do you say: I'm looking for the bank.", None)]

        def said(taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            b.noun_choice(sc, bank)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        got = said(50)
        k = got.index(("speak", "Ég er að leita að bankanum."))
        self.assertEqual(got[k + 1:k + 3], [("speak", item.target), ("speak", "bankanum")], "«Hér er það» «bankanum»")
        self.assertEqual(sum(1 for g in got if g == ("speak", item.target)), 2, "once for each form")
        self.assertFalse(any(t == "narrate" and x.startswith("Here it is") for t, x in got), "taught two lessons ago: no English")
        got = said(60)
        k = got.index(("speak", "Hvar er bankinn?"))
        self.assertEqual(got[k + 1:k + 3], [("speak", item.target), ("narrate", "Here it is")], "the lesson after: the English line after it")
        got = said(None)
        self.assertNotIn(("speak", item.target), got, "not taught: the English as before")
        self.assertIn(("narrate", "Here it is"), got)

        b = builder(self.cur, learner=LearnerState("is", "en", "A1"))
        sc = Script(61, "t", "is", "en")
        b._intro_command(sc, item)
        self.assertEqual([g.text for g in sc.segments if g.type == "narrate" and g.text.startswith("It means")], ["It means: Here it is."])

    def test_a_contrast_names_the_sentence_its_line_is_like_in_icelandic_once_taught(self):
        """#429 step 35: the known sentence a contrast's line is like, «Like «fyrir framan hótelið».», is said «Eins og» and the sentence once
        taught, the English line after it in the lesson that teaches it and the next; before, the English line alone. Its teaching says what it
        means without the slot («It means: Like.»)."""
        item = next(i for i in self.cur.items if i.command == "contrast_like")
        self.assertEqual(item.target, "Eins og")
        c = next(c for c in self.cur.contrasts if c.id == "hotel_going_being")
        likes = ["fyrir framan hótelið", "Ég er að leita að hótelinu."]

        def said(taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            sc = Script(61, "t", "is", "en")
            builder(self.cur, learner=learner).contrast_choice(sc, c, likes)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        got = said(50)
        for like in likes:
            k = got.index(("speak", like))
            self.assertEqual(got[k - 1], ("speak", item.target), f"«Eins og» «{like}»")
        self.assertEqual(sum(1 for g in got if g == ("speak", item.target)), 2, "once for each line")
        self.assertFalse(any(t == "narrate" and x.startswith("Like") for t, x in got), "taught two lessons ago: no English")
        got = said(60)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1], ("narrate", "Like"), "the lesson after: the English line after it")
        got = said(None)
        self.assertNotIn(("speak", item.target), got, "not taught: the English as before")
        self.assertIn(("narrate", "Like"), got)

        b = builder(self.cur, learner=LearnerState("is", "en", "A1"))
        sc = Script(61, "t", "is", "en")
        b._intro_command(sc, item)
        self.assertEqual([g.text for g in sc.segments if g.type == "narrate" and g.text.startswith("It means")], ["It means: Like."])

    def test_a_contrast_names_the_words_its_form_changes_after_in_icelandic_once_taught(self):
        """#429 step 39: a contrast's lead that names the words the form changes after, «After «leita að», the word changes.», is said «Orðið
        breytist á eftir» and the words once taught (a second word after «og á eftir»), the authored lead after it in the lesson that teaches it
        and the next; before, and for a lead that names no such word («Going there and being there: …»), the authored lead alone."""
        import re
        item = next(i for i in self.cur.items if i.command == "contrast_after")
        self.assertEqual(item.target, "Orðið breytist á eftir")
        for c in self.cur.contrasts:
            m = re.fullmatch(r"After «([^»]+)»(?: and after «([^»]+)»)?, the word changes\.", c.lead)
            self.assertEqual(c.after, [w for w in m.groups() if w] if m else [], f"{c.id}: `after` names the words its lead names")

        def said(c, taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            sc = Script(61, "t", "is", "en")
            builder(self.cur, learner=learner).contrast_choice(sc, c, [""] * len(c.lines))
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        one = next(c for c in self.cur.contrasts if c.id == "banki_hvar_leita")
        two = next(c for c in self.cur.contrasts if c.id == "fiskur_elska_fyrir")
        got = said(one, 50)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1:k + 3], [("speak", "leita að"), ("speak", one.lines[0].target)], "the word, then the first sentence")
        self.assertFalse(any(t == "narrate" and x == "After" for t, x in got), "taught two lessons ago: no English")
        got = said(two, 50)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 1:k + 4], [("speak", "elska"), ("speak", "og á eftir"), ("speak", "fyrir")])
        got = said(one, 60)
        k = got.index(("speak", item.target))
        self.assertEqual(got[k + 2], ("narrate", "After"), "the lesson after: the authored lead after it")
        got = said(one, None)
        self.assertNotIn(("speak", item.target), got, "not taught: the authored lead as before")
        self.assertIn(("narrate", "After"), got)
        meaning = next(c for c in self.cur.contrasts if c.id == "hotel_going_being")
        self.assertNotIn(("speak", item.target), said(meaning, 50), "a lead that names no word stays as authored")

        b = builder(self.cur, learner=LearnerState("is", "en", "A1"))
        sc = Script(61, "t", "is", "en")
        b._intro_command(sc, item)
        self.assertEqual([g.text for g in sc.segments if g.type == "narrate" and g.text.startswith("It means")], ["It means: The word changes after."])

    def test_a_mixed_review_goes_to_its_second_situation_in_icelandic_once_taught(self):
        """#429 step 32: a mixed review's «Now another one.», between its two situations, is said «Nú kemur annað.» once taught, the English line
        after it in the lesson that teaches it and the next; before, the English line alone."""
        item = next(i for i in self.cur.items if i.command == "connect_next")
        self.assertEqual(item.target, "Nú kemur annað.")
        pair = [self.cur.by_id["eg_er_fra_japan"], self.cur.by_id["eg_heiti"]]

        def said(taught_in):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 60
            if taught_in is not None:
                learner.items[item.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=taught_in)
            b = builder(self.cur, learner=learner)
            sc = Script(61, "t", "is", "en")
            ex = b.connect(sc, pair)
            self.assertTrue(ex.label.startswith("mixed review"), ex.label)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        got = said(50)
        self.assertIn(("speak", "Nú kemur annað."), got)
        self.assertNotIn(("narrate", "Now another one."), got, "taught two lessons ago: no English")
        answers = [k for k, (kind, _) in enumerate(got) if kind == "answer"]
        k = got.index(("speak", "Nú kemur annað."))
        self.assertEqual(len(answers), 2)
        self.assertTrue(answers[0] < k < answers[1] and got[k + 1][0] == "narrate",
                        "between the first answer and the second situation's cue, which follows it at once (review of #777)")
        got = said(60)
        k = got.index(("speak", "Nú kemur annað."))
        self.assertEqual(got[k + 1], ("narrate", "Now another one."), "the lesson after: the English line after it")
        got = said(None)
        self.assertNotIn(("speak", "Nú kemur annað."), got, "not taught: the English as before")
        self.assertIn(("narrate", "Now another one."), got)

    def test_a_framed_cue_keeps_its_claim_about_the_sentence(self):
        """Review of #557: once «Segðu:» had played, «Now something you haven't heard yet.» «Segðu:» «I need a taxi.» failed the novelty check,
        the instruction taken for the sentence the claim points at. An instruction said in Icelandic is not a line of the lesson."""
        from audiolesson.claims import unkept_claims

        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 60
        learner.items["segdu_command"] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=50)
        b = builder(self.cur, learner=learner)
        en = Prompts.load("en")
        sc = Script(1, "t", "is", "en")
        for sentence, meaning in (("Ég þarf hjálp.", "I need help."), ("Ég þarf leigubíl.", "I need a taxi.")):
            ex = sc.new_exercise("generative", "recombine", [], sentence)
            b._narr(sc, ex, en.get("recombine_new", meaning=meaning))
            b._answer_pause(sc, ex, sentence, None, generative=True)
            b._answer(sc, ex, sentence)
        self.assertEqual([g.text for g in sc.segments if g.role == "command"], ["Segðu:", "Segðu:"])
        self.assertEqual(unkept_claims(sc, en), [], "each sentence is new; «Segðu:» was heard before, and is no sentence")

    def test_a_cloze_and_a_new_item_say_their_frame_in_icelandic_once_taught(self):
        """#429 step 5 (lessons 63–67 on the replay of lesson 60's export, «Segðu:» and «Hvernig segir maður:» taught: a cloze's «Complete the
        sentence to say: …» 5–13 times a lesson and a new item's «Something new. …» 2–6, the most frequent English instructions left): the frame
        in Icelandic once taught, «Kláraðu setninguna:» and «Eitthvað nýtt.», and what to say still in the learner's language."""
        def framed(lang, text, taught=("klaradu_setninguna_command", "eitthvad_nytt_command"), asked=(), kind="recall"):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            learner = LearnerState("is", lang, "A1")
            learner.lessons_completed = 66
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=60)
            b = builder(cur, lang, learner)
            sc = Script(1, "t", "is", lang)
            b._narr(sc, sc.new_exercise(kind, "cloze", list(asked), "x"), text)
            out = [(g.type, g.text) for g in sc.segments]
            return None if out == [("narrate", text)] else out

        self.assertEqual(framed("en", "Complete the sentence to say: I'm doing well."), [("speak", "Kláraðu setninguna:"), ("narrate", "I'm doing well.")])
        self.assertEqual(framed("en", "As a woman: Complete the sentence to say: I'm tired."),
                         [("narrate", "As a woman:"), ("speak", "Kláraðu setninguna:"), ("narrate", "I'm tired.")], "the speaker's form stays first")
        self.assertEqual(framed("en", "Something new. Nice to see you.", kind="intro"), [("speak", "Eitthvað nýtt."), ("narrate", "Nice to see you.")])
        self.assertEqual(framed("ja", "「元気です」と言うように、文を完成させてください。"), [("speak", "Kláraðu setninguna:"), ("narrate", "「元気です」")])
        self.assertEqual(framed("ja", "新しい表現です。「会えてうれしいです」。", kind="intro"), [("speak", "Eitthvað nýtt."), ("narrate", "「会えてうれしいです」。")])
        self.assertIsNone(framed("en", "Complete the sentence to say: I'm doing well.", taught=()), "not taught: the cue as it was")
        self.assertIsNone(framed("en", "Something new. Nice to see you.", taught=("klaradu_setninguna_command",), kind="intro"), "each frame by its own phrase")
        self.assertIsNone(framed("en", "Complete the sentence to say: the instruction \"Complete the sentence\".", asked=("klaradu_setninguna_command",)),
                          "«Kláraðu setninguna:» would say the answer")

    def test_a_cloze_and_a_new_item_in_the_lesson(self):
        """#429 step 5, as a lesson says them: the new item's model and the cloze's fragment follow the Icelandic frame and its meaning; the English
        frame after it in the lesson that teaches it and the next, gone from the third."""
        def lesson(introduced):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 66
            for i in ("klaradu_setninguna_command", "eitthvad_nytt_command"):
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(67, "t", "is", "en")
            b.intro(sc, self.cur.by_id["gaman_ad_sja_thig"])
            b.recall(sc, self.cur.by_id["eg_hef_thad_gott"], "cloze")
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        alone = lesson(60)
        self.assertEqual(alone[:3], [("speak", "Eitthvað nýtt."), ("narrate", "Nice to see you."), ("speak", "Gaman að sjá þig.")])
        cloze = alone.index(("speak", "Kláraðu setninguna:"))
        self.assertEqual(alone[cloze + 1:cloze + 3], [("narrate", "I'm doing well."), ("speak", "Ég hef það…")])
        self.assertNotIn(("narrate", "Something new."), alone, "from the third lesson, the Icelandic alone")
        self.assertFalse(any(t and t.startswith("Complete the sentence") for _, t in alone))
        supported = lesson(66)
        self.assertEqual(supported[:3], [("speak", "Eitthvað nýtt."), ("narrate", "Something new."), ("narrate", "Nice to see you.")])
        cloze = supported.index(("speak", "Kláraðu setninguna:"))
        self.assertEqual(supported[cloze + 1:cloze + 3], [("narrate", "Complete the sentence:"), ("narrate", "I'm doing well.")],
                         "the lesson after the one that teaches it: the English after it")

    def test_the_form_work_says_its_own_lines_in_icelandic_once_taught(self):
        """#429 step 6 (lessons 63–69 on the replay of lesson 62's export, the frames of steps 4 and 5 taught: «Now say each one.» 26 times in
        eight lessons and «That's the end of the form work.» 15, the most frequent English instructions left with «A quick aside.» and «Back to
        the lesson.»): the form work's turn to the learner, «Segðu hverja setningu.», and its way back, «Æfingunni er lokið.», as «Samtalinu er
        lokið.» ends a conversation; each still the last line of its block (``unmarked_turns``), never the English once taught."""
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        say = next(i for i in self.cur.items if i.command == "number_choice_say")
        back = next(i for i in self.cur.items if i.command == "form_back")
        self.assertEqual((say.target, back.target), ("Segðu hverja setningu.", "Æfingunni er lokið."))
        for lesson in range(40, 46):  # the form work takes turns by lesson number
            sc, _ = self.themed_lesson(completed=lesson)
            blocks = [e for e in sc.exercises if e.stage in ("choice", "noun_choice", "said_of", "subjects")]
            if not blocks:
                continue
            texts = [g.text for g in sc.segments]
            self.assertNotIn(en.get("number_choice_say"), texts, f"lesson {lesson + 1}: never «Say each sentence.» once taught")
            self.assertNotIn(en.get("form_back"), texts, f"lesson {lesson + 1}: never «The exercise is over.» once taught")
            said = [g for g in sc.segments if g.text == say.target]
            self.assertTrue(said and all(g.speaker == COMMAND_VOICE for g in said))
            self.assertEqual(unmarked_turns(sc, en), [], "a way back in Icelandic is still the block's last line")
            break
        else:
            self.fail("no themed lesson played the form work")

        def block(introduced):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 68
            learner.items[say.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(69, "t", "is", "en")
            b._instruct(sc, sc.new_exercise("model", "choice", [], "x"), "number_choice_say")
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        self.assertEqual(block(60), [("speak", "Segðu hverja setningu.")], "from the third lesson, the Icelandic alone")
        self.assertEqual(block(68), [("speak", "Segðu hverja setningu."), ("narrate", "Say each sentence.")], "the English after it the lesson after")

    def test_a_part_and_a_build_up_say_their_own_lines_in_icelandic_once_taught(self):
        """#429 step 8 (lessons 65–72 on the replay of lesson 65's export, an aside's lines taught in lessons 69 and 70: «These words are in it:»
        18 times, «Let's build it up from the end.» 13 and «This word is in it:» 7, the most frequent English instructions left that an authored
        phrase can say): a part's frame inside its sentence is «Þessi orð eru í setningunni:» or «Þetta orð er í setningunni:», a framing line
        with a beat after it, and a build-up's lead is «Byrjum á endanum.», said before «Endurtaktu.»; the English after each in the lesson
        that teaches it and the next, alone from the third; before, as always."""
        from audiolesson.script import Exercise

        en = Prompts.load("en")
        items = {k: next(i for i in self.cur.items if i.command == k) for k in ("embed_part_words", "embed_part", "build_up_lead", "repeat")}
        self.assertEqual([items[k].target for k in ("embed_part_words", "embed_part", "build_up_lead")],
                         ["Þessi orð eru í setningunni:", "Þetta orð er í setningunni:", "Byrjum á endanum."])

        def said(introduced, call):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 70
            learner.items["endurtaktu"] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=50)
            if introduced is not None:
                for k in ("embed_part_words", "embed_part", "build_up_lead"):
                    learner.items[items[k].id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(71, "t", "is", "en")
            ex = sc.new_exercise("intro", "intro", [], "t")
            call(b, sc, ex)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"], sc

        words = lambda b, sc, ex: b._instruct(sc, ex, "embed_part_words", frame=True)
        build_up = lambda b, sc, ex: b._lead_instruct(sc, ex, "build_up", "repeat")
        alone, sc = said(60, words)
        self.assertEqual(alone, [("speak", "Þessi orð eru í setningunni:")], "from the third lesson, the Icelandic alone")
        self.assertEqual(sc.segments[-1].type, "pause", "a framing line: a beat before the part")
        self.assertTrue(all(g.speaker == COMMAND_VOICE for g in sc.segments if g.type == "speak"))
        self.assertEqual(said(70, words)[0], [("speak", "Þessi orð eru í setningunni:"), ("narrate", en.get("embed_part_words"))])
        self.assertEqual(said(None, words)[0], [("narrate", en.get("embed_part_words"))], "before it is taught, as always")
        self.assertEqual(said(60, lambda b, sc, ex: b._instruct(sc, ex, "embed_part", frame=True))[0], [("speak", "Þetta orð er í setningunni:")])
        self.assertEqual(said(60, build_up)[0], [("speak", "Byrjum á endanum."), ("speak", "Endurtaktu.")])
        self.assertEqual(said(70, build_up)[0], [("speak", "Byrjum á endanum."), ("narrate", en.get("build_up_lead")),
                                                 ("narrate", en.get("build_up_lead_purpose")), ("speak", "Endurtaktu.")],
                         "#648: with its English, once a lesson, what it is for")
        self.assertEqual(said(None, build_up)[0], [("narrate", en.get("build_up_lead")), ("speak", "Endurtaktu.")], "before it is taught, as always")

    def test_every_instruction_phrase_passes_the_trust_check(self):
        """#631: the lessons say no line with a pair of words that no Icelandic text has, and an instruction phrase held back is never taught,
        so its English stays."""
        self.assertIsNotNone(self.cur.trust)
        held = [it.id for it in self.cur.items if it.command and not self.cur.trust.usual(it.target)]
        self.assertEqual(held, [], "an instruction phrase the trust check holds back")

    def test_a_use_of_known_words_and_a_known_conversation_say_their_lines_in_icelandic_once_taught(self):
        """#429 step 9 (lessons 66–73 on the replay of lesson 66's export, a part's frames and a build-up's lead taught in lessons 71–73: «Made of
        words you know.» 15 times and a known conversation's opening 14, the most frequent English instructions left that an authored phrase can
        say): the first is «Úr orðum sem þú kannt.», a framing line with a beat after it, the second «Samtalið aftur.» alone (the owner, after lesson
        79: each of the learner's turns has its own «Say …» cue); the English after each in the lesson that teaches it and the next, alone from the
        third; before, as always."""
        en = Prompts.load("en")
        items = {k: next(i for i in self.cur.items if i.command == k) for k in ("from_known", "listening_intro_known")}
        self.assertEqual([items[k].target for k in ("from_known", "listening_intro_known")],
                         ["Úr orðum sem þú kannt.", "Samtalið aftur."])
        self.assertEqual(en.get("listening_intro_known"), "The conversation again.")

        def said(introduced, key, frame):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 75
            if introduced is not None:
                learner.items[items[key].id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(76, "t", "is", "en")
            ex = sc.new_exercise("intro", "intro", [], "t")
            b._instruct(sc, ex, key, frame=frame)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"], sc

        alone, sc = said(60, "from_known", True)
        self.assertEqual(alone, [("speak", "Úr orðum sem þú kannt.")], "from the third lesson, the Icelandic alone")
        self.assertEqual(sc.segments[-1].type, "pause", "a framing line: a beat before what it frames")
        self.assertTrue(all(g.speaker == COMMAND_VOICE for g in sc.segments if g.type == "speak"))
        self.assertEqual(said(75, "from_known", True)[0], [("speak", "Úr orðum sem þú kannt."), ("narrate", en.get("from_known"))])
        self.assertEqual(said(None, "from_known", True)[0], [("narrate", en.get("from_known"))], "before it is taught, as always")
        known = [("speak", "Samtalið aftur.")]
        self.assertEqual(said(60, "listening_intro_known", False)[0], known, "each sentence a line of its own (lesson 76)")
        self.assertEqual(said(75, "listening_intro_known", False)[0], known + [("narrate", en.get("listening_intro_known"))])
        self.assertEqual(said(None, "listening_intro_known", False)[0], [("narrate", en.get("listening_intro_known"))])

        # in place: a plain number made of known words opens on the Icelandic frame (``Builder._intro_from_known``)
        learner = LearnerState("is", "en", "A1")
        learner.lessons_completed = 75
        learner.items[items["from_known"].id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=60)
        b = builder(self.cur, learner=learner)
        item = self.cur.by_id["tvo_thusund_kronur"]
        b.plain.add(item.id)
        b.from_known.add(item.id)
        sc = Script(76, "t", "is", "en")
        b.intro(sc, item)
        first = next(g for g in sc.segments if g.type != "pause")
        self.assertEqual((first.type, first.text), ("speak", "Úr orðum sem þú kannt."))
        self.assertNotIn(en.get("from_known"), [g.text for g in sc.segments])

    def test_a_pick_outs_need_is_said_in_icelandic_once_taught(self):
        """#429 step 10 (lessons 67–74 on the replay of lesson 67's export, the lines before taught in lessons 67–75: a pick-out's need, «Listen for
        how long it takes, then say it.» 13 times and «Listen for the price, then say it.» 8, the most frequent of seven needs said 35 times): each
        is the question the learner asks for that information, which they have, then «Hlustaðu og segðu það.»; said after the scene, before the
        line to listen to, with the English after it in the lesson that teaches it and the next, alone from the third; before, as always. The
        other needs, and a need asked as a question of its own, stay as they were."""
        from audiolesson.listening_tasks import ListeningTask, _build

        en = Prompts.load("en")
        items = {k: next(i for i in self.cur.items if i.command == k) for k in ("pick_out_need_duration", "pick_out_need_price")}
        self.assertEqual([items[k].target for k in items],
                         ["Hvað tekur þetta langan tíma? Hlustaðu og segðu það.", "Hvað kostar þetta? Hlustaðu og segðu það."])
        for k, question in (("pick_out_need_duration", "hvad_tekur_thetta_langan_tima"), ("pick_out_need_price", "hvad_kostar_thetta")):
            self.assertTrue(items[k].target.startswith(self.cur.by_id[question].target), "the question is one the learner has")

        def heard(introduced, key, answer="svona tíu mínútur", line="Það tekur svona tíu mínútur."):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 80
            if introduced is not None:
                for i in items.values():
                    learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(81, "t", "is", "en")
            _build(b, sc, ListeningTask("pick_out", "x", "You're in town.", line, answer, "About ten minutes.", key))
            segs = [(g.type, g.text) for g in sc.segments if g.type != "pause"]
            return segs[1 : next(k for k, s in enumerate(segs) if s[1] == line)]  # between the scene and the line

        listen = ("speak", "Hlustaðu og segðu það.")
        duration, price = [("speak", "Hvað tekur þetta langan tíma?"), listen], [("speak", "Hvað kostar þetta?"), listen]
        self.assertEqual(heard(60, "pick_out_duration"), duration, "from the third lesson, the Icelandic alone, each sentence a line of its own")
        self.assertEqual(heard(80, "pick_out_duration"), duration + [("narrate", en.get("pick_out_need_duration"))])
        self.assertEqual(heard(None, "pick_out_duration"), [("narrate", en.get("pick_out_need_duration"))], "before it is taught, as always")
        self.assertEqual(heard(60, "pick_out_price", "þrjú þúsund krónur", "Það kostar þrjú þúsund krónur."), price)
        self.assertEqual(heard(60, "pick_out_time", "klukkan fimm", "Safnið lokar klukkan fimm."), [("narrate", en.get("pick_out_need_time"))],
                         "another need stays in English")

    def test_an_instruction_of_several_sentences_is_taught_by_its_sentences(self):
        """#429, lesson 75's remark («the new instruction was too long; split one this long»): a taught instruction is one sentence. One of
        several (``made_of``) is never taught whole; its sentences are, a line the learner has is not taught again, and it is said, the same
        Icelandic, once each is had, with the English while a part taught alone still has it. A learner taught one whole before keeps it, and
        its parts are not taught again."""
        from audiolesson.listening_tasks import ListeningTask, _build

        whole = [i for i in self.cur.items if i.command and i.made_of]
        self.assertEqual({i.command for i in whole}, {"pick_out_need_duration", "pick_out_need_price", "pick_out_need_number", "pick_out_need_time",
                                                     "pick_out_need_temperature", "dialogue_voiced_note"})
        for i in self.cur.items:
            if i.command and not i.made_of:
                self.assertLessEqual(len(re.findall(r"[^.?!]+[.?!]", i.target)), 1, i.id)
        bad = replace(self.cur.by_id["hlustadu_verd_command"], made_of=[])
        with self.assertRaisesRegex(CurriculumError, "one sentence"):
            validate(replace(self.cur, items=[bad if i.id == bad.id else i for i in self.cur.items]))

        def learner_with(met, lessons=80, introduced=60):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = lessons
            for i in self.cur.items:
                if i.command and not i.made_of:
                    learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            for k in met:
                learner.items[k] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            return learner

        def taught_next(learner):
            return Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1), today=TODAY).next_command()

        parts = ("hlustadu_og_segdu_command", "hvada_numer_command", "hvad_er_hitinn_command")
        fresh = learner_with(())
        for k in parts + ("hlustadu_tima_command",):
            fresh.items.pop(k, None)
        self.assertEqual(taught_next(fresh).id, "hlustadu_og_segdu_command", "a sentence alone, never the whole")
        had_whole = learner_with(("hlustadu_tima_command",))
        for k in parts:
            had_whole.items.pop(k, None)
        self.assertEqual(taught_next(had_whole).id, "hvada_numer_command", "a sentence of a whole the learner met is not taught again")

        en = Prompts.load("en")
        need = self.cur.by_id["hlustadu_verd_command"]

        def heard(learner):
            b = builder(self.cur, learner=learner)
            sc = Script(81, "t", "is", "en")
            line = "Það kostar þrjú þúsund krónur."
            _build(b, sc, ListeningTask("pick_out", "x", "You're in town.", line, "þrjú þúsund krónur", "3000 krónur.", "pick_out_price"))
            segs = [(g.type, g.text) for g in sc.segments if g.type != "pause"]
            return segs[1 : next(k for k, s in enumerate(segs) if s[1] == line)]

        no_question = learner_with(())
        no_question.items.pop("hvad_kostar_thetta", None)
        self.assertEqual(heard(no_question), [("narrate", en.get("pick_out_need_price"))], "the question not had: as always")
        has = learner_with(("hvad_kostar_thetta",))
        sentences = [("speak", "Hvað kostar þetta?"), ("speak", "Hlustaðu og segðu það.")]
        self.assertEqual(" ".join(t for _, t in sentences), need.target)
        self.assertEqual(heard(has), sentences, "both sentences had: the Icelandic alone, each sentence a line of its own (lesson 76)")
        has.items["hlustadu_og_segdu_command"].introduced_lesson = 80
        self.assertEqual(heard(has), sentences + [("narrate", en.get("pick_out_need_price"))], "its new sentence still has the English")

    def test_an_aside_says_its_own_lines_in_icelandic_once_taught(self):
        """#429 step 7 (lessons 64–71 on the replay of lesson 64's export, the form work's lines taught in lessons 67 and 68: «A quick aside.» and
        «Back to the lesson.» 19 times each in eight lessons, the most frequent English instructions left that an authored phrase can say): an
        aside opens on «Smá útúrdúr.» and ends on «Aftur að efninu.», with the English after each in the lesson that teaches it and the next,
        alone from the third; the end is still the aside's last line (``unmarked_turns``). A milestone keeps its own lines in English."""
        from audiolesson.content import Note
        from audiolesson.transitions import unmarked_turns

        en = Prompts.load("en")
        start = next(i for i in self.cur.items if i.command == "aside")
        end = next(i for i in self.cur.items if i.command == "aside_end")
        self.assertEqual((start.target, end.target), ("Smá útúrdúr.", "Aftur að efninu."))

        def aside(introduced, milestone=False):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 70
            for i in (start, end):
                if introduced is not None:
                    learner.items[i.id] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(71, "t", "is", "en")
            b.note(sc, Note(id="n", text="Some cultural fact.", milestone=milestone))
            return sc, [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        sc, alone = aside(60)
        self.assertEqual(alone, [("speak", "Smá útúrdúr."), ("narrate", "Some cultural fact."), ("speak", "Aftur að efninu.")],
                         "from the third lesson, the Icelandic alone")
        self.assertTrue(all(g.speaker == COMMAND_VOICE for g in sc.segments if g.type == "speak"))
        self.assertEqual(unmarked_turns(sc, en), [], "«Aftur að efninu.» is the aside's end line")
        # review of #580: another instruction in its place is no end line
        wrong = [(k, g) for k, g in enumerate(sc.segments) if g.text == "Aftur að efninu."]
        k, g = wrong[-1]
        sc.segments[k] = replace(g, text="Endurtaktu.", role="command")
        self.assertEqual(unmarked_turns(sc, en), ["note: n: no end line"], "an aside that ends on «Endurtaktu.» has no end line")
        _, supported = aside(70)
        self.assertEqual(supported, [("speak", "Smá útúrdúr."), ("narrate", en.get("aside")), ("narrate", "Some cultural fact."),
                                     ("speak", "Aftur að efninu."), ("narrate", en.get("aside_end"))], "the lesson after: the English after each")
        _, before = aside(None)
        self.assertEqual(before, [("narrate", en.get("aside")), ("narrate", "Some cultural fact."), ("narrate", en.get("aside_end"))],
                         "before it is taught, as always")
        _, milestone = aside(60, milestone=True)
        self.assertEqual(milestone, [("narrate", en.get("milestone_intro")), ("narrate", "Some cultural fact."), ("narrate", en.get("milestone_end"))])

    def test_the_closing_and_the_goal_say_their_leads_in_icelandic_once_taught(self):
        """#429 step 18: the closing's announcement and the goal's lead, said in every lesson, in Icelandic once taught: the closing opens on «Að lokum
        förum við yfir nýja efnið.», the English line the same words, «some of» in it when the closing leaves an item out; the goal's lead is «Þetta
        lærum við í dag.» (#429 step 31: a sentence, not a heading) from the lesson after the one that teaches it (the goal comes before the day's new
        instruction), the goal itself in the learner's language as a sentence of its own."""
        en = Prompts.load("en")
        ids = {"final_block": "ad_lokum_forum_command", "lesson_goal_lead": "thetta_laerum_vid_command"}

        def said(introduced, call):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 80
            if introduced is not None:
                for i in ids.values():
                    learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(81, "t", "is", "en")
            call(b, sc)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        def closing(some):
            def call(b, sc):
                ex = b.final_block_announce(sc)
                if some:
                    b.final_block_some(sc, ex)
            return call

        goal = lambda b, sc: b._say_goal(sc, sc.new_exercise("opening", None, [], "lesson goal"), en.get("lesson_goal", goal="Ask the way."))
        self.assertEqual(said(70, closing(False)), [("speak", "Að lokum förum við yfir nýja efnið.")], "from the third lesson, the Icelandic alone")
        self.assertEqual(said(70, closing(True)), [("speak", "Að lokum förum við yfir nýja efnið.")], "it claims no «all»: it stays as it is")
        self.assertEqual(said(80, closing(True)), [("speak", "Að lokum förum við yfir nýja efnið."), ("narrate", en.get("final_block_some"))])
        self.assertEqual(said(None, closing(False)), [("narrate", "Finally, we go over the new material.")], "before it is taught, the same words")
        self.assertEqual(said(None, closing(True)), [("narrate", "Finally, we go over some of the new material.")])
        self.assertEqual(said(70, goal), [("speak", "Þetta lærum við í dag."), ("narrate", "Ask the way.")])
        self.assertEqual(said(80, goal), [("speak", "Þetta lærum við í dag."), ("narrate", "This is what we learn today."), ("narrate", "Ask the way.")])
        self.assertEqual(said(None, goal), [("narrate", "This is what we learn today."), ("narrate", "Ask the way.")], "before it is taught, the same words")

    def test_the_form_work_says_its_lead_and_its_closing_line_in_icelandic_once_taught(self):
        """#429 step 20 (lessons 76–82 on the replay of lesson 76's export: the form work's lead in the goal and «Today's form work again.» in the
        closing, in every lesson, the most frequent English instructions no phrase said): the goal's form work opens on «Þetta æfum við í dag.»
        (step 34: a sentence, not a heading) from the lesson after the one that teaches it, what the form work is in the learner's language; the closing's question opens on
        «Æfing dagsins aftur.», the English line the same words, with it in the lesson that teaches it and the next and alone from the third."""
        en = Prompts.load("en")
        ids = ("thetta_aefum_vid_command", "aefing_dagsins_aftur_command")
        item = next(i for i in self.cur.items if i.subjects)
        key = next(iter(item.subjects))

        def said(introduced, call):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 80
            if introduced is not None:
                for i in ids:
                    learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled", introduced_lesson=introduced)
            b = builder(self.cur, learner=learner)
            sc = Script(81, "t", "is", "en")
            call(b, sc)
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        goal = lambda b, sc: b._say_goal(sc, sc.new_exercise("opening", None, [], "lesson goal"), en.get("lesson_goal_subjects"),  # noqa: E731
                                         lead_key="lesson_goal_form_lead")
        again = lambda b, sc: b.subject_again(sc, item, key)  # noqa: E731
        what = "A sentence you know, about someone else."
        self.assertEqual(said(70, goal), [("speak", "Þetta æfum við í dag."), ("narrate", what)], "from the third lesson, the Icelandic alone")
        self.assertEqual(said(80, goal), [("speak", "Þetta æfum við í dag."), ("narrate", "This is what we practise today."), ("narrate", what)])
        self.assertEqual(said(None, goal), [("narrate", "This is what we practise today."), ("narrate", what)], "before it is taught, as always")
        self.assertEqual(said(70, again)[0], ("speak", "Æfing dagsins aftur."))
        self.assertEqual(said(80, again)[:2], [("speak", "Æfing dagsins aftur."), ("narrate", "Today's form work again.")])
        self.assertEqual(said(None, again)[0], ("narrate", "Today's form work again."), "before it is taught, the same words")

    def test_the_form_work_says_what_it_is_in_icelandic_once_taught(self):
        """#429 step 24 (the goal's form work in every lesson that plays a subject choice, in English after its lead): what the form work is,
        «A sentence you know, about someone else.», is said «Setning sem þú kannt, um einhvern annan.» (the same words) after «Þetta æfum við í dag.»
        from the lesson after the one that teaches it, as the lead is (the goal comes before the day's new instruction), the English after it
        in the lesson that teaches it and the next."""
        en = Prompts.load("en")
        self.assertTrue(en.get("lesson_goal_subjects").endswith(" " + en.get("form_work_subjects")), "the goal ends on the phrase's own words")
        lead, body = "thetta_aefum_vid_command", "setning_sem_thu_kannt_command"

        def said(introduced, taught=(lead, body)):
            learner = LearnerState("is", "en", "A1")
            learner.lessons_completed = 80
            for i in taught:
                learner.items[i] = ItemState(stage="meaning", successes=2, recalled=2, last_outcome="recalled",
                                             introduced_lesson=introduced if i == body else 50)
            b = builder(self.cur, learner=learner)
            sc = Script(81, "t", "is", "en")
            b._say_goal(sc, sc.new_exercise("opening", None, [], "lesson goal"), en.get("lesson_goal_subjects"),
                        lead_key="lesson_goal_form_lead", body_key="form_work_subjects")
            return [(g.type, g.text) for g in sc.segments if g.type != "pause"]

        what = "A sentence you know, about someone else."
        self.assertEqual(said(70), [("speak", "Þetta æfum við í dag."), ("speak", "Setning sem þú kannt, um einhvern annan.")],
                         "from the third lesson, the Icelandic alone")
        self.assertEqual(said(80), [("speak", "Þetta æfum við í dag."), ("speak", "Setning sem þú kannt, um einhvern annan."), ("narrate", what)],
                         "the lesson after the one that teaches it: the English follows")
        self.assertEqual(said(70, taught=(lead,)), [("speak", "Þetta æfum við í dag."), ("narrate", what)], "not taught: the English as before")

    def test_an_instruction_is_asked_as_an_instruction_by_name(self):
        """#583: an instruction's meaning, the cue the lesson and the written review ask it by, names it an instruction, in every language: «Say:
        the instruction "How do you say".», never «Say: How do you say», read as two frames in a row. It gives the phrase's own words: where they
        differ from the English line it replaces, the cue gives the words (lessons 67 and 68: «"Now say each one" has no "now"»)."""
        # said aloud, the label first and a colon for the pause, since quotation marks are not heard (the owner, 2026-11-26: «the instruction say»
        # ran together): «An instruction: Say each sentence.»
        for lang in ("en", "ja"):
            cur = load_curriculum(ROOT / "curricula" / "is-en", known_lang=lang)
            for item in (i for i in cur.items if i.command):
                if lang == "en":
                    words = re.fullmatch(r'the instruction "([^"]+)"', item.meaning)
                    self.assertIsNotNone(words, item.id)
                    self.assertEqual(item.spoken_meaning, f"An instruction: {words.group(1)}", item.id)
                else:
                    words = re.fullmatch(r"指示の「([^」]+)」", item.meaning)
                    self.assertIsNotNone(words, item.id)
                    self.assertEqual(item.spoken_meaning, f"指示：{words.group(1)}", item.id)
        en = load_curriculum(ROOT / "curricula" / "is-en", known_lang="en").by_id
        self.assertEqual(en["segdu_hverja_setningu_command"].meaning, 'the instruction "Say each sentence"', "no «now» the answer does not hold")
        self.assertEqual(en["hlustadu_verd_command"].meaning, 'the instruction "How much does this cost? Listen and say it"', "the question it asks")
        self.assertEqual(en["hvernig_segir_madur_command"].meaning, 'the instruction "How do you say"', "the English line, where it is the words")

    def test_the_commands_come_one_a_lesson_in_their_order(self):
        order = [i.id for i in self.cur.items if i.command]
        self.assertEqual(order, ["endurtaktu", "hlustadu", "haegt_command", "hlustadu_aftur", "edlilegum_hrada_command", "svarid_command",
                                 "aftur_ad_tala_command", "samtalinu_lokid_command", "stutt_samtal_command", "segdu_command", "hvernig_segir_madur_command",
                                 "klaradu_setninguna_command", "eitthvad_nytt_command", "segdu_hverja_setningu_command", "aefingunni_lokid_command",
                                 "sma_utudur_command", "aftur_ad_efninu_command",
                                 "thessi_ord_command", "byrjum_a_endanum_command", "thetta_ord_command", "ur_ordum_command", "samtalid_aftur_command",
                                 "hlustadu_og_segdu_command", "hvada_numer_command", "hvad_er_hitinn_command", "hlustadu_tima_command", "hlustadu_verd_command", "hlustadu_numer_command", "hlustadu_klukkan_command", "hlustadu_hiti_command",
                                 "fyrsta_ordid_command", "her_segir_madur_command", "notadu_thad_i_setningu_command",
                                 "hluti_af_samtali_command", "nog_af_samtali_command", "svaradu_nuna_command",
                                 "ad_lokum_forum_command", "thetta_laerum_vid_command", "hann_svarar_command", "hun_svarar_command",
                                 "thetta_aefum_vid_command", "aefing_dagsins_aftur_command", "annad_stutt_samtal_command",
                                 "komid_ad_ther_command", "bua_til_setninguna_command", "setning_sem_thu_kannt_command",
                                 "sem_karlmadur_command", "sem_kona_command", "ein_tala_olikar_myndir_command",
                                 "eitt_nafnord_tvaer_myndir_command", "ein_sogn_adrir_gerendur_command", "sognin_er_command", "med_ordinu_command",
                                 "breytist_i_command", "her_er_thad_command", "nu_kemur_annad_command", "thu_kannt_thetta_command", "eins_og_command",
                                 "i_annarri_setningu_command", "svaradu_thegar_command", "stutt_svor_command", "svaradu_stutt_svor_command",
                                 "ordid_breytist_command", "setning_sem_thu_hefur_ekki_heyrt_command"],
                         "lesson 54's then lesson 57's, by how often the lessons say them")
        learner = LearnerState("is", "en", "A1")
        for i in ("endurtaktu", "hlustadu"):
            learner.items[i] = ItemState(stage="meaning", successes=2, recalled=1, last_outcome="recalled", due=(TODAY + timedelta(days=3)).isoformat())
        learner.lessons_completed = 54
        planner = Planner(self.cur, learner, Prompts.load("en"), Timing(level="A1"), PlanConfig(minutes=30, seed=1), today=TODAY)
        self.assertEqual(planner.next_command().id, "haegt_command")


if __name__ == "__main__":
    unittest.main()
