#!/usr/bin/env python3
"""Replay a feedback export's lesson and the next ones, and print the daily-read table.

The daily read (docs/LEARNING-DESIGN.md §1, last checklist) starts from the export of the lesson
the learner just heard: its ``learner.before.json`` and ``manifest.json`` (the arguments it was
generated with). This rebuilds that lesson with the current code, as ``generate`` would, then
continues for ``--lessons`` lessons in all, and prints one table of the figures the reads compare:
length, short items said alone, sentence uses, narration repeats, open items, generated sentences by
form, listening scenes, and the planner's own records.

    python tools/replay_lesson.py EXPORT_DIR [--trip PROFILE] [--lessons 3] [--curriculum curricula/is-en] [--scene-sheet]
                                 [--rows 'new items,theme'] [--transcripts DIR]

``EXPORT_DIR`` is the ``lesson-NNN`` folder of an export. ``--trip`` is the private trip profile
(the channel topic's TOML), if the lesson was generated with ``--trip``: it orders the new items
and is read only for that. Its contents are never printed, and nothing is written anywhere.

The first column is the exported lesson rebuilt: when the code is the export's own revision it
reproduces the lesson exactly (the script reports the exported lesson's own size beside it). The
later columns are continuations under a stated assumption about the next day's review: every new
item recalled; open items asked are recalled, except those of ``--fail-words`` words or more.

``--rows 'new items,theme'`` prints only the rows whose label holds one of those words (a check that compares three rows needs
three, not seventy); ``--transcripts DIR`` also writes each lesson's transcript there, to read what the learner would hear.

``--scene-sheet`` prints, instead of the table, the scene check's sheet of the pattern sentences the
replayed lessons said with no verdict (G6, docs/SCENE-REVIEW.md), as TOML to fill in.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from audiolesson.cli import _plan, _toml_key  # noqa: E402
from audiolesson.learner import lesson_target, retention_report  # noqa: E402
from audiolesson.nouns import noun_report  # noqa: E402
from audiolesson.review_wholes import bare_parts_with_a_home, parts_outside_their_whole  # noqa: E402
from audiolesson.cando import for_season, load_cando, priority_items  # noqa: E402
from audiolesson.content import for_background, for_instructions, load_curriculum, said_scene_rows, scene_sheet  # noqa: E402
from audiolesson.learner import LearnerState  # noqa: E402
from audiolesson.planner import PlanConfig, Planner, apply_to_learner, semantic_set_tags  # noqa: E402
from audiolesson.themes import in_season, load_themes, scenario_order  # noqa: E402
from audiolesson.prompts import Prompts  # noqa: E402
from audiolesson.timing import Timing  # noqa: E402
from audiolesson.transitions import unmarked_turns  # noqa: E402
from audiolesson.text import WORD  # noqa: E402
from audiolesson.trip import load_trip  # noqa: E402

_WORD = WORD
_SLOT = re.compile(r"\{[^{}]+\}")


def words(text: str | None) -> list[str]:
    return [w.lower() for w in _WORD.findall(text or "")]


def _template(t: str) -> re.Pattern:
    return re.compile("^" + ".+".join(re.escape(p) for p in _SLOT.split(t)) + "$", re.I)


def form_of(cur, ex) -> str:
    """plain / negative / question, by matching a generated sentence against its construction's templates."""
    text = ex.label.split(": ", 1)[-1].strip()
    for i in ex.item_ids:
        c = cur.by_id.get(i)
        if c is None or c.kind != "construction":
            continue
        if c.negative and _template(c.negative).match(text):
            return "negative"
        if c.question and _template(c.question).match(text):
            return "question"
    return "plain"


def said_lines(sc) -> list[str]:
    """The target-language lines a lesson says, spoken or as a model answer: what the scene check judges (G6)."""
    return [s.text for s in sc.segments if s.type in ("speak", "answer") and s.lang == sc.target_lang and s.text]


