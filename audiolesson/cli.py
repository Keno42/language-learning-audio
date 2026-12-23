"""Command line: generate / render / report / status / validate / voices."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from . import whole_meaning
from . import __version__
from .themes import in_season, load_themes, scenario_coverage, scenario_order, unranked_themes
from .cando import check_horizon, coverage, for_season, format_coverage, load_cando, priority_items, simulate_reach
from .exercises import meaning_prompt, meaning_prompts, speak_as
from .content import INSTRUCTION_MODES, PATTERN_SCENE, CurriculumError, for_background, for_instructions, ask_without_addressee, cue_texts, same_meaning_answers, subject_unnamed, scene_covered, scene_sheet, dialogue_sequencing_report, frame_gap_report, load_curriculum, notes_cutting_sentences, part_before_whole_report, phrase_frames, pronoun_cues, unlinked_instances
from .learner import LOADS, NEW_TARGET_MINUTES, LearnerState, lesson_target, parse_date
from .planner import PlanConfig, Planner, apply_to_learner
from .prompts import Prompts
from .review_wholes import also_answers, has_home, refine_review, with_also
from .literal import candidates as literal_candidates, with_literal_words
from .review_wording import ask_instructions_by_meaning, instruction_question, lesson_cue_count, reword_review, with_literal
from .script import Script
from .timing import Timing
from .reading import load_deck
from .scenes import available, load_scenes, unasked_levels, uncovered, unknown_levels
from .trip import load_trip
from .own import personalize


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="audiolesson", description="Generate audio-first, recall-driven language lessons.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add_user_args(parser):
        parser.add_argument("--user", "-u", default=None, help="learner name: everything lives under <root>/<user>/ and settings are remembered there")
        parser.add_argument("--root", default=os.environ.get("AUDIOLESSON_ROOT", "out"), help="root for --user directories (default: out/, or $AUDIOLESSON_ROOT)")

    g = sub.add_parser("generate", help="plan the next lesson, write script + transcript (+ audio), update the learner model")
    add_user_args(g)
    g.add_argument("--curriculum", "-c", default=None, help="curriculum .toml or directory of modules (remembered per --user)")
    g.add_argument("--known", default=None, help="learner's language when the curriculum carries several glosses (e.g. ja)")
    g.add_argument("--allow-fallback", action="store_true", help="use the primary-language text where a gloss in --known is missing")
    g.add_argument("--learner", "-l", default=None, help="learner state .json (created if missing); implied by --user")
    g.add_argument("--out", "-o", default=None, help="output directory (default: out/, or <root>/<user>/ with --user)")
    g.add_argument("--minutes", "-m", type=float, default=None, help="lesson length (default 15, remembered per --user)")
    g.add_argument("--new", type=int, default=None, help="new items to introduce this lesson, counting items (default: the learner's target of weighted new components, see README 'Pacing')")
    g.add_argument("--pace", type=int, default=None, help="set the learner's ongoing pace (new items per lesson) before planning; this lesson counts items, not components")
    g.add_argument("--auto", action="store_true", help="auto mode (persists): pace rises on its own every few lessons; `report --failed` still slows it")
    g.add_argument("--manual", action="store_true", help="back to manual mode (persists): pace rises only after `report`")
    g.add_argument("--topics", "-t", default="", help="comma-separated topics to prefer")
    g.add_argument("--level", default=None, help="learner level for pause lengths: A0 A1 A2 B1 B2 (default: from learner state)")
    g.add_argument("--seed", type=int, default=None)
    g.add_argument("--order", choices=("spread", "new-first"), default="spread",
                   help="spread (default): new items over the lesson; new-first: every new item first, then known material (a user option)")
    g.add_argument("--date", default=None, help="pretend today is YYYY-MM-DD (for scheduling/tests)")
    g.add_argument("--pause-multiplier", type=float, default=None, help="scale every answer pause (e.g. 1.3 = more time)")
    g.add_argument("--no-translate", action="store_true", help="don't narrate the meaning of partner lines in dialogues")
    g.add_argument("--profile", "-p", default=None, help="voice profile .toml (see profiles/)")
    g.add_argument("--provider", default=None, help="TTS provider: stub, espeak, edge, openai, say (overrides profile)")
    g.add_argument("--no-audio", action="store_true", help="only write the script and transcript")
    g.add_argument("--untrusted", action="store_true", help="say lines with a pair of neighbouring words no Icelandic text has too (the trust "
                   "check, on by default: curricula/<course>/trust/pairs.json, the owner 2026-11-28)")
    g.add_argument("--late-unhinted-recall", action="store_true", help="lever (#136): the closing recall of each new item gives no hint")
    g.add_argument("--trip", default=None, help="private trip profile .toml (#132): teach the can-do items (for its season) first; its contents are never written to outputs")
    g.add_argument("--cache", default=None, help="TTS cache directory (default: cache/<provider> under --out, or under --root with --user); safe to share between learners")
    g.add_argument("--no-fit", action="store_true", help="don't scale pauses to land on --minutes")
    g.add_argument("--fit-tolerance", type=float, default=None, help="seconds of slack before pauses are scaled (default 60)")
    g.add_argument("--dry-run", action="store_true", help="don't update the learner state")
    g.add_argument("--own-name", default=None, help="#428: the learner's own name in the lines they say about themselves (in place of the persona's «Yuki»); personal: not to be exported")
    g.add_argument("--own-age", type=int, default=None, help="#428: the learner's own age in the line where they give it, when the course has that age as an item")
    g.add_argument("--background", default=None,
                   help="the learner's background for the asides, e.g. ja: an aside that compares with Japan plays as written; without it, its version "
                        "with no comparison (remembered per --user)")
    g.add_argument("--instructions", choices=INSTRUCTION_MODES, default="gradual",
                   help="#429: instructions in Icelandic: gradual (one a lesson, the default), off (none; their review is withdrawn), pending (not asked yet: off until one is met)")
    g.set_defaults(func=cmd_generate)

    r = sub.add_parser("render", help="render an existing script to audio (different voices / pauses / provider)")
    r.add_argument("script")
    r.add_argument("--out", "-o", default=None, help="output .wav path (default: next to the script)")
    r.add_argument("--profile", "-p", default=None)
    r.add_argument("--provider", default=None)
    r.add_argument("--pause-multiplier", type=float, default=None)
    r.add_argument("--cache", default=None, help="TTS cache directory")
    r.add_argument("--minutes", "-m", type=float, default=None, help="fit the audio to this length (default: the script's)")
    r.add_argument("--no-fit", action="store_true")
    r.add_argument("--fit-tolerance", type=float, default=None)
    r.set_defaults(func=cmd_render)

    rp = sub.add_parser("report", help="after listening: tell the model which items you recalled, hesitated on or could not recall")
    add_user_args(rp)
    rp.add_argument("--learner", "-l", default=None)
    rp.add_argument("--lesson", type=int, default=None, help="lesson number the feedback refers to")
    rp.add_argument("--failed", default="", help="comma-separated item ids you failed to produce")
    rp.add_argument("--hesitated", default="", help="comma-separated item ids you produced, but only after hesitating")
    rp.add_argument("--recalled", default="", help="comma-separated item ids you confirmed you recalled")
    rp.add_argument("--easy", default="", help="comma-separated item ids that felt too easy")
    rp.add_argument("--gaps", default="", help="comma-separated ITEM=DAYS: days since each item was last confirmed or practised when the answer was asked (#220); counts the outcome by gap and lets a long-gap recall raise the ease")
    rp.add_argument("--sooner", default="", help="comma-separated item ids the learner does not remember: they come back sooner (due within half their interval), without an outcome being recorded")
    rp.add_argument("--hard", default="", help="comma-separated item ids the learner reports hard to retain (#326): no outcome recorded, it comes back sooner like a «sooner»; the next lessons practise them through their connections")
    rp.add_argument("--sooner-reasons", default=None, help="comma-separated reasons the learner gave for the --sooner items (say, hear, scene, remember; #444): hear owes listening support, say the slow model; without it every --sooner item is owed the slow model, as before")
    rp.add_argument("--load", choices=LOADS, default=None, help="how heavy the lesson was: light, right or heavy (does not mark the lesson reported on its own)")
    rp.add_argument("--date", default=None)
    rp.set_defaults(func=cmd_report)

    lp = sub.add_parser("load-preview", help="for each answer to the feedback form's load question, the next lesson's target of weighted new components and why, as JSON, for the Discord review")
    add_user_args(lp)
    lp.add_argument("--learner", "-l", default=None)
    lp.add_argument("--minutes", "-m", type=float, default=None, help="the next lesson's length (default 15, remembered per --user, as for generate)")
    lp.add_argument("--date", default=None, help="the day of the next lesson, when its review is answered (default: the day after the latest lesson, or today if later)")
    lp.set_defaults(func=cmd_load_preview)

    st = sub.add_parser("status", help="show learner progress and what is due")
    add_user_args(st)
    st.add_argument("--learner", "-l", default=None)
    st.add_argument("--curriculum", "-c", default=None)
    st.add_argument("--known", default=None)
    st.add_argument("--date", default=None)
    st.set_defaults(func=cmd_status)

    v = sub.add_parser("validate", help="check a curriculum file or directory, and its gloss coverage per language")
    v.add_argument("curriculum")
    v.add_argument("--known", default=None, help="report what is missing for this learner language")
    v.add_argument("--frames", action="store_true", help="list every vocab item with no frame or dialogue near its introduction")
    v.add_argument("--parts", action="store_true", help="list every item taught after a phrase that already contains it (G13)")
    v.add_argument("--frame-span", type=int, default=50, help="items between a word and its first frame before it counts as late (default 50)")
    v.add_argument("--cando", action="store_true", help="travel can-do coverage (#131): each scenario's items, when they are reached, what is missing (simulates lessons; slow)")
    v.add_argument("--lessons", type=int, default=None, help="--cando: daily lessons before departure (default: days left to the --trip profile's departure, else 84)")
    v.add_argument("--paces", default="6,8,10", help="--cando: new items per lesson to simulate, comma-separated (default 6,8,10)")
    v.add_argument("--trip", default=None, help="--cando: simulate with the trip ordering from this private profile (an empty file: the default A-then-B ordering)")
    v.set_defaults(func=cmd_validate)

    sk = sub.add_parser("scene-check", help="the scene check's sheet (docs/SCENE-REVIEW.md): each pattern sentence with no verdict, as [scenes.<pattern>] TOML to fill in")
    sk.add_argument("curriculum")
    sk.add_argument("--pattern", action="append", default=None, help="only this pattern (repeatable)")
    sk.add_argument("--learner", dest="met_learner", default=None, help="only the patterns and fills this learner has met: what the lessons generate now")
    sk.add_argument("--judged", action="store_true", help="the fills with a verdict too")
    sk.set_defaults(func=cmd_scene_check)

    r = sub.add_parser("reading", help="the reading deck (#133) as JSON, for the Discord review")
    r.add_argument("curriculum")
    r.add_argument("--trip", default=None, help="private trip profile: add a card for each of its places (not stored anywhere)")
    r.set_defaults(func=cmd_reading)

    sc = sub.add_parser("scenes", help="the scenario cards (#129) the learner can take, as JSON, for the Discord review")
    sc.add_argument("curriculum")
    sc.add_argument("--learner", dest="learner_file", default=None, help="learner.json: only cards whose items the learner has met (none met if the file is missing)")
    sc.add_argument("--trip", default=None, help="private trip profile: its season decides the seasonal cards")
    sc.set_defaults(func=cmd_scenes)

    lc = sub.add_parser("listen-cards", help="#672: partner lines of the played theme levels in a wording the learner has not heard, each with four meanings to tap between, as JSON")
    lc.add_argument("curriculum")
    lc.add_argument("--learner", dest="learner_file", required=True, help="learner.json: the levels played and the lines heard")
    lc.add_argument("--known", default=None, help="the language of the meanings (default: the learner's)")
    lc.add_argument("--trip", default=None, help="private trip profile: its season decides the seasonal themes")
    lc.set_defaults(func=cmd_listen_cards)

    q = sub.add_parser("questions", help="the review question (prompt and answer) for single items as JSON, for the Discord review (#220)")
    q.add_argument("curriculum")
    q.add_argument("--ids", default="", help="item ids, comma-separated; unknown ids and constructions are left out")
    q.add_argument("--known", default=None)
    q.set_defaults(func=cmd_questions)

    nn = sub.add_parser("nouns", help="the nouns of the curriculum with their forms, and (--scenes) each scene's frames and the case each asks (#270)")
    nn.add_argument("curriculum")
    nn.add_argument("--known", default=None)
    nn.add_argument("--scenes", action="store_true", help="the frames of every theme level's learner turns that say a noun, with the form each noun takes. It shows what the turns' items declare, not every frame a scene uses")
    nn.add_argument("--met", default=None, help="a learner file: shows which forms of each noun it has met")
    nn.set_defaults(func=cmd_nouns)

    rf = sub.add_parser("refine-review", help="refine review questions (JSON on stdin) as plan.json's review is: each expression once, a part through its whole (#239); for the bot's queue")
    rf.add_argument("curriculum")
    rf.add_argument("-l", "--learner", default=None, help="learner file: what the learner has met decides which wholes may be asked")
    rf.add_argument("--known", default=None)
    rf.set_defaults(func=cmd_refine_review)

    ins = sub.add_parser("instructions", help="#429: the instruction phrases of a curriculum, as JSON ({\"items\": [ids]}): the bot drops their written-review cards when the learner chose --instructions off")
    ins.add_argument("curriculum")
    ins.set_defaults(func=cmd_instructions)

    vo = sub.add_parser("voices", help="list default voices a provider offers for a language")
    vo.add_argument("--provider", default="edge")
    vo.add_argument("--lang", default="fr")
    vo.set_defaults(func=cmd_voices)

    args = ap.parse_args(argv)
    try:
        _apply_user(args)
        return args.func(args) or 0
    except (CurriculumError, FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


# ----------------------------------------------------------------------------


USER_SETTINGS = ("curriculum", "known", "profile", "provider", "minutes", "level", "background")


def _user_dir(args) -> Path | None:
    user = getattr(args, "user", None)
    if not user:
        return None
    if "/" in user or user in (".", ".."):
        raise ValueError(f"--user must be a plain name, not a path: {user!r}")
    return Path(args.root) / user


def _apply_user(args) -> None:
    """Resolve --user into learner/out paths and remembered settings; validate explicit mode otherwise."""
    base = _user_dir(args)
    if base is None:
        if hasattr(args, "learner") and not args.learner:
            raise ValueError("pass --user NAME (everything under out/NAME/) or --learner FILE")
        if args.cmd == "generate" and not args.curriculum:
            raise ValueError("pass --curriculum (or --user with a curriculum remembered in its settings)")
        if hasattr(args, "minutes") and args.minutes is None and args.cmd == "generate":
            args.minutes = 15.0
        if hasattr(args, "out") and args.out is None and args.cmd == "generate":
            args.out = "out"
        return
    # --user picks the paths; --learner/--out would silently conflict with that, so refuse rather than override
    if getattr(args, "learner", None):
        raise ValueError(f"--user {args.user!r} already implies --learner {str(base / 'learner.json')!r}; pass one or the other")
    if args.cmd == "generate" and args.out:
        raise ValueError(f"--user {args.user!r} already implies --out {str(base)!r}; pass one or the other")
    base.mkdir(parents=True, exist_ok=True)
    settings_path = base / "settings.json"
    saved = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    for key in USER_SETTINGS:
        if hasattr(args, key) and getattr(args, key) is None and key in saved:
            setattr(args, key, saved[key])
    if args.cmd == "generate":
        if args.minutes is None:
            args.minutes = 15.0
        if not args.curriculum:
            raise ValueError(f"first lesson for {args.user!r}: pass --curriculum (it is remembered in {settings_path})")
        args.out = str(base)
    args.learner = str(base / "learner.json")
    args.user_settings_path = settings_path


def _profile(args):
    """The voice profile for this run: the profile, its provider replaced by ``--provider`` or the one remembered for the user
    (``load_profile`` says when a speaker's own provider stays)."""
    from .render import load_profile

    return load_profile(args.profile, args.provider)


def _learner_hint(args, extra: str = "") -> str:
    """How to point another audiolesson command at this same learner, for messages."""
    base = f"audiolesson report -u {args.user}" if getattr(args, "user", None) else f"audiolesson report -l {args.learner}"
    return base + extra


def _save_user_settings(args) -> None:
    """Remember what --curriculum/--known/--profile/--provider/--minutes/--level were used, keyed by --user.

    Feedback mode (auto/manual) and pace are not duplicated here: they already live in
    the learner state file (learner.feedback_mode, learner.pace), which is the one
    place that tracks them.
    """
    path = getattr(args, "user_settings_path", None)
    if not path:
        return
    data = {k: getattr(args, k) for k in USER_SETTINGS if getattr(args, k, None) is not None}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def _split(s: str) -> list[str]:
    return [x.strip() for x in s.split(",") if x.strip()]


def _load(path: str, known: str | None, allow_fallback: bool = False):
    cur = load_curriculum(path, known_lang=known)
    if known and cur.missing_glosses and not allow_fallback:
        sample = ", ".join(cur.missing_glosses[:8])
        raise CurriculumError(
            f"{len(cur.missing_glosses)} strings have no {known!r} gloss (e.g. {sample}); add them or pass --allow-fallback"
        )
    if known and cur.missing_glosses:
        print(f"warning: {len(cur.missing_glosses)} strings fall back to {cur.known_langs[0]!r}", file=sys.stderr)
    return cur


def cmd_generate(args) -> int:
    cur = _load(args.curriculum, args.known, args.allow_fallback)
    learner = LearnerState.load_or_create(args.learner, cur.target_lang, cur.known_lang, cur.level)
    if (was := learner.switch_known(cur)) is not None:
        print(f"  instructions in {cur.known_lang} from this lesson (were {was}): the learner's items and schedule are kept (#643)")
    cur, instructions, withdrawn = for_instructions(cur, learner, args.instructions)  # #429: the learner's choice, before the pace reads the course
    cur = for_background(cur, args.background or "")  # the asides the learner's background can follow
    level = args.level or learner.level or cur.level
    today = parse_date(args.date)
    timing = Timing(level=level, speech_ratio=dict(learner.speech_calibration)).with_overrides(global_pause_multiplier=args.pause_multiplier)
    prompts = Prompts.load(cur.known_lang)
    if args.auto:
        learner.feedback_mode = "auto"
    if args.manual:
        learner.feedback_mode = "manual"
    if args.pace is not None:
        learner.pace = args.pace
        learner.pace_changed_at = learner.lessons_completed
    new_target = None
    if args.new is not None:
        new_items, why = args.new, f"--new {args.new}"
    elif args.pace is not None:
        new_items, why = learner.suggest_pace(args.minutes, today, cur.lesson_review_ids)  # an explicit pace in items: this lesson counts items (#218 b3)
    else:
        # the target is a rate per 30 minutes, so its rules (the backlog's review slots included) run at 30 minutes: at 5, the slots
        # are about 0 and the backlog rule would lower the rate every lesson (#242)
        new_items, items_why, new_target, why = learner.plan_pace(args.minutes, today, cur.lesson_review_ids)
        why += f" (≈ {new_items} items)"
    priority: list[str] = []
    scenarios = load_cando(args.curriculum, cur) if Path(args.curriculum).is_dir() else []
    trip = load_trip(args.trip) if args.trip else None
    if trip is not None:
        if not scenarios:
            print("warning: --trip given but the curriculum has no can-do scenarios (cando/*.toml)", file=sys.stderr)
        priority = priority_items(cur, for_season(scenarios, trip.season), trip.boost)
    # #149 1b-ii: the lesson's theme exchange, from the trip profile's boosted scenarios first, else Tier A; a seasonal one only in its season
    themes = in_season(load_themes(args.curriculum, cur, scenarios), scenarios, trip.season if trip else None) if scenarios else []
    if args.own_name or args.own_age is not None:  # #428: the learner's own name and age in their own lines
        try:
            cur, themes, own = personalize(cur, themes, args.own_name, args.own_age)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        if args.own_age is not None and not own["age"]:
            print(f"warning: --own-age {args.own_age}: the course has no item for that age; the persona's age is said", file=sys.stderr)
    theme_scenarios = scenario_order(for_season(scenarios, trip.season) if trip else scenarios, trip.boost if trip else ()) if themes else []
    # the learner's target is a rate per 30 minutes; this lesson plans its share of it (the rate is what is saved)
    plan_target = None if new_target is None else lesson_target(new_target, args.minutes)
    cfg = PlanConfig(
        minutes=args.minutes,
        new_items=new_items,
        new_target=plan_target,
        topics=_split(args.topics),
        seed=args.seed,
        translate_partner=not args.no_translate,
        priority=priority,
        themes=themes,
        theme_scenarios=theme_scenarios,
        late_unhinted_recall=args.late_unhinted_recall,
        order=args.order,
        trusted=not args.untrusted,
    )
    unknown_topics = [t for t in cfg.topics if t not in cur.topics()]
    if unknown_topics:
        print(f"warning: topics not in curriculum: {unknown_topics}; available: {cur.topics()}", file=sys.stderr)

    script = Planner(cur, learner, prompts, timing, cfg, today=today).build()
    script.meta["instructions"], script.meta["withdrawn_items"] = instructions, withdrawn
    n = script.lesson_number
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / f"lesson-{n:03d}"
    script.save(f"{stem}.script.json")
    pronunciation_notes = {i.id: i.pronunciation_notes for i in cur.items if i.pronunciation_notes}
    Path(f"{stem}.transcript.md").write_text(script.transcript(pronunciation_notes), encoding="utf-8")
    Path(f"{stem}.plan.json").write_text(json.dumps(_plan(script, cur), ensure_ascii=False, indent=1), encoding="utf-8")

    s = script.summary()
    print(f"Lesson {n}: {s['duration_s']/60:.1f} min planned, {s['prompts']} spoken responses, "
          f"{int(s['active_ratio']*100)}% of the time is yours to speak")
    if s["duration_s"] < args.minutes * 60 * 0.8:
        print(f"  (shorter than {args.minutes:g} min: nothing more to review yet — normal for the first lessons)")
    print(f"  pace: {why}")
    if priority:
        # never the profile's contents: only that one is in use
        print(f"  trip ordering: {len(priority)} can-do items first")
    print(f"  new: {', '.join(script.meta['new_items']) or '(none — curriculum exhausted, review only)'}")
    if script.meta.get("new_components"):
        nc = script.meta["new_components"]
        print(f"  new components (weighted): {nc['total']:g} of a target {nc['target']:g}" + (f", {nc['forms']:g} of them forms" if nc["forms"] else ""))
    carried = len(script.meta.get("due_not_fitted", []))
    early = len(script.meta.get("reviewed_early", []))
    print(f"  reviewed: {len(script.meta['reviewed_items'])} items ({script.meta.get('due_at_start', 0)} were due"
          + (f", {early} early" if early else "")
          + (f", {carried} carried over" if carried else "") + f"), dialogues: {', '.join(script.meta['dialogues']) or '-'}"
          + (f", asides: {', '.join(script.meta['notes'])}" if script.meta.get("notes") else ""))
    print(f"  wrote {stem}.script.json, .transcript.md, .plan.json")

    if not args.no_audio:
        from .render import render_script
        from .render.renderer import save_cues

        profile = _profile(args)
        if args.no_fit:
            profile.fit = False
        if args.fit_tolerance is not None:
            profile.fit_tolerance = args.fit_tolerance
        cache_root = Path(args.root) if getattr(args, "user", None) else out
        cache = Path(args.cache) if args.cache else cache_root / "cache" / profile.provider
        cues = render_script(script, profile, f"{stem}.wav", cache_dir=cache)
        save_cues(cues, f"{stem}.cues.json")
        print(f"  audio: {cues['mp3'] or cues['wav']} ({_mmss(cues['duration_s'])}, provider {cues['provider']}"
              + (f", pauses ×{cues['fit_scale']:.2f}" if profile.fit and abs(cues['fit_scale'] - 1) > 0.005 else "") + ")")
        if abs(cues["duration_s"] - args.minutes * 60) > 60:
            print(f"  note: {abs(cues['duration_s'] - args.minutes * 60)/60:.1f} min off target — "
                  + ("not enough material yet" if cues["duration_s"] < args.minutes * 60 else "speech ran long") + "; calibration will tighten the next plan")
        if not args.dry_run:
            learner.calibrate(cues.get("calibration", {}))

    if args.dry_run:
        print("  (dry run: learner state not updated)")
    else:
        apply_to_learner(script, learner, today, presume_success=cfg.presume_success)
        learner.level = level
        learner.keep_pace(new_items if args.new is None else None, new_target)
        learner.save(args.learner)
        _save_user_settings(args)
        print(f"  learner state updated: {args.learner} (use `{_learner_hint(args, ' --failed id,id')}` after listening if some items failed)")
    return 0


def _review_cue(cur, prompts: Prompts, it) -> str:
    """The review question for a single item: its situation, else the meaning cue (with the item's context, like the lesson). The answer is the item's
    ``target``, so an item with a man's form says it expects the woman's («As a woman: …»), as the lesson does."""
    prompts = Prompts(prompts.data, prompts.lang)  # a fresh generator: an item's cue does not depend on the ones asked before it
    situation = it.situation_for(0)
    cue = with_literal(situation, it, prompts, cur) if situation else meaning_prompt(prompts, cur.known_lang, cur.target_lang, it.cue_meaning, it.context)
    return speak_as(prompts, "f" if it.target_m else None, cue)


def _review_cues(cur, prompts: Prompts, it) -> list[str]:
    """Every cue the bare item is asked with now: each situation, else the meaning cue. The bot rewords only a stored
    bare question whose prompt is none of these (it is stale), not one that is another current cue (#220)."""
    prompts = Prompts(prompts.data, prompts.lang)
    cues = [with_literal(c, it, prompts, cur) for c in (it.situations or ([it.situation] if it.situation else []))]  # #559: a situation with the answer's meaning
    cues += meaning_prompts(prompts, cur.known_lang, cur.target_lang, it.cue_meaning, it.context)  # every template, not one
    # an item with a man's form is asked with the form named: a stored cue without it is stale, and the bot rewords it
    return list(dict.fromkeys(speak_as(prompts, "f" if it.target_m else None, c) for c in cues))


SAVINGS_STAGES = ("meaning", "situation", "hinted", "cloze")  # recalls that ask the item in the form a review asks it (#220); recombine is transfer practice, not counted


def review_savings(script: Script) -> dict[str, float]:
    """#220: the lesson time a 言えた in the review would save, by item: the seconds of this lesson's same-form recalls of an item that is neither new today nor
    open (a confirmed older item need not be practised again at once). The bot builds the next lesson as a dry run before the review, ranks the older items it
    could ask by this, and asks the ones that pay first. Items asked once cost about what the check does; the ones asked twice or three times are where a check pays."""
    script.retime()
    meta = script.meta
    skip = set(meta.get("new_items", [])) | set(meta.get("embedded_items", [])) | set(meta.get("open_items", [])) | set(meta.get("open_not_fitted", []))
    out: dict[str, float] = {}
    for ex in script.exercises:
        if ex.kind == "recall" and ex.stage in SAVINGS_STAGES:
            for i in ex.item_ids[:1]:
                if i not in skip:
                    out[i] = out.get(i, 0.0) + ex.duration
    return {i: round(t, 1) for i, t in sorted(out.items(), key=lambda kv: -kv[1])}


def _case_frames(cur, ids: list[str]) -> dict:
    """#548: ``{"anchors": cur.case_anchors, "items": {id: {"target", "meaning", "like", "why"}}}`` for the items among ``ids`` whose target holds a
    form with an anchor frame (``like``, step 2) or a form its verb sets (``why``: ``Item.form_why``); {} without anchors or such items."""
    if not getattr(cur, "case_anchors", None):
        return {}
    items = {}
    for i in dict.fromkeys(ids):
        it = cur.by_id.get(i)
        if it is None or not (it.like or it.form_why):
            continue
        items[i] = {"target": it.target, "meaning": it.meaning, "like": dict(it.like)}
        if it.form_why:
            items[i]["why"] = it.form_why
    return {"anchors": cur.case_anchors, "items": items} if items else {}


def _facts(cur, it) -> dict:
    """What the course itself says of an item, for the bot's explanations to build on rather than make up (site_update_notifier: the
    LLM's notes had a word order and an idiom wrong): its literal words (#627), the line that says why its form is what it is (#548
    ``form_why``), the anchor frame each word's form is like («um bankann», ``like``), and the situation it is asked in. Only what the
    item has; {} for an item with none of them."""
    out: dict = {}
    if it.literal:
        out["literal"] = it.literal
    if it.form_why:
        out["why"] = it.form_why
    lines = {f["frame"]: f["line"] for f in (getattr(cur, "case_anchors", None) or {}).get("frames", [])}
    like = {word: lines[frame] for word, frame in (it.like or {}).items() if frame in lines}
    if like:
        out["like"] = like
    if situation := (it.situation_for(0) if it.kind != "construction" else None) or it.situation:
        out["situation"] = situation
    return out


def _plan(script: Script, cur) -> dict:
    meta = script.meta

    def describe(i: str) -> dict:
        it = cur.by_id.get(i)
        out = {"id": i, "target": it.target if it else None, "meaning": it.meaning if it else None, "kind": it.kind if it else None}
        if it is not None and (facts := _facts(cur, it)):
            out["facts"] = facts
        return out

    review = script.review_questions() + list(meta.get("bonus_review", []))
    # #199: an open item practised only through a cloze, a hint or a dialogue has no written question, so the review
    # could not check it; it gets one from its situation or meaning (a construction has no single answer: skipped)
    asked = {i for q in review for i in q.get("items", [])}
    prompts = Prompts.load(cur.known_lang)
    for i in list(meta.get("open_items", [])) + list(meta.get("open_not_fitted", [])):  # #220: every open item is asked, fitted or not
        it = cur.by_id.get(i)
        if i in asked or it is None or it.kind == "construction":
            continue
        asked.add(i)
        review.append({"items": [i], "prompt": _review_cue(cur, prompts, it), "answer": it.target, "stage": "open"})
    refined: list[dict] = []
    if "met_items" in meta:  # #239: each target expression once; a part only through the whole that holds it
        # #262: retain a part's taught line across lessons; today's teaching takes precedence.
        taught = {**(meta.get("learned_wholes") or {}), **(meta.get("wholes_taught") or {})}
        usual = cur.trust.usual if (meta.get("config") or {}).get("trusted") and cur.trust is not None else None  # #631: as the lesson judged its lines
        review, refined = refine_review(review, cur, set(meta["met_items"]), prompts, taught, usual)
    review = reword_review(review, prompts, cur.target_lang, cur)  # #312: the written review asks in its own words, not the lesson's cue
    review = with_also(cur, review)  # the other answers a question accepts, shown beside its answer
    review = with_literal_words(cur, review)  # #627: the answer's own words, where they differ from its meaning, shown with the answer
    review = ask_instructions_by_meaning(review, cur, prompts)  # #666: an instruction is asked for what it means, its Icelandic shown and played
    return {
        "lesson_number": script.lesson_number,
        "date": meta.get("date"),
        "config": meta.get("config"),
        "summary": script.summary(),
        "new_items": [describe(i) for i in meta.get("new_items", [])],
        # #548 step 2 (the owner, 2026-11-20: the «why» in text, not in the audio): the anchor frames and, for the day's new items, each form's frame
        # (``Item.like``), for the bot's card; {} when the course has none
        "case_frames": _case_frames(cur, meta.get("new_items", [])),
        "reviewed_items": [describe(i) for i in meta.get("reviewed_items", [])],
        # every item an exercise names, described once, in the order first named: a learned item asked only as a link, a partner's line or a pattern's
        # word is not in reviewed_items, and the bot's form offers what the lesson asked the learner to say (site_update_notifier#151 review)
        "exercise_items": [describe(i) for i in dict.fromkeys(i for e in script.exercises for i in e.item_ids)],
        "dialogues": meta.get("dialogues", []),
        "theme": meta.get("theme"),  # #149 1b-ii: the lesson's theme and level, and how often its exchange played
        "new_components": meta.get("new_components"),  # #218 b3: the weighted new material, forms apart, and each item's cost (None when counting items)
        "listening_asked": meta.get("listening_asked", []),  # #179: turns asked because the line can be said
        "repeated_new_sentences": meta.get("repeated_new_sentences", {}),  # #311: a pattern-linked new phrase asked as the same sentence in more than 3 exercises ({} expected)
        "shared_recalls": list(meta.get("shared_recalls", [])),  # #439: today's items whose timed recall another recall's sentence stood for
        "second_half": {k: meta.get(k, 0) for k in ("pick_out_count", "catch_unknown_count", "pick_out_echo_count", "longest_kind_run_after_target", "longest_without_scene_s", "asked_again_within_spacing")},  # #248: the listening rotation
        "listening_tried": meta.get("listening_tried", []),  # #183: turns tried on a part (bonus questions)
        "exposures": meta.get("exposures", {}),
        "slow_models_reported": list(meta.get("slow_models_reported", [])),  # #337: reported items given the slow model (apply_to_learner clears their debt)
        "hear_supports_reported": list(meta.get("hear_supports_reported", [])),  # #444: reported-hard-to-hear items given listening support
        "open_items": list(meta.get("open_items", [])),  # #199: the bot brings their questions forward and asks the waiting ones
        "open_not_fitted": list(meta.get("open_not_fitted", [])),
        # #518: each new item's dose in this lesson (light / middle / heavy), and the next-day weak rate and count of each trait the dose reads
        "doses": dict(meta.get("doses", {})),
        "trait_rates": dict(meta.get("trait_rates", {})),
        # H9 (#526): what the pace reads. ``due_at_start``: the due items this lesson could ask; ``due_by_date``: every item due by its date
        "due_at_start": meta.get("due_at_start", 0),
        "due_by_date": meta.get("due_by_date", 0),
        "due_not_fitted": list(meta.get("due_not_fitted", [])),
        # the form work played (each its label, at most one a lesson): #439 step 1b, #439 step 2, #528 steps 1 and 2
        **{k: list(meta.get(k, [])) for k in ("number_choices", "said_of_choices", "subject_choices", "noun_choices", "agreement_choices")},
        "instructions": meta.get("instructions", "gradual"),  # #429: the learner's choice, resolved (a «pending» one is gradual or off)
        "withdrawn_items": list(meta.get("withdrawn_items", [])),  # #429: items the written review no longer asks (the instruction phrases, when off)
        "review": review,
        "review_savings": review_savings(script),  # #220: seconds of same-form recall by older item: what a 言えた at the review would cut from this lesson
        "review_lesson_cues": lesson_cue_count(review, prompts),  # #312: review prompts that still carry a lesson cue (0)
        "review_refined": refined,  # #239: what was changed in the questions, and why (beside_whole, through_whole, no_home, same_answer)
        "review_candidates": script.review_candidates(),
        "exercises": [
            {"index": e.index, "kind": e.kind, "stage": e.stage, "items": e.item_ids, "label": e.label, "start_s": round(e.start, 1), "duration_s": round(e.duration, 1)}
            for e in script.exercises
        ],
    }


def cmd_render(args) -> int:
    from .render import render_script
    from .render.renderer import save_cues

    script = Script.load(args.script)
    profile = _profile(args)
    if args.pause_multiplier is not None:
        profile.pause_multiplier = args.pause_multiplier
    src = Path(args.script)
    out = Path(args.out) if args.out else src.with_name(src.name.replace(".script.json", "") + ".wav")
    cache = Path(args.cache) if args.cache else out.parent / "cache" / profile.provider
    if args.no_fit:
        profile.fit = False
    if args.fit_tolerance is not None:
        profile.fit_tolerance = args.fit_tolerance
    cues = render_script(script, profile, out, cache_dir=cache, target_seconds=args.minutes * 60 if args.minutes else None)
    save_cues(cues, out.with_suffix(".cues.json"))
    print(f"audio: {cues['mp3'] or cues['wav']} ({_mmss(cues['duration_s'])}, provider {cues['provider']}, pauses ×{cues['fit_scale']:.2f})")
    return 0


def _mmss(seconds: float) -> str:
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


def _gaps(text: str) -> dict[str, int]:
    """«a=14,b=7» → {"a": 14, "b": 7}; a malformed pair is skipped."""
    out: dict[str, int] = {}
    for pair in _split(text):
        item, _, days = pair.partition("=")
        if item and days.strip().lstrip("-").isdigit():
            out[item.strip()] = int(days)
    return out


def cmd_report(args) -> int:
    learner = LearnerState.load(args.learner)
    today = parse_date(args.date)
    changed = learner.report(
        _split(args.failed), _split(args.easy), today, args.lesson, hesitated=_split(args.hesitated), recalled=_split(args.recalled), sooner=_split(args.sooner),
        load=args.load, gaps=_gaps(args.gaps), hard=_split(args.hard), sooner_reasons=None if args.sooner_reasons is None else _split(args.sooner_reasons),
    )
    learner.save(args.learner)
    if changed["failed"]:
        print(f"marked as failed (back to an easier stage, due tomorrow, a second more to answer next time): {', '.join(changed['failed'])}")
    if changed["hesitated"]:
        print(f"marked as hesitated (back sooner, at half the interval): {', '.join(changed['hesitated'])}")
    if changed["recalled"]:
        print(f"confirmed as recalled: {', '.join(changed['recalled'])}")
    if changed["easy"]:
        print(f"marked as easy (longer interval): {', '.join(changed['easy'])}")
    if changed["sooner"]:
        print(f"coming back sooner (due within half the interval; no outcome recorded): {', '.join(changed['sooner'])}")
    if changed["hard"]:
        print(f"reported hard (back sooner, practised through their connections; no outcome recorded): {', '.join(changed['hard'])}")
    if changed["sooner_skipped"]:
        print(f"left to the next-day review (embedded or tried): {', '.join(changed['sooner_skipped'])}")
    if changed["load"]:
        print(f"lesson {changed['lesson']} load recorded: {changed['load']}")
    if changed.get("load_unknown") is not None:
        print(f"warning: lesson {changed['load_unknown']} is not in the lesson log: its load ({args.load}) was not stored", file=sys.stderr)
    if changed["unknown"]:
        print(f"warning: not in learner state: {', '.join(changed['unknown'])}", file=sys.stderr)
    if not (changed["failed"] or changed["hesitated"] or changed["recalled"] or changed["easy"] or args.sooner or args.hard or args.load):
        print(f"lesson {changed['lesson']} recorded as all good (pass --failed/--easy item ids from the lesson's .plan.json otherwise)")
    return 0


def cmd_load_preview(args) -> int:
    """CURRENT-STATUS «Now» 3: the feedback form says what a load answer will change (``LearnerState.load_preview``)."""
    learner = LearnerState.load(args.learner)
    minutes = 15.0 if args.minutes is None else args.minutes  # generate's default
    last = learner.lessons[-1].get("date") if learner.lessons else None
    today = parse_date(args.date) if args.date or not last else max(date.today(), date.fromisoformat(last) + timedelta(days=1))  # lessons are daily
    print(json.dumps({"next_lesson": learner.next_lesson_number(), "date": today.isoformat(), "minutes": minutes, "rate": learner.new_target,
                      "answers": learner.load_preview(minutes, today)}, ensure_ascii=False, indent=1))
    return 0


def cmd_status(args) -> int:
    learner = LearnerState.load(args.learner)
    today = parse_date(args.date)
    cur = load_curriculum(args.curriculum, known_lang=args.known) if args.curriculum else None
    print(f"{learner.target_lang} for {learner.known_lang} speakers, level {learner.level}, {learner.lessons_completed} lessons, {len(learner.items)} items met")
    if cur:
        unmet = [i.id for i in cur.items if i.id not in learner.items]
        print(f"curriculum {cur.name!r}: {len(cur.items) - len(unmet)}/{len(cur.items)} items introduced")
    rows = []
    for item_id, st in learner.items.items():
        rows.append((learner.review_priority(item_id, today), item_id, st))
    rows.sort(key=lambda r: -r[0])
    print(f"{'item':28} {'stage':10} {'due':10} {'ok':>3} {'dur':>3} {'fail':>4} {'ivl':>5}")
    for prio, item_id, st in rows[:40]:
        flag = "*" if prio >= 1.0 else " "
        print(f"{flag}{item_id:27} {st.stage:10} {st.due:10} {st.successes:3d} {st.durable_successes:3d} {st.failures:4d} {st.interval_days:5.1f}")
    if len(rows) > 40:
        print(f"… and {len(rows) - 40} more")
    due = sum(1 for prio, _, _ in rows if prio >= 1.0)
    print(f"{due} items due for review today ({today.isoformat()}); * = due")
    if learner.lessons:
        trend = " ".join(str(l.get("due_at_start", "?")) for l in learner.lessons[-8:])
        carried = " ".join(str(l.get("due_not_fitted", "?")) for l in learner.lessons[-8:])
        print(f"new-component target: {learner.new_target:g} weighted components per 30 min (a lesson of m minutes plans m/30 of it); pace: {learner.pace or 'default'} new items/lesson, which `--new` / `--pace`, the simulations and the coverage report count ({learner.feedback_mode} mode); due at start of last lessons: {trend}; not fitted: {carried}")
        unreported = [l["number"] for l in learner.lessons[-3:] if l["number"] not in learner.reported]
        if unreported and learner.feedback_mode != "auto":
            print(f"no feedback yet for lesson(s) {unreported}: run `{_learner_hint(args, ' [--failed ids]')}`")
    return 0


def _check_bin(cur, curriculum) -> list[str]:
    """Warnings (never failures: the BÍN check advises, #218 b2) about the variants against the cached lookups: the cache missing, a form not
    in it, or a variant and its base given to different words."""
    from .binform import cache_path, load_cache, variant_warnings

    if not Path(curriculum).is_dir():
        return []
    path = cache_path(curriculum)
    n = sum(1 for i in cur.items if i.variant_of)
    if not path.exists():
        return [f"{n} variant items are not checked against BÍN yet; run `python tools/bin_lookup.py --data SHsnid.csv.zip --variants` (writes {path})"] if n else []
    return variant_warnings(cur, load_cache(path))


def _check_trust(cur, curriculum, themes) -> list[str]:
    """Warnings about the lines whose words Icelanders are not found writing side by side (the owner, 2026-11-28; ``trust``): the table
    missing, each line with a pair or lone word no Icelandic text has, and how many lines still have one not looked up. A line of the record
    of native confirmations that the course does not say fails (#631): the yes would count for nothing, the line reworded or mistyped."""
    from .trust import confirmed_path, course_lines, load, table_path

    if not Path(curriculum).is_dir():
        return []
    hint = f"python tools/attest_pairs.py {curriculum}"
    lines = course_lines(cur, themes)
    table = load(curriculum)
    if table is None:
        return [f"{len(lines)} lines are not checked against Icelandic texts yet; run `{hint}` (writes {table_path(curriculum)})"]
    said = {text for text, _ in lines}
    unsaid = [f"«{line}» ({source})" for line, source in table.confirmed.items() if line not in said]
    if unsaid:
        raise CurriculumError(f"{confirmed_path(curriculum)} confirms lines the course does not say (correct the line as the course says it, "
                              f"or drop the entry): {'; '.join(unsaid)}")
    out, unknown = [], 0
    for text, where in lines:
        v = table.verdict(text)
        if v.status == "unusual":
            out.append(f"no Icelandic text has {', '.join(f'«{a}»' for a in v.absent)} as in «{text}» ({where})")
        elif v.status == "unknown":
            unknown += 1
    if unknown:
        out.append(f"{unknown} lines have word pairs not looked up in Icelandic texts yet; run `{hint}`")
    return out


def _toml_key(key: str) -> str:
    """A TOML key as written: bare when it is only ASCII letters, digits, ``_`` and ``-``, else quoted (ids such as «strætó»; review of #352)."""
    return key if key and all(ch.isascii() and (ch.isalnum() or ch in "_-") for ch in key) else json.dumps(key, ensure_ascii=False)


def cmd_scene_check(args) -> int:
    """The scene check's sheet: per pattern a ``[scenes.<pattern>]`` table, a line per fill with its sentence and meaning as a comment, the verdict left to write
    («"a scene in one line"» or ``false``), so the filled table goes into ``95-scenes.toml`` as it is."""
    cur = load_curriculum(args.curriculum)
    met = None
    if args.met_learner:
        learner = LearnerState.load(args.met_learner)
        met = {i for i in cur.by_id if learner.has_met(i)}
    rows = scene_sheet(cur, args.pattern, met, args.judged)
    last = None
    for c, f, target, meaning in rows:
        if c.id != last:
            print(f"\n[scenes.{_toml_key(c.id)}]  # «{c.target}» {c.meaning}")
            if c.pattern_scene:  # only with --judged: without it, a pattern with a line has nothing left to judge
                print(f"{_toml_key(PATTERN_SCENE)} = {json.dumps(c.pattern_scene, ensure_ascii=False)}  # every fill without a line of its own")
            last = c.id
        if scene_covered(c, f.id):  # the pattern's line, as a comment: pasted back, the fill stays covered; written as a verdict, it overrides
            print(f"# {_toml_key(f.id)}: the pattern's line  # «{target}» {meaning}")
            continue
        verdict = "false" if f.id in c.exclude_fills else json.dumps(c.fill_scenes[f.id], ensure_ascii=False) if f.id in c.fill_scenes else '""'
        print(f"{_toml_key(f.id)} = {verdict}  # «{target}» {meaning}")
    print(f"\n# {len(rows)} sentences", file=sys.stderr)
    return 0


def cmd_validate(args) -> int:
    cur = load_curriculum(args.curriculum, known_lang=args.known)
    kinds = {}
    for i in cur.items:
        kinds[i.kind] = kinds.get(i.kind, 0) + 1
    print(f"ok: {cur.name} ({cur.target_lang} for {cur.known_lang} speakers): {len(cur.items)} items {kinds}, {len(cur.dialogues)} dialogues, {len(cur.notes)} notes, topics {cur.topics()}")
    deck = load_deck(args.curriculum)  # the reading deck's own checks (#586: a word katakana cannot write has its hint in IPA)
    if deck:
        print(f"reading deck: {len(deck)} cards")
    others = [l for l in cur.known_langs if l != cur.known_langs[0]]
    if others:
        print(f"glosses also available for: {', '.join(others)}")
    for lang in others if not args.known else [args.known]:
        c = load_curriculum(args.curriculum, known_lang=lang)
        total = len(load_curriculum(args.curriculum, known_lang="zz").missing_glosses)  # every glossable string
        if c.missing_glosses:
            by_item: dict[str, int] = {}
            for m in c.missing_glosses:
                by_item[m.split(".")[0]] = by_item.get(m.split(".")[0], 0) + 1
            print(f"{lang}: {total - len(c.missing_glosses)}/{total} strings glossed; missing in {len(by_item)} entries, e.g. {', '.join(list(by_item)[:10])}")
        else:
            print(f"{lang}: complete ({total} strings)")
    if lit := literal_candidates(cur):  # #627: a list to author from, not a failure
        print(f"literal candidates ({len(lit)}: the meaning says words the target does not, and no literal is authored): "
              + ", ".join(f"{it.id} ({'/'.join(lack)})" for it, lack in lit[:12]) + (" …" if len(lit) > 12 else ""))
    for line in _check_bin(cur, args.curriculum):
        print(f"warning: {line}", file=sys.stderr)
    findings = dialogue_sequencing_report(cur)
    if findings:
        words: dict[str, int] = {}
        for f in findings:
            words[f["word"]] = words.get(f["word"], 0) + 1
        repeats = sorted((w for w, n in words.items() if n > 1), key=lambda w: -words[w])
        print(
            f"advisory (not a failure): {len(findings)} dialogue/word pairs where the "
            f"earliest teaching item sits >100 items past the dialogue's own requirements — a "
            f"sequencing signal, not a gate. Worst: {findings[0]['dialogue']!r} needs {findings[0]['word']!r} "
            f"from {findings[0]['item']!r} (#{findings[0]['item_order']}), {findings[0]['gap']} items past its own base."
        )
        if repeats:
            print(f"  words repeating across dialogues (candidates to introduce earlier, as reusable items): {', '.join(repeats[:10])}")
    unlinked = unlinked_instances(cur)
    if unlinked:  # #311: a phrase that is a pattern filled with an existing item is taught as a unit with its new word in one sentence only
        for phrase, pattern, slot, filler, form in unlinked:
            print(f"error: phrase {phrase!r} is an instance of {pattern!r} with {slot}={filler!r}{' (' + form + ' form)' if form else ''} but is not linked: add instance_of and instance_fill{' and instance_form' if form else ''}", file=sys.stderr)
        return 1
    cut = notes_cutting_sentences(cur)
    if cut:
        print(
            f"advisory (not a failure): {len(cut)} notes say an English sentence around more than one inline target fragment (#301): each fragment is a change of voice. "
            f"Say the sentence whole, then the examples as lines of their own. e.g. {', '.join(list(cut)[:6])}"
        )
    parts = part_before_whole_report(cur)
    if parts:
        print(
            f"advisory (not a failure): {len(parts)} items are taught after a phrase that already contains them "
            f"(G13): the learner meets the part as 'something new' after the whole. Many are chunks taught first on purpose; it is a prompt for a per-case choice, not a count to bring to zero."
            + ("" if args.parts else " --parts lists them.")
        )
        if args.parts:
            for f in parts:
                print(f"  #{f['part_order']:<4} {f['part']} is inside #{f['whole_order']} {f['whole']} ({f['gap']} items earlier)")
    frames_found = phrase_frames(cur)
    if frames_found:
        print(
            f"advisory (not a failure): {len(frames_found)} frames are said by fixed phrases that differ in one stretch (#336): a scene's line that varies in use "
            f"(a destination, an order) is better taught as a pattern with the scene's fillers than as separate phrases. Only the frames a scene actually varies need it (§9)."
        )
        for frame, ids in frames_found[:12]:
            print(f"  «{frame}»: {', '.join(ids[:6])}{' …' if len(ids) > 6 else ''}")
    unjudged = scene_sheet(cur)
    if unjudged:
        per: dict[str, int] = {}
        for c, _, _, _ in unjudged:
            per[c.id] = per.get(c.id, 0) + 1
        print(
            f"advisory (not a failure): {len(unjudged)} sentences of {len(per)} patterns have no scene verdict (owner, 2026-10-16): they are generated, but nobody has "
            f"checked that a learner can picture someone saying them. `audiolesson scene-check` prints the sheet (docs/SCENE-REVIEW.md); the verdicts go to [scenes.<pattern>]."
        )
    from .sounds import LONG_WORD_SYLLABLES, hard_sounds, unsplit_long_words

    unsplit = [i.id for i in cur.items if hard_sounds(i) and not i.syllables]
    if (vague := pronoun_cues(cur)):
        print(f"advisory (not a failure): {len(vague)} situations say «it» for a thing their answer names (lesson 51): name it in the instruction: "
              + "; ".join(f"{i} ({', '.join(w)})" for i, _, w in vague[:10]))
    if unsplit:
        print(f"advisory (not a failure): {len(unsplit)} hard-to-say words have no authored `syllables` (#212); they get a slow whole-word model only: {', '.join(unsplit[:10])}")
    long_words = unsplit_long_words(cur)
    if long_words:
        words = list(dict.fromkeys(w for _, w in long_words))
        print(f"advisory (not a failure): {len(words)} words of {LONG_WORD_SYLLABLES} syllables or more, inside items of two words or more, have no authored "
              f"`word_syllables` (#439 step 4); reported hard, they are said whole: {', '.join(words[:12])}")
    homeless = [i.id for i in cur.items if i.kind == "vocab" and not has_home(cur, i)]
    if homeless:
        print(
            f"advisory (not a failure): {len(homeless)} vocab items have no home: no construction slot takes their tags, no construction lists them as a "
            f"prerequisite and no phrase holds their words, so the review can't ask them in a sentence (#215, #239): {', '.join(homeless)}"
        )
    frames = frame_gap_report(cur, args.frame_span)
    if frames["late"] or frames["none"]:
        vocab = sum(1 for i in cur.items if i.kind == "vocab")
        print(
            f"advisory (not a failure): of {vocab} vocab items, {len(frames['none'])} are never used in a frame "
            f"or dialogue, and {len(frames['late'])} wait more than {args.frame_span} items for their first one "
            f"— drilled as bare words until then (#80)."
            + ("" if args.frames else " --frames lists them.")
        )
        if args.frames:
            for f in frames["late"]:
                print(f"  late  #{f['order']:<4} {f['item']}: first {f['context']} (#{f['context_order']}, {f['gap']} items later)")
            for f in frames["none"]:
                print(f"  none  #{f['order']:<4} {f['item']}")
    scenarios = load_cando(args.curriculum, cur) if Path(args.curriculum).is_dir() else []
    if scenarios and not args.cando:
        print(f"{len(scenarios)} travel can-do scenarios (#131); --cando reports their coverage")
    scenes = load_scenes(args.curriculum, cur, scenarios) if scenarios else []
    if scenes:
        missing = uncovered(scenes, scenarios, "A")
        if missing:
            raise CurriculumError(f"Tier A scenarios without a scenario card (#129): {missing}")
        print(f"{len(scenes)} scenario cards (#129); every Tier A scenario has one")
    themes = load_themes(args.curriculum, cur, scenarios) if scenarios else []
    bad_levels = unknown_levels(scenes, themes)
    if bad_levels:
        raise CurriculumError(f"scenario cards name theme levels that do not exist (`level` is \"<theme>:<n>\", n from 1; #327): {bad_levels}")
    theme_cues = [(f"{t.id}:{n}", turn.cue) for t in themes for n, lv in enumerate(t.levels, 1) for turn in lv.turns if turn.who == "you"]
    unaddressed = ask_without_addressee(cue_texts(cur) + theme_cues)
    if unaddressed:  # lesson 44: «Ask if she's Icelandic.» reads as a question about her; «Ask her if …» is put to her
        raise CurriculumError("cues that tell the learner to ask a person with no one named after «ask» (write «Ask her if …», «Ask the receptionist if …», "
                              "or name who the question is about): " + "; ".join(f"{w}: {t!r}" for w, t in unaddressed))
    unnamed = subject_unnamed(cur, [(f"{t.id}:{n}", turn.say, turn.cue) for t in themes for n, lv in enumerate(t.levels, 1) for turn in lv.turns
                                    if turn.who == "you"])
    if unnamed:  # lesson 60: «Say you'll go by bus instead.» asked for «Við förum með strætó.»; the English «you» does not tell «ég» from «við»
        raise CurriculumError("cues whose answer's subject the cue does not name (a «Við» answer names the group: «you two», «both», «the four of "
                              "you»; a «Þú» answer is said to the person: «Tell him he may.»): " + "; ".join(f"{w}: {c!r} → {a!r}" for w, a, c in unnamed))
    shared = [(lang, m, answers) for lang in dict.fromkeys(cur.known_langs or [cur.known_lang]) for m, answers in
              same_meaning_answers(load_curriculum(args.curriculum, known_lang=lang))]  # fmt: skip
    if shared:  # lesson 47: «It's raining.» cued both «Það rignir.» and «Það er rigning.»; the learner cannot tell which is asked
        raise CurriculumError("meanings that cue two different answers (make each meaning say what tells its answer apart, or drop the fill with "
                              "`exclude_fills`): " + "; ".join(f"{lang} {m!r}: {' / '.join(a)}" for lang, m, a in shared))
    if themes:
        print(f"{len(themes)} lesson themes (#149), {sum(len(t.levels) for t in themes)} levels")
        # #327: the outcome, not the items taught: how much of what the Tier A/B scenarios need a played level's learner line says
        rows = scenario_coverage(themes, scenarios)
        said = {i for _, yes, _ in rows for i in yes}
        needed = {i for _, yes, no in rows for i in yes + no}
        silent = [sid for sid, yes, no in rows if no and not yes]
        print(f"{len(said)} of {len(needed)} Tier A/B scenario items said in a theme level" + (f"; none yet: {', '.join(silent)}" if silent else ""))
        unranked = unranked_themes(themes, scenarios)
        if unranked:
            print(f"warning: {len(unranked)} themes serve a scenario outside Tier A/B and choose new material only when a trip profile boosts it (`scenario_order`), and play once the course order has brought their lines (#579): "
                  + ", ".join(f"{t.id} ({t.scenario})" for t in unranked), file=sys.stderr)
        unasked = unasked_levels(scenes, themes)
        if unasked:
            print(f"advisory (not a failure): {len(unasked)} theme levels have no scenario card asking their goal (a card's `level`, #327): {', '.join(unasked)}")
    for line in _check_trust(cur, args.curriculum, themes):
        print(f"warning: {line}", file=sys.stderr)
    if args.cando:
        if not scenarios:
            print("no can-do scenarios (<curriculum>/cando/*.toml)")
            return 0
        try:
            paces = [int(p) for p in args.paces.split(",") if p.strip()]
        except ValueError:
            raise ValueError(f"--paces must list positive numbers of new items per lesson (got {args.paces!r})") from None
        trip = load_trip(args.trip) if args.trip else None
        if args.lessons is None:
            left = trip.days_left(date.today()) if trip else None
            args.lessons = left if left is not None else 84
        check_horizon(args.lessons, paces)
        scenarios = for_season(scenarios, trip.season if trip else None)
        priority = priority_items(cur, scenarios, trip.boost) if trip else []
        if priority:
            print(f"trip ordering: {len(priority)} can-do items first")
        reach = {pace: simulate_reach(cur, args.lessons, pace, priority=priority) for pace in paces}
        print(format_coverage(coverage(cur, scenarios, reach, args.lessons), args.lessons, paces))
    return 0


def cmd_reading(args) -> int:
    places = load_trip(args.trip).places if args.trip else []
    cards = load_deck(args.curriculum, places)
    print(json.dumps([c.to_dict() for c in cards], ensure_ascii=False))
    return 0


def cmd_nouns(args) -> int:
    from .cando import load_cando
    from .nouns import noun_report, scene_report
    from .themes import load_themes

    cur = load_curriculum(args.curriculum, known_lang=args.known)
    if args.met and Path(args.met).exists():
        print("forms met: " + noun_report(cur, LearnerState.load(Path(args.met))))
    else:
        print(f"{len(cur.nouns)} nouns, " + ", ".join(f"{n}: {'+'.join(e['forms'])}" for n, e in list(cur.nouns.items())[:8]) + ", …")
    if args.scenes:
        path = Path(args.curriculum)
        scenarios = load_cando(path, cur) if path.is_dir() else []
        print(scene_report(cur, load_themes(path, cur, scenarios) if scenarios else []))
    return 0


def cmd_questions(args) -> int:
    cur = load_curriculum(args.curriculum, known_lang=args.known)
    prompts = Prompts.load(cur.known_lang)
    out = {}
    for i in _split(args.ids):
        it = cur.by_id.get(i)
        if it is not None and it.command:
            # #666: asked for what it means, the one way it is asked: ``listen`` differing from the stored one tells the bot the way changed
            q = instruction_question(it, prompts)
            out[i] = {"prompt": q["prompt"], "answer": q["answer"], "cues": [q["prompt"]], "also": [], "literal": "", "listen": q["listen"]}
        elif it is not None and it.kind != "construction":
            out[i] = {"prompt": _review_cue(cur, prompts, it), "answer": it.target, "cues": _review_cues(cur, prompts, it),
                      "also": also_answers(cur, [i], it.target)}
            out[i]["literal"] = it.literal  # #627: shown with the answer; "" drops a stored one
            out[i]["listen"] = ""  # #666: nothing to play before the answer
    print(json.dumps(out, ensure_ascii=False))
    return 0


def cmd_instructions(args) -> int:
    """#429: the items ``--instructions off`` withdraws, before any lesson is generated with it: the bot reads them at the start of
    ``/lesson``, ahead of its written review (review of site_update_notifier#224: the cards stayed until the next plan.json said so). The ids a
    rewording retired come too (``Curriculum.retired_commands``, site_update_notifier#291): their cards are still in the learners' queues."""
    cur = load_curriculum(args.curriculum)
    print(json.dumps({"items": [i.id for i in cur.items if i.command] + cur.retired_commands}))
    return 0


def cmd_refine_review(args) -> int:
    """stdin: ``{"review": [{"items", "prompt", "answer", ...}], "met": [ids]}`` (``met`` optional, added to what the learner file says the learner has met);
    stdout: ``{"review": [...], "refined": [{"items", "kind", ...}]}`` (``review_wholes.refine_review``, the same rules as ``plan.json`` ``review``)."""
    cur = load_curriculum(args.curriculum, known_lang=args.known)
    data = json.load(sys.stdin)
    met = set(data.get("met") or [])
    taught = {}
    if args.learner and Path(args.learner).exists():
        learner = LearnerState.load(Path(args.learner))
        met |= {it.id for it in cur.items if learner.has_met(it.id)}
        taught = whole_meaning.localized(cur, learner.learned_wholes, stored_lang=learner.known_lang)  # #643: in the review's language
    prompts = Prompts.load(cur.known_lang)
    usual = cur.trust.usual if cur.trust is not None else None  # #631: the trust check, on as ``generate`` has it by default
    review, refined = refine_review(reword_review(list(data.get("review") or []), prompts, cur.target_lang, cur), cur, met, prompts, taught, usual)  # #312: the queue's old questions lose their lesson cues too
    review = ask_instructions_by_meaning(with_literal_words(cur, with_also(cur, review)), cur, prompts)  # #666: as plan.json asks an instruction
    print(json.dumps({"review": review, "refined": refined}, ensure_ascii=False))
    return 0


def cmd_scenes(args) -> int:
    cur = load_curriculum(args.curriculum)
    scenarios = load_cando(args.curriculum, cur)
    season = load_trip(args.trip).season if args.trip else None
    met = None
    if args.learner_file:  # not "learner": the --user wrapper would demand one
        path = Path(args.learner_file)
        learner = LearnerState.load(path) if path.exists() else None
        met = {it.id for it in cur.items if learner is not None and learner.has_met(it.id)}
    by_id = {s.id: s for s in scenarios}
    cards = available(load_scenes(args.curriculum, cur, scenarios), for_season(scenarios, season), season, met)
    out = [
        {**c.to_dict(), "tier": by_id[c.scenario].tier, "title": by_id[c.scenario].title, "title_ja": by_id[c.scenario].title_ja}
        for c in cards
    ]
    print(json.dumps(out, ensure_ascii=False))
    return 0


def cmd_listen_cards(args) -> int:
    from .listen_cards import listen_cards

    path = Path(args.learner_file)
    learner = LearnerState.load(path) if path.exists() else None
    known = args.known or (learner.known_lang if learner is not None else "en")
    cur = load_curriculum(args.curriculum, known_lang=known)
    scenarios = load_cando(args.curriculum, cur)
    if learner is None or not scenarios:
        print("[]")
        return 0
    season = load_trip(args.trip).season if args.trip else None
    themes = in_season(load_themes(args.curriculum, cur, scenarios), scenarios, season)
    usual = cur.trust.usual if cur.trust is not None else None  # #631: the trust check, on as ``generate`` has it by default
    print(json.dumps(listen_cards(themes, cur, learner, known, usual), ensure_ascii=False))
    return 0


def cmd_voices(args) -> int:
    from .render.tts import get_provider

    p = get_provider(args.provider)
    problem = p.check()
    if problem:
        print(f"note: {problem}", file=sys.stderr)
    voices = p.default_voices(args.lang)
    print("\n".join(voices) if voices else f"(no defaults for {args.lang!r} — set voices in a profile)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