def print_scene_sheet(cur, said: list[str], heading: str) -> int:
    """``--scene-sheet`` (G6, docs/SCENE-REVIEW.md): the pattern sentences in ``said`` with no verdict (``said_scene_rows``), as ``[scenes.<pattern>]`` tables to
    fill in: a line per fill, its sentences as a comment. The plain sentence comes first, since a scene line is the cue of the plain sentence only; a fill said
    only as a negative or a question gets its plain sentence from ``scene_sheet``, so the scene written is never one for the form alone."""
    rows = said_scene_rows(cur, said)
    per_fill: dict[tuple[str, str], list[tuple[str | None, str, str]]] = {}
    for pattern, fill, form, sentence, meaning in rows:
        per_fill.setdefault((pattern, fill), []).append((form, sentence, meaning))
    print(f"# {heading}")
    last = None
    for (pattern, fill), sentences in per_fill.items():
        if pattern != last:
            c = cur.by_id[pattern]
            print(f"\n[scenes.{_toml_key(pattern)}]  # «{c.target}» {c.meaning}")
            last = pattern
        if all(form for form, _, _ in sentences):
            sentences = [(None, s, m) for _, _, s, m in scene_sheet(cur, [pattern], {pattern, fill})] + sentences
        print(f'{_toml_key(fill)} = ""  # ' + " · ".join(f"«{s}» {m}" for _, s, m in sentences))
    print(f"\n# {len({(r[0], r[3]) for r in rows})} sentences, {len(per_fill)} fills", file=sys.stderr)
    return 0


def m_guard(sc) -> bool:
    """#294: the second half started through the guard, the target not counted as taught."""
    return bool(sc.meta.get("rotation_guard"))


def measure(cur, sc, known_constructions: int) -> dict:
    """The daily-read figures of one built lesson."""
    m, exs = sc.meta, sc.exercises
    answers = collections.defaultdict(list)
    for s in sc.segments:
        if s.type == "answer" and s.exercise is not None:
            answers[s.exercise].append(" ".join(words(s.text)))
    narrated = [s.text for s in sc.segments if s.type == "narrate" and s.speaker == "instructor" and s.text]
    # #241 (Now row 4): any instructor narration running straight into a target-language line with no beat, whatever its role
    # (so the row doesn't depend on ``Builder._frame``). Not counted: the cues for the learner's own action, which join their line,
    # and a note's prose, where the Icelandic stays inline.
    prompts = Prompts.load(cur.known_lang)
    def _cue_re(key: str) -> list:
        raw = prompts.data[key]
        return [re.compile("^" + re.sub(r"\\\{\w+\\\}", ".*", re.escape(t)) + "$", re.S) for t in (raw if isinstance(raw, list) else [raw])]

    cue_res = [r for k in ("repeat", "slowly", "natural", "build_up", "build_up_lead", "reply", "cloze", "hinted") for r in _cue_re(k)]
    note_ex = {e.index for e in exs if e.kind == "note"}
    unframed = sum(
        1 for a, b in zip(sc.segments, sc.segments[1:])
        if a.type == "narrate" and a.speaker == "instructor" and b.type in ("speak", "answer")
        and a.exercise not in note_ex and not any(r.match(a.text) for r in cue_res)
    )
    situations = collections.Counter(t for t in narrated if len(t) > 25)
    intros = sorted(e.start / 60 for e in exs if e.kind in ("intro", "embed"))
    short = {}
    for i in m["new_items"]:
        it = cur.by_id[i]
        if it.kind in ("construction", "transform") or len(words(it.target)) > 1:
            continue
        alone, sentences, distinct, scenes = 1, 0, set(), 0
        for e in exs:
            if i not in e.item_ids or e.kind == "intro":
                continue
            said = answers.get(e.index, [])
            if " ".join(words(it.target)) in said:
                if it.kind != "vocab" and (e.kind == "connect" or e.stage == "situation"):
                    scenes += 1  # an utterance in a scene is its proper use, not a drill (#187): not counted as alone
                else:
                    alone += 1
            else:
                sentences += 1
                distinct.update(said)
        short[i] = (alone, sentences, len(distinct), scenes)
    # #187: a part (any vocab item) or short utterance asked alone after a sentence holding it was already said this lesson
    said_before: list[str] = []
    part_after_whole = scenes_after_whole = 0
    for e in exs:
        said = answers.get(e.index, [])
        it = cur.by_id.get(e.item_ids[0]) if e.item_ids else None
        scene = it is not None and it.kind != "vocab" and e.stage == "situation"  # an utterance in a scene is allowed (#187), but kept visible
        if it and e.kind == "recall" and it.kind not in ("construction", "transform") and e.item_ids[0] not in m["new_items"] and (it.kind == "vocab" or len(words(it.target)) <= 2):
            own = " ".join(words(it.target))
            if own in said and any(f" {own} " in f" {t} " and t != own for t in said_before):
                if scene:
                    scenes_after_whole += 1
                else:
                    part_after_whole += 1
        said_before.extend(said)
    # #192: how often one sentence is said in the lesson: every model answer (the repeat included), partner lines of a
    # dialogue, and an introduction once, keyed by its text
    said_times = collections.Counter()
    for g in sc.segments:
        if g.exercise is None or not g.text or g.exercise >= len(exs):
            continue
        kind = exs[g.exercise].kind
        if g.type == "answer" and kind != "intro" or g.type == "speak" and kind == "dialogue" and g.role is None:
            said_times[" ".join(words(g.text))] += 1
    for e in exs:
        if e.kind == "intro" and e.item_ids and e.item_ids[0] in cur.by_id:
            said_times[" ".join(words(cur.by_id[e.item_ids[0]].target))] += 1
    most_said = said_times.most_common(1)[0][1] if said_times else 0
    open_practice = {i: sum(1 for e in exs if i in e.item_ids) for i in m.get("open_items", [])}
    forms = collections.Counter(form_of(cur, e) for e in exs if e.kind == "generative")
    per_construction = collections.Counter(
        c for e in exs if e.kind == "generative" for c in e.item_ids[:3] if cur.by_id.get(c) and cur.by_id[c].kind == "construction"
    )
    return {
        "lesson": sc.lesson_number,
        "minutes": round(max(e.start + e.duration for e in exs) / 60, 1),
        "exercises": len(exs),
        "new items": len(m["new_items"]),
        "new components, weighted (forms)": (f"{m['new_components']['total']:g} ({m['new_components']['forms']:g})" if m.get("new_components") else "–"),
        "constructions known at start": known_constructions,
        "short new item alone, most": max((v[0] for v in short.values()), default=0),
        "short items (alone / in sentences / distinct)": ", ".join(f"{k} {v[0]}/{v[1]}/{v[2]}" + (f" +{v[3]} in scenes" if v[3] else "") for k, v in short.items()) or "–",
        "short review item alone after its sentence": f"{part_after_whole}" + (f" +{scenes_after_whole} in scenes" if scenes_after_whole else ""),
        "new items for the theme's next level (taken / lacked)": (
            f"{sum(1 for i in m['new_items'] if i in m['theme_target']['wanted'])} / {len(m['theme_target']['wanted'])}" if m.get("theme_target") else "–"
        ),
        "new items in the scene the lesson plays (#327, inside / new)": (
            f"{m['new_in_scene']['inside']} / {m['new_in_scene']['new']}" if m.get("new_in_scene") else "–"
        ),
        "today's new items said as a turn of the played exchange (#327)": (
            (", ".join(m["new_in_scene"].get("in_turns", [])) or "0") if m.get("new_in_scene") else "–"
        ),
        "topic the day's new material shares (#327)": m.get("day_topic") or "–",
        "most new items of one set": max((sum(1 for i in m["new_items"] if g & set(cur.by_id[i].tags)) for g in semantic_set_tags(PlanConfig().semantic_sets)), default=0),
        "most times one sentence is said": most_said,
        "longest gap between introductions (min)": round(max((b - a for a, b in zip(intros, intros[1:])), default=0), 1),
        "most narrations of one situation": situations.most_common(1)[0][1] if situations else 0,
        "«Quick review» announcements": narrated.count("Quick review: two separate situations."),
        "«something you haven't heard yet» announcements": sum(1 for t in narrated if "haven't heard yet" in t or "まだ聞いたことのない" in t),
        "narrations with «{»": sum(1 for t in narrated if "{" in t),
        "open items fitted / waiting": f"{len(m.get('open_items', []))} / {len(m.get('open_not_fitted', []))}",
        "new words introduced through the catch / words caught before / pick-outs heard in the last 3 lessons (#339)": (
            f"{len(m.get('catch_introductions', []))} / {m.get('caught_before', 0)} / {m.get('pick_outs_recent', 0)} of {len(m.get('pick_outs_heard', []))}"
        ),
        "catch: new vocab items by outcome / pick-out lines usable now (#339)": (
            ", ".join(f"{k} {v}" for k, v in m.get("catch_candidates", {}).items()) or "–"
        ) + f" / {m.get('pick_out_pool', 0)}",
        "hard items: practised / through connections, fewest (#326)": (
            f"{len(m.get('hard_connections', {}))} / " + str(min((v['connections'] for v in m.get('hard_connections', {}).values() if v['practices'] >= 3), default="–"))
        ),
        "hard items with no connection to practise them through, asked 3+ times (content gaps, #326)": ", ".join(
            i for i, v in m.get("hard_connections", {}).items() if v["practices"] >= 3 and not v["connections"]
        ) or "–",
        "hard items: most times one sentence is asked (#326)": max((v["same_sentence_max"] for v in m.get("hard_connections", {}).values()), default="–"),
        "open item practices, fewest": min(open_practice.values(), default="–"),
        "most appearances of one new item": max((sum(1 for e in exs if i in e.item_ids) for i in m["new_items"]), default=0),
        "generated sentences (plain / negative / question)": f"{sum(forms.values())} ({forms['plain']} / {forms['negative']} / {forms['question']})",
        "pattern sentences said with no scene verdict (G6)": len({(r[0], r[3]) for r in said_scene_rows(cur, said_lines(sc))}),
        "most sentences of one construction": max(per_construction.values(), default=0),
        "forms modelled this lesson (#211)": ", ".join(m.get("forms_modelled_now", [])) or "–",
        "theme (level) / plays": f"{m['theme']['id']} ({m['theme']['level']}) / {m['theme']['plays']}" if m.get("theme") else "–",
        "listening dialogues": len(m.get("dialogues_listened", [])),
        "minutes after the target serving neither a target expression nor a scene (#238)": f"{m.get('spare_unserved_s', 0) / 60:.1f} (target reached at {m.get('target_reached_at', 0) / 60:.1f})",
        "longest run of generated sentences in a row (#238)": m.get("longest_generated_run", 0),
        "pick-out / unknown-word exercises after the target (#248)": f"{m.get('pick_out_count', 0)} / {m.get('catch_unknown_count', 0)}",
        "pick-outs whose line holds nothing but a drilled frame and the answer (#248 step 2)": m.get("pick_out_echo_count", 0),
        "longest run of one kind of exercise after the target (#248)": m.get("longest_kind_run_after_target", 0),
        "new items' middle rung given to the due reviews, which could not fit (#439)": "yes" if m.get("reviews_starved") else "no",
        "items asked again after the learner's review today (#238)": ", ".join(m.get("asked_after_review", [])) or "0",
        "second new theme level (#327)": m.get("second_theme") or "–",
        "theme levels heard again (#218 b1)": ", ".join(m.get("heard_themes", [])) or "–",
        "heard-only lines": narrated.count(Prompts.load(cur.known_lang).get("listening_line")),
        "tried lines / bonus questions": f"{len(m.get('listening_tried', []))} / {len(m.get('bonus_review', []))}",
        "lines a listening scene asks for that were never taught (#240)": len(m.get("listening_untaught", [])),
        "framing lines followed by an example without a beat (#241)": unframed,
        "review questions: a part beside its whole, or one answer asked twice (#239)": parts_outside_their_whole(_plan(sc, cur)["review"], cur),
        "longest stretch without a scene, minutes (#273)": f"{m.get('longest_without_scene_s', 0) / 60:.1f}",
        "a sentence asked again within a minute (#273)": m.get("asked_again_within_spacing", 0),
        "review questions asking a part bare although it has a home (#262)": ", ".join(bare_parts_with_a_home(_plan(sc, cur)["review"], cur)) or "–",
        "trivial questions (a cue that is its answer) in the lesson / in the review (#277)": f"{len(m.get('trivial_questions', []))} / {sum(1 for r in _plan(sc, cur)['review_refined'] if r['kind'] == 'trivial')}",
        "recombine prompts promising a link that is not there (#287)": ", ".join(m.get("unkept_links", [])) or "–",
        "framing lines whose claim does not hold (target 0)": "; ".join(m.get("unkept_claims", [])) or "–",
        "turns between tasks with no line, or one out of place (target 0)": "; ".join(unmarked_turns(sc, prompts)) or "–",
        "new words given the slow, split model (#212)": ", ".join(m.get("hard_words", [])) or "–",
        "new phrases whose hard words are modelled / reported-hard items given the slow model (#337)": f"{', '.join(m.get('phrase_hard_words', {})) or '–'} / {', '.join(m.get('slow_models_reported', [])) or '–'}",
        "review questions changed to keep each expression once (#239)": ", ".join(f"{r['kind']}:{'+'.join(r['items'])}" for r in _plan(sc, cur)["review_refined"]) or "–",
        "cheap constructions": ", ".join(m.get("cheap_constructions", [])) or "–",
        "refresh sentences": sum((m.get("refresh_sentences") or {}).values()),
        "variants": ", ".join(m.get("variant_items", [])) or "–",
        "bare_cap_lapsed": m.get("bare_cap_lapsed"),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("export", type=Path, help="the lesson-NNN folder of a feedback export")
    ap.add_argument("--trip", type=Path, default=None, help="the private trip profile, if the lesson used --trip")
    ap.add_argument("--background", default=None, help="the learner's background for the asides (ja), where the export's arguments have none")
    ap.add_argument("--lessons", type=int, default=3, help="lessons to build, the exported one included (default 3)")
    ap.add_argument("--curriculum", default="curricula/is-en")
    ap.add_argument("--known", default=None, help="the instructions' language, where it differs from the export's (#643: a learner switched to it)")
    ap.add_argument("--fail-words", type=int, default=3, help="continuation: open items of this many words or more fail again")
    ap.add_argument("--scene-sheet", action="store_true", help="print the scene check's sheet of the sentences said with no verdict (TOML), not the table")
    ap.add_argument("--rows", default="", help="only the rows whose label holds one of these words, comma-separated, case ignored (e.g. 'new items,theme')")
    ap.add_argument("--transcripts", type=Path, default=None, help="also write each lesson's transcript (lesson-NNN.transcript.md) to this folder")
    args = ap.parse_args(argv)

    manifest = json.loads((args.export / "manifest.json").read_text(encoding="utf-8"))
    gen = manifest.get("generate_args", [])

    def arg(name: str, default=None):
        return gen[gen.index(name) + 1] if name in gen else default

    if "--trip" in gen and args.trip is None:
        print("warning: the lesson was generated with --trip; without --trip here the new items differ", file=sys.stderr)
    minutes = float(arg("--minutes", 30))
    known = args.known or arg("--known")
    cur = load_curriculum(args.curriculum, known_lang=known)
    learner = LearnerState.load(args.export / "learner.before.json")
    learner.switch_known(cur)  # #643: as `generate` does when the instructions' language changed
    cur, _mode, _withdrawn = for_instructions(cur, learner, arg("--instructions", "gradual"))  # #429: the learner's choice, as `generate` reads it
    cur = for_background(cur, args.background if args.background is not None else arg("--background", ""))  # the asides the learner's background can follow
    priority: list[str] = []
    scenarios = load_cando(args.curriculum, cur) if Path(args.curriculum).is_dir() else []
    trip = load_trip(args.trip) if args.trip else None
    if trip is not None:
        priority = priority_items(cur, for_season(scenarios, trip.season), trip.boost)
    # the lesson's theme exchange (#149 1b-ii), loaded as `generate` does
    themes = in_season(load_themes(args.curriculum, cur, scenarios), scenarios, trip.season if trip else None) if scenarios else []
    theme_scenarios = scenario_order(for_season(scenarios, trip.season) if trip else scenarios, trip.boost if trip else ()) if themes else []
    prompts = Prompts.load(cur.known_lang)
    day = date.fromisoformat(manifest["created_at"][:10])

    exported = None
    scripts = list(args.export.glob("*.script.json"))
    if scripts:
        raw = json.loads(scripts[0].read_text(encoding="utf-8"))
        ex = raw.get("exercises", [])
        if ex:
            exported = (len(ex), round(max(e["start"] + e["duration"] for e in ex) / 60, 1))

    rows: list[dict] = []
    said: list[str] = []
    for _ in range(args.lessons):
        known_c = sum(1 for c in cur.items if c.kind == "construction" and learner.knows(c.id))
        # as `generate`: the pace and the target rate worked out, the lesson's share planned, both stored once it is built (#410)
        pace, _why, rate, _twhy = learner.plan_pace(minutes, day, cur.lesson_review_ids)
        target = lesson_target(rate, minutes)  # the lesson plans from its target of weighted components (#218 b3)
        timing = Timing(level=learner.level or cur.level, speech_ratio=dict(learner.speech_calibration))
        sc = Planner(cur, learner, prompts, timing, PlanConfig(minutes=minutes, new_items=pace, new_target=target, priority=priority, themes=themes, theme_scenarios=theme_scenarios), today=day).build()
        rows.append(measure(cur, sc, known_c))
        if args.transcripts is not None:
            args.transcripts.mkdir(parents=True, exist_ok=True)
            (args.transcripts / f"lesson-{sc.lesson_number:03d}.transcript.md").write_text(sc.transcript(), encoding="utf-8")
        said += said_lines(sc)
        apply_to_learner(sc, learner, day)
        learner.keep_pace(pace, rate)
        rows[-1]["target, weighted components (#410: stored as `generate` stores it)"] = f"{target:g}"
        rows[-1]["nouns that have met a form (#270)"] = noun_report(cur, learner)
        rows[-1]["target delivered / second half by the guard (#294)"] = "guard" if m_guard(sc) else ("yes" if sc.meta.get("target_delivered") else "no")
        rows[-1]["speech touching at a change of voice (#301)"] = sc.meta.get("touching_switches", "–")
        rows[-1]["switch gaps inserted (#301)"] = sc.meta.get("switch_pauses", "–")
        rows[-1]["confirmed recall rate by gap, 3–6 / 7–13 / 14+ days (#220)"] = " · ".join(f"{k}: {v}" for k, v in retention_report(learner).items())
        rows[-1]["nouns asked bare in the lesson's own recall (#270)"] = ", ".join(sc.meta.get("bare_noun_recalls", [])) or "–"
        day += timedelta(days=1)
        m = sc.meta
        asked = m.get("open_items", []) + m.get("open_not_fitted", [])[:3]
        failed = [i for i in asked if len(words(cur.by_id[i].target)) >= args.fail_words]
        learner.report(failed, [], day, lesson_number=sc.lesson_number,
                       recalled=[i for i in m["new_items"] + asked if i not in failed])

    if args.scene_sheet:
        # the sheet in the course's primary language, as `audiolesson scene-check` prints it: the scenes are written in it
        return print_scene_sheet(load_curriculum(args.curriculum), said, f"The scene check's sheet (docs/SCENE-REVIEW.md): the pattern sentences lessons "
                                 f"{rows[0]['lesson']}–{rows[-1]['lesson']} said with no verdict, on the replay of {args.export.name}.")
    print(f"Replay of {args.export.name} (exported LLA {manifest.get('revisions', {}).get('lla', '?')[:7]}), "
          f"--minutes {minutes:g}, trip ordering {'on' if priority else 'off'}")
    if exported:
        print(f"Exported lesson: {exported[0]} exercises, {exported[1]} min; rebuilt here: "
              f"{rows[0]['exercises']} exercises, {rows[0]['minutes']} min")
    print()
    print("| | " + " | ".join(f"lesson {r['lesson']}" for r in rows) + " |")
    print("|---" * (len(rows) + 1) + "|")
    wanted = [w.strip().lower() for w in args.rows.split(",") if w.strip()]
    for key in rows[0]:
        if key == "lesson" or (wanted and not any(w in key.lower() for w in wanted)):
            continue
        print(f"| {key} | " + " | ".join(str(r[key]) for r in rows) + " |")
    print()
    print(f"Lessons after the first assume: every new item recalled next day; open items asked recalled, "
          f"except those of {args.fail_words}+ words.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
