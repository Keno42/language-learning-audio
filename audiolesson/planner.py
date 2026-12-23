"""Lesson planner: decides what to practise, in what order, at which stage.

Principles it enforces (see README "How a lesson is built"):
- a few new items, each reactivated at expanding times within the lesson
- reviews of older material interleaved between them
- generative recombination and dialogues once enough is known
- a closing block that ends on successful recall of today's material, in the scene's order (#327)
"""

from __future__ import annotations

import dataclasses
import heapq
import math
import random
import re
from collections import Counter, deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from functools import partial
from datetime import date, timedelta
from itertools import groupby

from . import whole_meaning
from .claims import unkept_claims
from .content import GENDERS, SUBJECTS, Curriculum, Dialogue, Item
from .exercises import NOUN_CASES, Builder, NoAllowedSentence, _norm_utterance, cue_is_answer
from .sounds import hard_sounds, hard_words_of
from .learner import REPORTED_HARD_DAYS, ItemState, LearnerState
from .lines import familiarity
from .numbers import choice_lines, form_genders, noun_gender, number_in, number_words, pick_choice, plain_number, value_of
from .review_wholes import whole_for
from .listening_tasks import REPAIR_ITEM, ListeningTask, SecondHalfRotation, append_task, catch_unknown, introduce_by_catch, key_of, partner_pick_out
from .prompts import Prompts
from .script import Script, Segment
from .stages import ladder_for, next_stage, stage_index
from .themes import level_dialogue, pick_variants, written_value_lines
from . import wholes
from .text import WORD, words as _words
from .timing import Timing
from .transitions import LISTENING_TASK_KINDS, OPENING_SAID, SCENE_UNIT_KINDS, WAY_BACK, WAYS_BACK_SAID, close_tasks


@dataclass
class PlanConfig:
    minutes: float = 15.0
    new_items: int | None = None  # default derived from minutes
    # #218 b3: the lesson's target of weighted new components (None: count items, as the simulations and ``--new`` do). New material is
    # taken while the lesson's running total is below it; the last item may go over. The new-item ceiling and the time check stay.
    new_target: float | None = None
    item_ceiling: int | None = None  # the cap on new items that cost something; None: about one per 3 minutes (``new_items_ceiling``)
    form_weight: float = 0.5  # w: what a close variant (a new form of a known word) costs; fitted later from next-day failures
    topics: list[str] = field(default_factory=list)
    seed: int | None = None
    # Today's items come back by time, not by exercise count (lesson 13: «hálka» seven recalls
    # within two minutes of its introduction, all at the same stage): fractions of the lesson's
    # time after the introduction (about 1, 3, 8 and 15 minutes of 30), plus the closing block.
    intro_recall_times: list[float] = field(default_factory=lambda: [1 / 30, 1 / 10, 4 / 15, 1 / 2])
    plain_recall_time: float = 4 / 15  # #439 step 1a: a plain number's one timed recall, at the third rung's time
    # #429 (the long run): the lessons a learner has completed before the instructions in Icelandic are taught; until then every instruction is
    # in their own language, the first steps being hard enough
    commands_from: int = 10
    # #518 (owner, 2026-11-12: «reduce the first lesson's practice for every item, and raise it by feedback for the kinds that need more»): a new
    # item's dose in the lesson that teaches it. Intro: its introduction only, then heard in every exercise that says it (an instruction, #666).
    # Light: one timed recall (a plain number, a phrase made of known words). Middle,
    # the default: the timed recalls of ``intro_recall_times``, the hinted one given to the due reviews when they cannot fit
    # (``starved_skip_rung``), which is most lessons at the pace the reviews set (#530). Heavy: every recall, whatever the reviews, for an item
    # with a trait whose new items the next-day review found weak at more than ``dose_heavy_rate`` (a failure 1, a hesitation ½) over the
    # latest ``dose_window`` new items, the trait having ``dose_min_samples`` of them or more. H9 aims at 80-85% next-day success
    dose_window: int = 120
    dose_min_samples: int = 8
    dose_heavy_rate: float = 0.2
    # #528 step 1: the share of the lesson's time after which the day's subject choice plays, whatever else is waiting. It is the long run's
    # work, so it is scheduled: as a spare-time turn it played in two lessons of four on the replay, and in none of a lesson that is full
    subject_choice_at: float = 0.45
    # #548 step 1 (lesson 58: «no practice nearby uses another case of the same word»): the noun choice is scheduled too. As a today's-items turn
    # the number choice left, it played in neither lesson 57 nor 58, with four nouns ready
    noun_choice_at: float = 0.6
    # and the number choice, which plays in a today's-items turn whenever one comes, is played by the main loop past this share when no such turn
    # has (on the replay of lesson 58 the scheduled noun choice took the turn that had held it)
    number_choice_by: float = 0.75
    starved_skip_rung: int | None = 1  # #439: the rung a new item gives up when the due reviews cannot fit (an index into intro_recall_times); None keeps all
    # A short item (``short_item_words`` words or fewer) is said alone at most this often in a
    # lesson, the introduction and the closing recall included (§9 "Repetition"); the rest of
    # its practice is inside sentences, a different one where possible.
    max_bare_uses: int = 3
    short_item_words: int = 2
    # A fixed sentence is said this often in a lesson, the repeat after the model included, before the planner prefers
    # another sentence that holds the item (§9 "Repetition": a sentence five times or more is fine, ten identical ones is
    # the "repetitive" of lesson 13, #192). Not a hard cap: with no other sentence the practice stays, since dropping it
    # leaves the lesson idle and lapses the caps (the shortage of generative supply, G15). Lapses with the bare cap.
    hard_cap_short_max: float = 180.0  # seconds: a lesson the hard cap leaves this short ends there rather than lapse the bare cap
    max_sentence_hard: int = 9  # past this many identical utterances of a fixed line the practice is dropped when no other sentence holds it (#192)
    max_sentence_utterances: int = 6
    # Spare time is more to hear, never a close variant as filler (#218 b1): after the listening dialogues, up to this many
    # heard-only plays of a theme level already played (partner lines in variants, the cues kept).
    scene_unit_interval: float = 240.0  # #273: seconds of single exercises after which a scene unit (a pick-out, a catch task, a scene heard again) comes, before or after the target
    spacing_report: float = 60.0  # #273: the daily read counts an item asked again less than this many seconds after it was last asked
    heard_theme_plays: int = 4  # spare time is more to hear: the lesson's own theme level first, then others (#218 b1, #238)
    # #327 (the owner, before the trip: «more new scenes; the old ones have been played too often»): when the lesson plays a new level of its
    # theme, its first spare-time scene is the next ready level of another theme, played for the first time, before any level is heard again
    second_new_level: bool = True
    # #416: in an exchange played again (a scene heard again, the lesson's own exchange's late play) a set reply the learner plainly knows
    # (every item ``Item.set_reply``: «Takk.», «Já, takk.»), and this many words at most, is said in the model voice, not asked
    # (``Planner.known_set_reply``); 0 asks every line
    set_reply_words: int = 2
    # #171 B: a construction whose every slot already has ``cheap_min_fillers`` known fillers is cheap:
    # it adds sentences at once. One takes the place of the last non-trip item of a lesson's new
    # items (``cheap_place``; a trip item is never displaced), and, when a lesson has time left, up
    # to ``max_cheap_extra`` more come in beyond the new-item limit, like the variants.
    cheap_min_fillers: int = 2
    cheap_place: bool = True
    max_cheap_extra: int = 1
    # (internal, #187) the extras a first build of this lesson took as its last resort. The lesson is built again with
    # them known, so an idle stretch takes them when it starts, not at the very end: the same extras, spread.
    planned_extras: list = field(default_factory=list)
    idle_intro_slack: float = 2.0  # spacings of idle time after the last introduction before a planned extra comes
    # #171: the negative / question forms are taught once this many constructions that have the
    # form are known, and then practised ``forms_practice`` times straight away
    forms_after_constructions: int = 2
    forms_practice: int = 2
    forms_models: int = 2  # forms modelled in one lesson, the practice right after a note included (#211)
    max_sentence_uses: int = 6  # sentences one short item may be practised in, in a lesson (about ten uses in all)
    intro_gap: int = 3  # min exercises between two introductions
    # New material is spread over the lesson (lesson 13 feedback: all nine new expressions came in
    # the first 15 of 30 minutes, the second half only repeated them): the k-th introduction waits
    # until k/N of ``intro_span`` of the lesson's time, N being the new items it expects to
    # introduce (the pace plus a later arc). When nothing else is left to do, the next one comes
    # early, as before.
    intro_span: float = 0.75
    dialogue_every: int = 7  # try a dialogue roughly every N exercises
    generated_run_max: int = 3  # generated sentences in a row before something to hear (or one of today's lines) comes between (#238)
    drill_streak_limit: int = 5  # consecutive isolated recalls before a dialogue is pulled forward
    dialogue_first_turns: int = 2  # turns played the first time; one more each later encounter
    # a dialogue already heard in full rests this many lessons before it is replayed: with
    # few dialogues eligible, the same full dialogue otherwise played in every lesson
    # (simulated lessons 7-12). One still growing a turn per encounter does not wait.
    dialogue_rest_lessons: int = 3
    # #416, lesson 53: a fixed script does not return after this many full plays, whatever its items; 0 disables. The owner, 2026-11-19 (a simple
    # dialogue played four or five times, «every time I was fed up»): one; and a script whose every line the learner can say is played whole at once
    dialogue_full_play_limit: int = 1
    max_dialogues: int | None = None  # per lesson (default: one per 10 minutes, at least 2)
    # Issue #149 step 3 (lesson 13: 23.6 of 30 minutes, the last 5 repeating today's items): with
    # nothing else left, a dialogue lacking one or two required items is played as listening
    # (its scene carries the meaning, H8). Those items are heard, not learned: never recorded,
    # never asked in the review. At most this many per lesson, each resting
    # ``listening_rest_lessons`` lessons.
    max_listening_dialogues: int = 4
    max_bonus_questions: int = 2  # #183: tried lines that go into the next review as bonus questions
    # #149 1b-ii: the scenes a lesson's theme exchange comes from (``audiolesson.themes``) and, in order, the
    # can-do scenarios to take one from (the trip profile's boosted first). No themes: no theme exchange.
    themes: list = field(default_factory=list)
    theme_scenarios: list[str] = field(default_factory=list)
    # #451 step 3: a number word a pick-out's line said rests this many lessons after: a pick-out whose line holds fewer number words heard that
    # recently, or already said in this lesson, comes first («þúsund» in four of five lessons from the clothes shop's two price turns alone)
    number_rest_lessons: int = 2
    pick_out_rested_lessons: int = 3  # #339: a pick-out turn heard in the last three lessons waits for the others (the daily read's `pick_outs_recent`)
    max_pick_outs_per_pattern: int = 1  # pick-outs one partner turn gives in a lesson, its variants and listening lines counted together (#248 review)
    pick_out_heard_window_s: float = 300.0  # #339 (lesson 40): a pick-out whose answer was said aloud this long before is answered from memory, not found
    theme_ready: float = 0.75  # a theme's level plays once the learner can say this share of its turns; the rest are heard (#240)
    theme_heard_one: int = 3  # a level with at least this many learner turns may play with one of them heard, whatever its share (#327: small talk 4, 2 of 3)
    scene_share: float = 2 / 3  # #327: the share of a call's places the day's scene may take ahead of the course order
    scene_window: int = 150  # #327: the next unmet items a scene may take its items from
    theme_match_rest: int = 2  # #327: a level whose scene is the topic of the day's new material comes back after this many lessons
    theme_rest_lessons: int = 3  # a level already played comes back no sooner than this many lessons later (#149 step 1)
    # #759 option 2: once no new level is left, a level chosen for its weak items rests this many lessons, so the weak items' scenes take turns
    # rather than the weakest come back at every theme's rest (lesson 88's remark, #775: one line heard again and again is boring)
    weak_level_rest: int = 6
    # #149 step 2 (H5): a semantic set is not introduced as a block: at most ``max_set_items`` new items a lesson share
    # one of these sets (numbers, colours, languages...); the others wait for another lesson, and the pool goes on. A set
    # is a tag, or several tags joined by «|» that count as one: the adjectives, whatever gender their form is (owner)
    semantic_sets: tuple[str, ...] = (
        "number", "colour", "animal", "acc_language", "weather", "nature_nom", "day", "job", "adj_neut|adj_masc|adj_fem",
    )
    max_set_items: int = 3
    # #579 step 2 (H5; the owner, 2026-11-22): similar lines apart. At most ``max_slot_fillers`` new fillers of one slot a lesson («Ég er með
    # {…}»: «höfuðverk», «hita», «flensu» …; «Þetta er {person}.»: «mamma mín», «pabbi minn» …), unless the theme's next level wants them; the
    # rest wait a lesson
    max_slot_fillers: int = 2
    # #579 (the owner, 2026-11-24): a theme no trip profile ranks (Tier C: the pharmacy, the accident) is played when the learner can say its
    # next level, as a ranked one is: the course order teaches its lines for everyone, and a level plays in the lesson that teaches its lines
    # (#365). Its rank comes after every ranked scenario; it never decides which new material comes (``theme_target``) and is not played again
    play_unranked: bool = True
    listening_missing_max: int = 2
    listening_rest_lessons: int = 6
    max_notes: int | None = None  # cultural asides per lesson (default: one per 12 minutes, at least 1)
    max_reactive_milestones: int = 2  # milestones fired after their item, per lesson; more wait for the next one
    max_streak_relief_notes: int = 2  # extra notes beyond max_notes, only to break a drill streak no dialogue can
    # every note in a lesson — milestones, asides, streak relief — together (default: one per
    # 10 minutes, at least 2). Milestones keep their own cap and are never blocked by this;
    # asides only play while it has room (lesson 8 feedback: six notes in 28 minutes)
    max_notes_total: int | None = None
    note_chance: float = 0.7  # chance to play a related note right after its item
    note_repeat_gap: int = 20  # lessons before a heard aside may play again
    note_lookahead: int = 100  # filler may use an unheard note about an item this close ahead of what's met
    # when material runs out, review what was reviewed once more (harder); 1 ends the lesson short
    max_review_passes: int = 2
    # Issue #151: an item counts as stable after this many recalls on or after a due date (a
    # recalled latest report counts as one) and ``stable_min_successes`` recalls in all, past
    # the hint stages, with no failure or hesitation in its last three lessons. Fillers (early
    # reviews, the second pass, extra touches, unanchored connect pairs, substitution frames)
    # leave stable items alone until they are due: já and hæ came back in every lesson,
    # interval unchanged, although they were reported as recalled.
    stable_successes: int = 2
    stable_min_successes: int = 8
    # Issue #151: the time stable items no longer fill goes to substitution drills: a known
    # construction with fills in a sentence not heard this lesson, at most this often each
    substitutions_per_construction: int = 3
    # Issue #151: after that, before ending the lesson short, each of today's new items may be
    # recalled once more, at most this often
    consolidations_per_item: int = 2
    # Reviews are the items that are due, plus those due within this many days. The rest wait
    # for their date: spending spare time on them made the same well-known phrases come back
    # every lesson whatever their interval (issue #94). Spare time goes to new material first.
    review_ahead_days: int = 0
    # arcs of new items a lesson may hold while reviews remain; more only once every review
    # filler is used up. The first arc takes new_items, a later one this share of it (rounded
    # up), keeping a lesson near the pace: 30 min, pace 6 → 6 + 3
    max_arcs: int = 2
    extra_arc_share: float = 0.5
    closing_share: float = 0.12  # fraction of time reserved for the final review block
    max_new_items: int | None = None  # hard cap even when there is nothing to review (default: scales with minutes)
    min_time_for_new_item: float = 180.0  # seconds of budget needed to still introduce one
    capability_window: int = 15  # a construction this close after a 3rd slot filler is pulled ahead of it
    presume_success: bool = True
    translate_partner: bool = True
    # Issue #149 (step 1a, G11): an item the learner failed stays open until a later confirmed
    # recall. Every lesson practises up to ``max_open_items`` of them: first those that failed
    # in the last lesson, then the least recently practised, so a backlog comes round. The
    # practices fall at these fractions of the lesson's time before the closing block (by time,
    # not exercise counts: five practices 3-13 exercises apart bunched in the first 8 minutes),
    # interleaved between items.
    max_open_items: int = 5
    hard_scene_lines: int = 3  # #326: at most this many theme lines (a short exchange around one of the learner's lines) for hard items in a lesson
    construction_asks_per_filling: int = 4  # #336: a pattern is asked at most this many times a lesson (asked or generated) per filling the learner can say it with (one filling: three times, not fifteen)
    catch_intro_share: float = 0.1  # #339 (the owner, 2026-10-15): about one new item in ten is a word introduced through the catch («Hvað þýðir …?») where a partner line of its scene holds only it as unknown

    def catch_intros(self) -> int:
        """The new words a lesson introduces through the catch: ``catch_intro_share`` of the new items it plans (its target, else its count)."""
        return round(self.catch_intro_share * (self.new_target if self.new_target is not None else self.resolved_new_items()))
    slow_models_per_lesson: int = 2  # #337: the slow models of reported-hard words a lesson plays
    slow_model_from: float = 0.1  # ... from this share of the lesson on (after the opening and the first introduction)
    hard_connection_turns: int = 3  # #326: an item reported hard goes through its connections (scene, other pattern, same-slot words) at its 2nd to this many practices of a lesson
    open_item_times: list[float] = field(default_factory=lambda: [0.04, 0.27, 0.48, 0.68, 0.88])
    # the trip ordering (#132): item ids introduced before the rest, in this order (their
    # prereqs included by cando.priority_items); empty keeps curriculum order
    priority: list[str] = field(default_factory=list)
    # levers (#136), off by default; turned on per deployment, by hand (docs/LEVERS.md)
    late_unhinted_recall: bool = False  # the closing recall of a new item never gives a hint
    # "new-first" (a user option, outside the design; #243): every introduction first, back to back, then known material
    order: str = "spread"
    # the owner, 2026-11-28: say only lines whose every pair of neighbouring words Icelanders are found writing (``audiolesson.trust``; a course
    # without its table, ``trust/pairs.json``, says everything). An item, a pattern's sentence, a theme level, a dialogue or a note with a pair no
    # Icelandic text has is passed over; a pair not looked up yet holds nothing back. ``generate --untrusted`` turns it off
    trusted: bool = True

    def resolved_max_new_items(self) -> int:
        """Extra new items may fill a lesson that has nothing to review (the first ones),
        but only a little beyond the pace — a short first lesson beats a 12-item dump."""
        if self.max_new_items is not None:
            return self.max_new_items
        if self.new_target is not None:
            return self.new_items_ceiling() + 2  # items that cost nothing would otherwise never stop; the target bounds the rest
        return self.resolved_new_items() + 2

    def resolved_extra_arc_items(self, capped: bool = True) -> int:
        """A later arc's size: ``extra_arc_share`` of the pace, but (``capped``) never taking
        the lesson past ``new_items_ceiling`` — a pace of 10 plus half again was 15 new items
        in 30 minutes. Uncapped only as the last resort, when nothing else is left to do."""
        size = math.ceil(self.resolved_new_items() * self.extra_arc_share)
        if capped:
            size = min(size, max(0, self.new_items_ceiling() - self.resolved_new_items()))
        return size

    def new_items_ceiling(self) -> int:
        """New items a lesson takes while it has other work: about one per 3 minutes, the top
        of the 6–10 per 30 minutes that audio courses of this kind converge on (README). Counting components (#218 b3) it is a cap on
        *load*: only items that cost something count against it (a 0-cost item adds lesson time, which the time check bounds). A tunable
        load cap: raise ``item_ceiling`` if lessons keep coming in «light» with the target reached."""
        if self.item_ceiling is not None:
            return self.item_ceiling
        return max(self.resolved_new_items(), round(self.minutes / 3))

    def resolved_new_items(self) -> int:
        if self.new_items is not None:
            return max(0, self.new_items)
        return int(max(3, min(10, round(self.minutes / 5))))


_WORD_RE = WORD
NEGATION = frozenset({"ekki", "ekkert", "aldrei", "enginn", "engin"})  # words that turn a held part into its opposite
OVERSHOOT = 1.0  # components a lesson's last pick may carry the total past its target (#218 b3)
BARE_STAGES = frozenset({"cloze", "hinted", "meaning", "situation"})  # an item said alone, not in a sentence


def semantic_set_tags(sets: tuple[str, ...]) -> list[set[str]]:
    """``PlanConfig.semantic_sets`` as tag sets: «adj_neut|adj_masc|adj_fem» is one set (#149 step 2)."""
    return [set(entry.split("|")) for entry in sets]


_END = "end"  # a step of the build loop ends the lesson here
_AGAIN = "again"  # a step changed what the lesson draws on: the loop starts its turn again, no exercise counted


@dataclass
class _BuildState:
    """#281: the lesson being built, and what the steps of ``Planner._build`` (Planner methods taking this state) change and read back, in one object."""

    bare_cap: int  # an item's bare uses a lesson; lapses to 0 when nothing else is left (step 5)
    sc: Script  # the lesson being built
    b: Builder  # the exercises' builder
    lapse_short: float | None = None  # seconds the lesson would have ended short when the bare cap lapsed (for the daily read and tests)
    lapse_at: int | None = None  # the index of the first exercise after the lapse: from there today's items are said again to fill the time
    hard_cap_held: bool = False  # the hard cap kept a recall out: the time it frees is not given back by lapsing the bare cap
    goal_said: str | None = None  # the goal as said when it was narrowed (#327, review of #448: plan.json records the goal spoken)
    delivered_at: float | None = None  # lesson time at which the new material of the target was taught
    guard_used: bool = False  # #294: the rotation started through the guard, not through the target being taught
    pre_closing_listening: int | None = None  # #421: listening tasks still to come before the closing (None: not counted yet)
    recent: deque[str] = field(default_factory=lambda: deque(maxlen=2))  # item ids of the last exercises
    recent_topics: deque[str] = field(default_factory=lambda: deque(maxlen=2))  # their first topics
    sentence_used: dict[str, set[str]] = field(default_factory=dict)  # per short item, the sentences practised this lesson

    introduced: list[Item] = field(default_factory=list)
    own_practice: dict[str, int] = field(default_factory=dict)  # #439: the exercise index of each of today's items' own last practice (its introduction, its rungs)
    first_timed: dict[str, int] = field(default_factory=dict)  # #439: each of today's items' first timed recall (its sequence number)
    first_rung: dict[str, int] = field(default_factory=dict)  # #287: part id → the sequence number of its first timed recall, which becomes a recombine where a known pattern takes the part
    doses: dict[str, str] = field(default_factory=dict)  # #518: each new item's dose (light / middle / heavy)
    intro_timeline: list[tuple[float, int, Item, str]] = field(default_factory=list)  # today's items' recalls, by time
    capped_backlog: list[tuple[float, int, Item, str]] = field(default_factory=list)  # recalls dropped for want of a sentence
    shared_recalls: list[str] = field(default_factory=list)  # #439: today's items whose timed recall another recall's sentence stood for
    since_dialogue: int = 0  # exercises since the last dialogue (``dialogue_every``)
    hard_ids: set[str] = field(default_factory=set)  # #326: the items the learner reported hard, as the lesson starts
    hard_calls: Counter = field(default_factory=Counter)  # #326: practices of a hard item so far this lesson
    hard_scene_lines: list[str] = field(default_factory=list)  # #326: the theme lines played for a hard item this lesson
    hard_scene_turns: dict[str, set[str]] = field(default_factory=dict)  # #326: per hard item, the theme turns (``theme:level:turn``) already played for it
    hard_at: dict[str, list[int]] = field(default_factory=dict)  # #326: where each connection practice of a hard item began (the index of its first exercise)
    hard_log: dict[str, list[tuple[str, str]]] = field(default_factory=dict)  # #326: per hard item, the connections it was practised through (kind, scene / pattern id)
    spacing_deferrals: Counter = field(default_factory=Counter)  # #273: how often an item's timed recall was put back for want of spacing

    # what the build's steps share, set as ``Planner._build`` starts the lesson (#281: the steps are Planner methods taking this state)
    known_at_start: set[str] = field(init=False)  # before select_new charges what is only chosen, not yet taught (#248)
    budget: float = field(init=False)
    new_queue: deque[Item] = field(init=False)
    open_today: list[str] = field(init=False)
    reviews: deque[Item] = field(init=False)
    pending: list[_Pending] = field(init=False)
    seq: int = field(init=False)
    intro_skipped: list[str] = field(init=False)  # items do_intro refused as already taught: should stay empty (the selections exclude them)
    deferred: set[str] = field(init=False)  # patterns the trust check gave no worked example: not taught this lesson, never selected again in it
    idx: int = field(init=False)
    last_intro: int = field(init=False)
    last_intro_at: float = field(init=False)  # lesson time of the last introduction
    planned_left: list[str] = field(init=False)  # extras a first build took: they come when an idle stretch starts (#187)
    drill_streak: int = field(init=False)  # consecutive isolated recalls, no dialogue/note/intro in between
    closing_reserve: float = field(init=False)
    intro_spacing: float = field(init=False)
    new_first: bool = field(init=False)
    intro_gap: int = field(init=False)
    need_for_new: float = field(init=False)  # short lessons still get something new
    reviews_used: list[str] = field(init=False)
    passes: int = field(init=False)
    early_ids: set[str] = field(init=False)  # not-due items taken as fillers (select_early_reviews)
    early_tier: int = field(init=False)  # 1: rested items taken, 2: any item taken (see select_early_reviews)
    streak_relief_notes_used: int = field(init=False)
    current_arc_id: int = field(init=False)
    arc_items: dict[int, list[Item]] = field(init=False)
    arc_target: dict[int, int] = field(init=False)
    arc_connect_attempted: set[int] = field(init=False)
    connect_pairs_used: set[frozenset[str]] = field(init=False)
    connect_item_uses: dict[str, int] = field(init=False)
    open_timeline: list[tuple[float, int, Item, str]] = field(init=False)
    refresh_timeline: list[tuple[float, int, Item]] = field(init=False)  # a known construction's light review sentences (#171)
    refresh_done: dict[str, int] = field(init=False)
    reviews_starved_skip: set[int] = field(init=False)
    introducing: list[str] = field(init=False)  # the items being introduced right now, outermost first: a part whose phrase is introduced for it is taken out of that phrase (#262)
    units_covered: list[str] = field(init=False)  # fillers of a linked phrase met inside it (#336)
    cheap_used: list[str] = field(init=False)
    caught_words: set[str] = field(init=False)  # one catch per unknown word, ever (#339), whichever line it came from
    caught_now: list[str] = field(init=False)  # the words caught in this lesson, second half or introduction (#339)
    catch_introduced: list[str] = field(init=False)  # the new words introduced through the catch (#339)
    catch_lines: set[str] = field(init=False)  # the partner lines used for that: each once a lesson
    catch_seen: Counter = field(init=False)  # new vocab items by what happened to the catch for them (#339)
    owed_slow: list[str] = field(init=False)  # #337: reported hard to say and not yet given the model of the hard word
    owed_hear: list[str] = field(init=False)  # #444: reported hard to hear and not yet given listening support
    hear_supports: list[str] = field(init=False)  # reported-hard-to-hear items given listening support in this lesson
    number_choices: list[str] = field(init=False)  # #439 step 1b: the choice exercise played this lesson (its label), at most one
    subject_played: list[tuple[Item, list[str]]] = field(init=False)  # #528 step 3: the sentence and the subjects set, for the goal and the closing
    subject_choices: list[str] = field(init=False)  # #528 step 1: a sentence said with other subjects this lesson (its label), at most one
    said_of_choices: list[str] = field(init=False)  # #439 step 2: a gendered word said of him and of her this lesson (its label), at most one
    agreement_choices: list[str] = field(init=False)  # lesson 95: a pattern's word that follows its noun's gender, set as a choice (its label), at most one
    noun_choices: list[str] = field(init=False)  # #528 step 2: a noun said in the frames of its forms this lesson (its label), at most one
    hear_settled: list[str] = field(init=False)  # ... whose slow model already played the line by ear: no second exercise (lesson 49)
    slow_done: set[str] = field(init=False)
    slow_models: list[str] = field(init=False)  # reported-hard items given the slow model of their hard word in this lesson
    models_done: int = field(init=False)  # forms modelled this lesson (#211)
    rank: dict[str, int] = field(init=False)
    substitutions: dict[str, int] = field(init=False)
    consolidations: dict[str, int] = field(init=False)
    n_open: int = field(init=False)
    theme_pick: tuple | None = field(init=False)  # #327; the first lesson keeps its rule (§9 "Themes")
    scene_cons: set[str] | None = field(init=False)  # spare-time sentences are parallels of these (#238); None: no theme, no restriction
    scene_pref: frozenset[str] = field(init=False)
    theme_marks: tuple[float, ...] = field(init=False)
    scenes: _Scenes = field(init=False)  # #281 step 2: which level a scene slot plays, and how
    rotation: SecondHalfRotation = field(init=False)
    used_listening_tasks: set[tuple[str, str, str]] = field(init=False)
    picks_by_pattern: Counter[str] = field(init=False)  # pick-outs per construction this lesson: the same two frames over and over would be a new boredom
    pick_outs_heard: list[str] = field(init=False)  # the pick-outs heard in this lesson, as the turn they come from (#339)
    pick_out_answers_heard: list[str] = field(init=False)  # and as the answer's value («…:answer=fimm») and its line («…:v:pi»): within a turn, the value heard least recently comes next, then its line (#339, lesson 37)
    turns_heard_lately: set[str] = field(init=False)  # pick-out turns whose next value was said aloud lately (#339)
    scene_units_placed: list[float] = field(init=False)  # lesson times at which step 0b'' began a scene unit (#273)
    remaining: float = field(init=False)
    gen_capped: bool = field(init=False)  # a lesson with a scene
    due: list[_Pending] = field(init=False)

    def touch(self, item: Item) -> None:
        """``item`` was just practised: the last exercises' items and topics, which the next pick steers away from."""
        self.recent.append(item.id)
        if item.topics:
            self.recent_topics.append(item.topics[0])


class _Scenes:
    """#281 step 2: the lesson's scenes, out of ``Planner._build``: its own level's two plays, its second new level (#327) and the levels
    heard again as spare time (#218 b1), with the number lines their partners say (#451 step 3d). The build loop decides when a scene
    plays; this says which level and how."""

    def __init__(self, planner: "Planner", state: _BuildState, theme_pick: tuple | None, theme_marks: tuple) -> None:
        self.p = planner
        self.state = state
        self.cfg = planner.cfg
        self.theme_pick = theme_pick
        self.theme_marks = theme_marks
        learner = planner.learner
        self.theme_replay = bool(theme_pick) and theme_pick[1] < learner.themes_done.get(theme_pick[0].id, 0)  # a level already played
        # #327: the lesson's second new level, another theme's, played once in the first spare-time scene slot (``second_new_level``)
        self.second_pick = planner.ready_level(exclude={theme_pick[0].id}) if self.cfg.second_new_level and theme_pick and not self.theme_replay else None
        self.second_played: list[str] = []
        self.second_heard: list[str] = []  # "turn:line" wordings the second level's play said with their meaning: a later replay of it says only those (#196)
        self.theme_plays = 0
        self.theme_asked: set[str] = set()  # the items the lesson's exchange asked, over its plays (#327)
        self.theme_heard: list[str] = []  # "turn:line" partner wordings the translated play spoke with their meaning (#196)
        self.theme_lines: list[str] = []  # per play, which variant of each varying partner line was spoken (#134)
        self.late_heard: list[int] = []  # the learner's turns the last play of the exchange let them hear, not say (#327: the goal must not promise them)
        self.heard_plays: list[str] = []  # "theme:level" levels already played, heard again this lesson as spare time (#218 b1)
        self.written_values = written_value_lines(self.cfg.themes or [])
        self.exchange_lines: list[str] = []  # #451 step 3d: the number lines the exchanges' partners said in this lesson (the log for the lessons after)
        self.numbers_heard: list[str] = []  # #451 step 3: the number words of the pick-out lines heard in this lesson (the log for the lessons after)

    def number_tired(self) -> Callable[[str], int]:
        """#451 step 3: how tired a line's number words are, now: each counts the times the lesson has said it so far, by any voice and in any
        exercise (the reviews' prices, the number choice, a dialogue), and one more when a scene said it in the last ``number_rest_lessons``
        (a pick-out's line, or a line of an exchange)."""
        p = self.p
        lesson_now = p.learner.next_lesson_number()
        recent = {k.removeprefix("number:") for k, at in p.learner.listening_log.items() if k.startswith("number:") and at >= lesson_now - self.cfg.number_rest_lessons}
        heard_now = Counter(w for g in self.state.sc.segments if g.type in ("speak", "answer") and g.text and g.lang == p.cur.target_lang for w in number_words(g.text))
        return lambda say: sum(heard_now[w] + (w in recent) for w in number_words(say))

    def line_tired(self) -> Callable[[str], tuple]:
        """#451 step 3d: how tired a line of an exchange is, least first: the lesson an exchange last said it (this one counts as the latest, never
        as 0), then whether it is the turn's number as written with no record (heard before the record began), then its number words. Its words
        alone would say the line with the rarest words every time."""
        words = self.number_tired()
        learner = self.p.learner
        now = learner.next_lesson_number()

        def tired(say: str) -> tuple:
            said = now if say in self.exchange_lines else learner.listening_log.get(f"exchange:{say}", 0)
            # a line with no record that says its turn's number as written was said before the record began (the level's late play): it rests
            # behind the turn's values never said, ahead of the ones on record
            return (said, not said and say in self.written_values, words(say))

        return tired

    def log_numbers(self, level, picks: dict[int, int]) -> None:
        """#451 step 3d: the number words an exchange's partner said, so they rest in the lessons after as a pick-out's do, and the lines
        themselves, for the turn's other values to come first."""
        for k, t in enumerate(level.turns):
            if t.who == "partner" and not t.repeat:
                say = t.lines()[picks.get(k, 0)].say
                self.numbers_heard.extend(number_words(say))
                if len({tuple(number_words(ln.say)) for ln in t.lines()}) > 1:
                    self.exchange_lines.append(say)

    def cut_out_picks(self, level) -> dict[int, int]:
        p = self.p
        picks = pick_variants(level, p.rng, tired=self.line_tired(), as_written_too=True, allowed=p.allowed_line) if any(
            len({tuple(number_words(ln.say)) for ln in t.lines()}) > 1 for t in level.turns if t.who == "partner"
        ) else {}  # a level with no number to vary is said as written
        self.log_numbers(level, picks)
        return picks

    def play_theme(self) -> bool:
        p, state = self.p, self.state
        theme, n, untaught = self.theme_pick
        key = f"{theme.id}:{n + 1}"
        heard = {tuple(map(int, h.split(":"))) for h in p.learner.themes_heard.get(key, [])} if self.theme_replay else None
        # #451 step 3d: a turn whose lines say different numbers takes the one whose number words have rested longest
        picks = pick_variants(theme.levels[n], p.rng, canonical=self.theme_plays > 0, heard=heard, tired=self.line_tired(), allowed=p.allowed_line)
        self.log_numbers(theme.levels[n], picks)
        if self.theme_plays == 0 and not self.theme_replay:
            self.theme_heard.extend(f"{k}:{i}" for k, i in picks.items())
        dlg = level_dialogue(theme, n, p.cur.known_lang, picks)
        self.theme_lines.append(dlg.variant)
        you = [t for t in theme.levels[n].turns if t.who == "you"]
        # a turn is heard while one of its items is untaught: never met before and not introduced earlier in this lesson
        # (#240). One taught by now (the theme's next level brings its items in, #201) is asked in this play.
        heard_now = {k for k in untaught if p.line_role(you[k].items, text=you[k].say) == "hear"}
        self.late_heard[:] = sorted(heard_now)
        # #416: the late play is the exchange again; a set reply the learner plainly knows is voiced, not asked a second time
        voiced = p.voiced_replies(you, heard_now) if self.theme_plays > 0 else set()
        p.voiced_lines.extend(f"{key}:{k + 1}" for k in sorted(voiced))
        ex = state.b.dialogue(
            state.sc, dlg, translate=self.theme_plays == 0 and not self.theme_replay, heard_turns=heard_now | voiced, voiced_turns=voiced,
            turn_items={k: t.items for k, t in enumerate(you)},
        )
        p._record(ex.item_ids, "dialogue", ex.item_ids)
        self.theme_asked.update(ex.item_ids)  # #327: what the exchange asked the learner to say, for ``new_in_scene``
        self.theme_plays += 1
        return True

    def second_pending(self) -> bool:
        return self.second_pick is not None and not self.second_played and self.theme_plays >= 1  # after the lesson's own scene is first played

    def heard_candidates(self) -> list[tuple]:
        """The levels a spare-time scene slot may play now: the lesson's second new level while it is pending (#327), else the other levels
        already played that may be heard again: not the lesson's own, nor one heard earlier in it."""
        if self.second_pending():
            return [(self.second_pick[0], self.second_pick[1])]
        p, theme_pick = self.p, self.theme_pick
        own = (theme_pick[0].id, theme_pick[1]) if theme_pick else None
        return [
            (t, n) for t in self.cfg.themes for n in range(min(p.learner.themes_done.get(t.id, 0), len(t.levels)))
            if (t.id, n) != own and f"{t.id}:{n + 1}" not in self.heard_plays and p.usual_level(t, n)  # the trust check (#631)
        ]

    def pick_heard_theme(self) -> tuple | None:
        """A theme level already played, to hear again (spare time is more to hear, #218 b1): the lesson's own scene first once both its
        plays are done, else among ``heard_candidates`` the one played or heard longest ago, at random among equals (a level never recorded
        counts as oldest). #483: a level drawn at random each lesson came back in most lessons for a learner with few levels done. No level
        is barred outright: with few levels done a rest left nothing to hear, and spare time went back to asking today's sentences again
        (#439's family test)."""
        p, theme_pick = self.p, self.theme_pick
        if len(self.heard_plays) >= self.cfg.heard_theme_plays:
            return None
        if self.second_pending():
            return self.second_pick[0], self.second_pick[1]  # #327: a new level before any level is heard again
        own = (theme_pick[0].id, theme_pick[1]) if theme_pick else None
        if own is not None and own[1] < p.learner.themes_done.get(own[0], 0) and f"{own[0]}:{own[1] + 1}" not in self.heard_plays and self.theme_plays >= len(self.theme_marks):
            return next((t, own[1]) for t in self.cfg.themes if t.id == own[0])  # the lesson's own scene first (#238), once both plays are done
        cands = self.heard_candidates()
        if not cands:
            return None
        if p.themes_exhausted():  # #759 option 2: with no new level left, spare time goes to the level saying the most weak items, rested
            now = p.learner.next_lesson_number()
            rested = [(t, n) for t, n in cands if now - p.learner.levels_last.get(f"{t.id}:{n + 1}", 0) >= p.cfg.weak_level_rest]
            cands = rested or cands
            weak = [p.level_weakness(t, n) for t, n in cands]
            if max(weak) > 0:
                cands = [c for c, w in zip(cands, weak) if w == max(weak)]
        age = [p.learner.levels_last.get(f"{t.id}:{n + 1}", -1) for t, n in cands]
        oldest = min(age)
        return p.rng.choice([c for c, a in zip(cands, age) if a == oldest])

    def play_heard_theme(self, theme, n: int) -> None:
        """A level heard again (#263): the partner is heard, the learner's lines they can say are asked (a known set reply voiced, #416), the
        others heard; the lesson's second new level, while pending, is played as a first play instead (``play_second_level``)."""
        p, state = self.p, self.state
        if self.second_pending() and (theme.id, n) == (self.second_pick[0].id, self.second_pick[1]):
            self.play_second_level(theme, n)
            return
        picks = pick_variants(theme.levels[n], p.rng, tired=self.line_tired(), as_written_too=True, allowed=p.allowed_line)  # #451 step 3d
        self.log_numbers(theme.levels[n], picks)
        dlg = level_dialogue(theme, n, p.cur.known_lang, picks)
        you = [t for t in theme.levels[n].turns if t.who == "you"]
        hear = {k for k, t in enumerate(you) if p.line_role(t.items, text=t.say) == "hear"}
        voiced = p.voiced_replies(you, hear)  # #416
        p.voiced_lines.extend(f"{theme.id}:{n + 1}:{k + 1}" for k in sorted(voiced))
        ex = state.b.dialogue(
            state.sc, dlg, translate=False, heard_play=True, heard_turns=hear | voiced, voiced_turns=voiced, turn_items={k: t.items for k, t in enumerate(you)},
        )
        p._record(ex.item_ids, "dialogue", ex.item_ids)
        self.heard_plays.append(f"{theme.id}:{n + 1}")

    def play_second_level(self, theme, n: int) -> None:
        """#327: the lesson's second new level, played once as a first play is: the partner's lines translated, the learner's lines asked, the
        ones with an item not taught yet heard (#240). It takes a spare-time scene slot and counts as played (``second_theme``)."""
        p, state = self.p, self.state
        level = theme.levels[n]
        picks = pick_variants(level, p.rng, tired=self.line_tired(), allowed=p.allowed_line)
        self.log_numbers(level, picks)
        self.second_heard.extend(f"{k}:{i}" for k, i in picks.items())
        dlg = level_dialogue(theme, n, p.cur.known_lang, picks)
        you = [t for t in level.turns if t.who == "you"]
        hear = {k for k in self.second_pick[2] if p.line_role(you[k].items, text=you[k].say) == "hear"}
        ex = state.b.dialogue(state.sc, dlg, translate=True, heard_turns=hear, turn_items={k: t.items for k, t in enumerate(you)})
        p._record(ex.item_ids, "dialogue", ex.item_ids)
        key = f"{theme.id}:{n + 1}"
        self.second_played.append(key)
        self.heard_plays.append(key)


@dataclass
class _Pending:
    due: int
    seq: int
    item: Item
    stage: str

    def __lt__(self, other: "_Pending") -> bool:
        return (self.due, self.seq) < (other.due, other.seq)



_ANSWER_FRAME = {"klukkan", "krónur", "kr"}


def catchable_lines(level) -> list:
    """The partner lines of a theme level a catch task may draw on, as (turn, variant, line): every partner line and variant, as authored. None on an
    urgent level (#599, lesson 67: asking what «fætinum» means while she lies hurt on the ice felt too leisurely; there the learner acts first).
    Both the second half's catch and a catch introduction read this, so neither can ask in an urgent scene."""
    if level.urgent:
        return []
    return [(k, v, ln) for k, turn in enumerate(level.turns) if turn.who == "partner" for v, ln in enumerate(turn.lines())]


def rest_tired(heard_in: int, now: int, rested: int) -> int:
    """#775: how tired a pick-out turn is by its rest, added to its numbers' (``number_tired``): the lessons it lacks of three times ``rested``
    since it was last heard (``heard_in``, 0 for never), counted from the lesson being built (``now``). Tired by its numbers alone, a turn with
    none was never tired and came back the lesson its rest ended: lesson 88's learner heard «Ég er frá Akureyri, en ég bý í Reykjavík.» every
    fourth lesson and was bored by it."""
    return max(0, 3 * rested - (now - heard_in)) if heard_in > 0 else 0


def pick_out_turn_order(heard_in: int, turn_tired: tuple, within: tuple, rest: tuple, now: int, rested: int) -> tuple:
    """The sort key of a pick-out turn's candidate line (#339, #451, #775): a turn heard in the last ``rested`` lessons comes after every other, in
    #339's order alone (least recently heard first); among the others the least tired first, tired by the value it would give (``turn_tired``:
    how tired, and the form of 1–4 it says) and by the lessons it lacks of three rests (``rest_tired``), then the least recently heard."""
    if heard_in > 0 and heard_in >= now - rested:
        return (1, (0, (1, 0)), heard_in, within, *rest)
    tired, need = turn_tired
    return (0, tired + rest_tired(heard_in, now, rested), heard_in, need, within, *rest)


def pick_out_answer_key(turn: str, answer: str) -> str:
    """A pick-out's answer as its value within its turn (#339, review of #417): «klukkan tíu» and «tíu», «þrjú þúsund» and «þrjú þúsund
    krónur» are one value; the listening log keys it beside the turn."""
    value = "-".join(w for w in _words(answer.lower()) if w not in _ANSWER_FRAME)
    return f"{turn}:answer={value}"

class Planner:
    def __init__(self, cur: Curriculum, learner: LearnerState, prompts: Prompts, timing: Timing, cfg: PlanConfig, today: date | None = None):
        self.cur = cur
        self.learner = learner
        # #643: each taught sentence's meaning in this lesson's language, read from its fills (worked out once for a record kept without them)
        learner.learned_wholes = whole_meaning.localized(cur, learner.learned_wholes)
        self.prompts = prompts
        self.timing = timing
        self.cfg = cfg
        self.today = today or date.today()
        seed = cfg.seed if cfg.seed is not None else learner.next_lesson_number()
        self.rng = random.Random(seed)
        prompts.rng = self.rng
        self.builder = Builder(cur, prompts, timing, learner, self.rng, translate_partner=cfg.translate_partner, said_cap=cfg.max_sentence_hard, close_conversations=True)
        self.builder.familiarity = self.reply_familiarity  # #281 finding 2: the planner decides whether a line was said before; the builder renders
        self.builder.usual = self.usual_line if self.trust_on else None  # the trust check: a pattern's sentence with a pair no text has is not made
        self.exposures: dict[str, list[str]] = {}
        self.support: dict[str, int] = {}
        self.dialogues_played: list[str] = []
        self.dialogues_whole_played: dict[str, int] = {}  # a fixed dialogue played whole this lesson -> its whole plays with it (``LearnerState.dialogues_whole``)
        self.voiced_lines: list[str] = []  # #416: learner set replies voiced, not asked, in an exchange played again: "theme:level:turn" or "dialogue:turn"
        self.dialogues_listened: list[str] = []
        self._chunk_cache: tuple[tuple, set[tuple[str, ...]]] | None = None
        # #183's tried lines, the bonus questions of the next review: since #240 nothing tries a line, so this stays empty
        # (kept so plan.json and the bot's bonus path keep their shape)
        self.listening_tried: list[dict] = []
        # #240: lines a listening scene asked for that the learner was never taught (the daily read's Now row 2: 0)
        self.listening_untaught: list[str] = []
        self.listening_asked: list[dict] = []  # #179: turns asked because the learner can say the line, not `knows()` it
        self.cheap_placed: list[str] = []  # cheap constructions given a new-item place (#171 B)
        self.day_topic: str | None = None  # #327: the topic the day's new material shares (see ``_group_by_scene``)
        self.scene_turns: list = []  # the learner's turns of the level the lesson plays (``repeats_scene``)
        self.scene_level = ""  # ``theme:level`` of the level the lesson plays: a hard item's scene line is not cut from it (lesson 53)
        # #451 step 3d: which line each varying partner turn of an exchange cut from a level says (``scene_line_of``); the build sets it to the
        # line whose number words have rested longest, and logs what it said
        self.scene_picks: Callable = lambda level: {}
        self._day_topic_chosen = False
        self.stranded_placed: list[str] = []  # frames brought forward for a known noun with no known frame (#270)
        self.embedded: list[str] = []  # parts heard inside a sentence this lesson (#149)
        self._reset_components()
        self.pattern_instances: list[str] = []  # …of them, linked phrases that came in as a sentence of their known pattern (#192)
        self.notes_played: list[str] = []
        self._in_dialogue = {i for d in cur.dialogues for i in d.required_items}
        self._notes_by_item: dict[str, list] = {}
        for n in cur.notes:
            for i in n.items:
                self._notes_by_item.setdefault(i, []).append(n)

    # ------------------------------------------------------------------ ladder

    def ladder(self, item: Item) -> list[str]:
        # #439 step 1a (the owner after lesson 49: «50を習いましたね、じゃあ50を他の文章で使ってみましょう» is not needed): a plain number is not moved to new
        # sentences; it is asked in the expression it was taught in, and heard in the scene lines it is picked out of
        recombinable = (
            item.kind in ("construction", "transform")
            or (item.kind == "vocab" and not plain_number(item, self.cur) and any(t in c.slots.values() for c in self.cur.items if c.kind == "construction" for t in item.tags))
        )
        return ladder_for(
            item.kind,
            has_situation=item.has_situation,
            in_dialogue=item.id in self._in_dialogue,
            recombinable=recombinable,
            word_count=item.word_count,
        )

    # --------------------------------------------------------------- trust (the owner, 2026-11-28)

    @property
    def trust_on(self) -> bool:
        return self.cfg.trusted and self.cur.trust is not None

    def usual_line(self, text: str) -> bool:
        """Not a line with a pair of neighbouring words (or a word alone) that no Icelandic text has (``audiolesson.trust``)."""
        return not self.trust_on or self.cur.trust.usual(text)

    def usual_item(self, it: Item) -> bool:
        """An item the trust check lets the lesson teach: its line in each voice, or a pattern's fixed words in each of its forms (the slots end a
        stretch: the sentences the fillers make are judged when ``Builder.generate`` makes them)."""
        if not self.trust_on:
            return True
        if it.slots:
            lines = [re.sub(r"\{[^}]*\}", " | ", t) for t in (it.target, it.negative, it.question) if t]
        else:
            lines = [t for t in (it.target, it.target_m) if t]
        return all(self.cur.trust.usual(t) for t in lines)

    @property
    def allowed_line(self):
        """The trust check as ``themes.pick_variants`` takes it: None when it is off."""
        return self.usual_line if self.trust_on else None

    def usual_level(self, theme, level: int) -> bool:
        """A theme level whose lines as written (the learner's, in each voice, the partner's, the lines only heard) the trust check lets the
        lesson say. A level that is not is passed over, as a level the learner skipped would be: its scene goes on at the next one. A partner's
        variant it refuses only is never picked (``pick_variants``' ``allowed``): the level plays."""
        if not self.trust_on:
            return True
        turns = theme.levels[level].turns
        return all(self.usual_line(x) for t in turns for x in (t.say, t.say_m) if x) and all(
            self.usual_line(ln.say) for t in turns for ln in t.listen_lines() if ln.say)

    def usual_dialogue(self, d: Dialogue) -> bool:
        return not self.trust_on or all(self.usual_line(x) for t in d.turns for x in (t.opener, t.partner, t.expect_text, t.expect_text_m) if x)

    def usual_note(self, note) -> bool:
        from .trust import spans

        return not self.trust_on or all(self.usual_line(x) for x in spans(note.text) + spans(note.text_plain))

    # --------------------------------------------------------------- selection

    def _prereq_met(self, c: Item, p: str, have) -> bool:
        """A prerequisite of ``c`` is met when ``have(p)``, or (#180) when it is only a filler of ``c``'s own
        slot and that slot already has ``cheap_min_fillers`` others: the pattern is usable without it
        («Viltu {inf}?» doesn't wait for one more infinitive)."""
        if have(p):
            return True
        tags = self.cur.by_id[p].tags
        return any(
            tag in tags and sum(1 for i in self.cur.items_with_tag(tag) if have(i.id)) >= self.cfg.cheap_min_fillers
            for tag in c.slots.values()
        )

    def cheap_construction(self, exclude: set[str], only: set[str] | None = None) -> Item | None:
        """The cheap construction (#171 B) that adds the most sentences: unmet, its prerequisites known
        (or introduced this lesson) and ``cheap_min_fillers`` known fillers in every slot, so it is
        usable the moment it is taught. Most known fillers first, then curriculum order. ``only``
        restricts the candidates to those ids (the trip ordering's constructions)."""
        best: tuple[int, int, Item] | None = None
        for c in self.cur.items:
            if c.kind != "construction" or not c.slots or c.id in exclude or c.id in self.learner.embedded or self.learner.has_met(c.id):
                continue
            if not self.usual_item(c):
                continue
            if only is not None and c.id not in only:
                continue
            if not all(self._prereq_met(c, p, lambda i: self.learner.knows(i) or i in self.builder.in_lesson) for p in c.prereqs):
                continue
            counts = [
                sum(1 for i in self.cur.items_with_tag(tag) if self.learner.knows(i.id) or i.id in self.builder.in_lesson)
                for tag in c.slots.values()
            ]
            if min(counts) < self.cfg.cheap_min_fillers:
                continue
            sentences = 1
            for k in counts:
                sentences *= k
            if best is None or (-sentences, c.order) < (best[0], best[1]):
                best = (-sentences, c.order, c)
        return best[2] if best else None

    def frames_of(self, part: Item) -> list[Item]:
        """The constructions a part is taught for (#149 step 2): those with slots that list it as a prerequisite
        («{thing} virkar ekki.» after «sturtan»)."""
        return [c for c in self.cur.items if c.kind == "construction" and c.slots and part.id in c.prereqs]

    def homes_of(self, part: Item) -> list[Item]:
        """The constructions a part can be said in: those that list it as a prerequisite, then those with a slot it fits (#206
        review: one admission rule for every way a part is introduced)."""
        tags = set(part.tags)
        linked = self.frames_of(part)
        tagged = [c for c in self.cur.items if c.kind == "construction" and c.slots and c not in linked and tags & set(c.slots.values())]
        return linked + tagged

    def candidate_wholes(self, part: Item) -> list[Item]:
        """The phrases whose words contain the part's, known or not, the shortest first: the sentence a part can be brought in
        with when no construction takes it («Hvað er þetta fjall?» for «fjall»). An instruction is none: it is heard, never said (#666), and is
        taught in its own slot (#429), so «með» does not come in inside «Með orðinu:»."""
        words = [w.lower() for w in _WORD_RE.findall(part.target)]
        out: list[tuple[int, Item]] = []
        for whole in self.cur.items:
            if whole.id == part.id or whole.kind != "phrase" or whole.command or whole.target_m or not words:
                continue
            ww = [w.lower() for w in _WORD_RE.findall(whole.target)]
            if len(ww) > len(words) and any(ww[k : k + len(words)] == words for k in range(len(ww) - len(words) + 1)) and not NEGATION & (set(ww) - set(words)):
                out.append((len(ww), whole))
        return [w for _, w in sorted(out, key=lambda t: (t[0], t[1].id))]

    def part_has_home(self, part: Item, introduced: set[str] | frozenset[str] = frozenset()) -> bool:
        """The one question every introduction path asks (#206 review): will this part be said in a sentence in this lesson?
        Yes when a construction that lists it is met or already in the lesson (``introduced`` is what this call has chosen),
        or a phrase that holds its words is in the lesson; a phrase the learner met long ago and the lesson does not practise
        is no home. A part with neither a frame nor a phrase has no home to wait for and counts as housed (those parts are
        a content gap, #215)."""
        frames, wholes = self.frames_of(part), self.candidate_wholes(part)
        if any(self.learner.has_met(c.id) or c.id in introduced or c.id in self.builder.in_lesson for c in frames):
            return True
        if any(w.id in introduced or w.id in self.builder.in_lesson for w in wholes):
            return True
        if not part.variant_of and any(self.learner.has_met(w.id) for w in wholes):
            return True  # a plain part is heard in a phrase it knows (the embed path); only a variant form must be said now
        return not frames and not wholes

    def stranded_frame(self, ready, chosen_ids: set[str] | frozenset[str] = frozenset()) -> Item | None:
        """A known noun whose only frame is unmet brings that frame forward (#270, admission): the noun is met but nothing the learner has holds it («sturtan» with
        «{thing} virkar ekki.» not yet taught), so the lesson's recall and the review could ask it only bare. The first such noun's frame that is ready (its other prerequisites
        known), in course order of the nouns; None when there is none. Nouns only (`Item.noun`): the rule is the noun entries'."""
        for part in self.cur.items:
            if part.kind != "vocab" or not part.noun or not self.learner.has_met(part.id) or self.learner.is_open(part.id):
                continue
            frames = self.frames_of(part)
            if not frames or any(self.learner.has_met(c.id) or c.id in chosen_ids for c in frames):
                continue
            if any(self.learner.has_met(w.id) for w in self.candidate_wholes(part)):
                continue  # a phrase it is in is known: it is asked through that
            frame = next((c for c in frames if ready(c)), None)
            if frame is not None:
                return frame
        return None

    def part_waits_for_home(self, part: Item) -> bool:
        """A part with no home in this lesson waits (rather than being given alone) when it has a frame still to come and a known
        phrase that only looks like a home («þrjá» beside a «Þrjá miða, takk.» nobody schedules): it comes with its frame. Only a
        variant form (`variant_of`) waits: waiting every part for a blocked frame starved the course (a part and its frame each
        waiting for the other, 20 lessons on the gendered-noun milestone). A part whose frame is met is embedded in a sentence
        instead; one with no frame at all, or with a plain frame still blocked, is introduced as before (#215)."""
        frames = self.frames_of(part)
        return bool(part.variant_of) and bool(frames) and not any(self.learner.has_met(c.id) for c in frames) and any(self.learner.has_met(w.id) for w in self.candidate_wholes(part))

    def theme_target(self) -> tuple | None:
        """The theme and level (0-based) new material is chosen for (#149 step 2): the lowest next level, then the boosted
        scenarios, Tier A, Tier B, file order, whether or not the learner can say it yet. Unlike ``pick_theme`` it has no
        lines coming to prefer: it decides which level's lines come. None when every level is played or no theme is ranked."""
        rank = {sid: n for n, sid in enumerate(self.cfg.theme_scenarios)}
        best = None
        for order, theme in enumerate(self.cfg.themes):
            level = self.learner.themes_done.get(theme.id, 0)
            if level >= len(theme.levels) or theme.scenario not in rank:
                continue
            key = (level, rank[theme.scenario], order)
            if best is None or key < best[0]:
                best = (key, theme, level)
        return best[1:] if best else None

    def theme_wants(self) -> list[str]:
        """The items the target theme's next level lacks, in the order of its turns, each behind the unmet
        prerequisites it needs (#149 step 2: the theme decides which items, the pace how many)."""
        target = self.theme_target()
        if target is None:
            return []
        theme, level = target
        wanted: list[str] = []

        def want(item_id: str) -> None:
            if item_id in wanted or item_id not in self.cur.by_id or self.learner.has_met(item_id) or item_id in self.learner.embedded:
                return
            for p in self.cur.by_id[item_id].prereqs:
                want(p)
            wanted.append(item_id)

        for item_id in theme.levels[level].items:
            want(item_id)
        return wanted

    # ---- #218 b3: new material is counted in weighted components ----

    @property
    def components_mode(self) -> bool:
        return self.cfg.new_target is not None

    @staticmethod
    def _fixed_text_words(item: Item) -> list[str]:
        """The words an item says: a construction's fixed text only (its slots are other items')."""
        texts = re.split(r"\{[^}]*\}", item.target) if item.kind == "construction" else [item.target]
        if item.target_m and item.kind != "construction":
            texts.append(item.target_m)
        return [w.lower() for t in texts for w in _WORD_RE.findall(t)]

    def _reset_components(self) -> None:
        self.components_total = 0.0
        self.component_by_item: dict[str, float] = {}
        self._known_words: set[str] | None = None
        self._known_patterns: list[frozenset[str]] = []
        self._start_known: tuple[set[str], list[frozenset[str]]] | None = None  # the words and patterns known when the lesson began

    def _component_base(self) -> tuple[set[str], list[frozenset[str]]]:
        """(words known, word sets of known patterns): a word is known when it appears in an item the learner has met, has heard embedded
        (also one that failed), or was charged earlier in this lesson."""
        if getattr(self, "_known_words", None) is None:
            seen = set(self.learner.items) | set(self.learner.embedded) | set(self.learner.embed_failed)
            words: set[str] = set()
            patterns: list[frozenset[str]] = []
            for i in seen:
                it = self.cur.by_id.get(i)
                if it is None:
                    continue
                ws = self._fixed_text_words(it)
                words.update(ws)
                if it.kind == "construction" and ws:
                    patterns.append(frozenset(ws))
            self._known_words, self._known_patterns = words, patterns
            self._start_known = (set(words), list(patterns))
        return self._known_words, self._known_patterns

    def component_cost(self, item: Item, known: set[str] | None = None, patterns: list[frozenset[str]] | None = None) -> float:
        """What ``item`` costs against the lesson's target when it is introduced (#218 b3, the owner's amendments of 2026-10-08/09):
        a close variant (a new form of a known word) ``form_weight``; a pattern 1, its frame's new words included, or 0 when it is made
        of known parts only (every fixed word known, and a known pattern holds them all: «klukkan {hour}» after «Klukkan er {hour}.»);
        a vocab item or chunk 1 if any of its words is new, however many; a phrase 1 for each new word; a pattern instance (#192) and
        anything made only of known words 0."""
        if known is None or patterns is None:
            known, patterns = self._component_base()
        if item.command:
            return 0.0  # #429: an instruction comes on top of the day's new material, never in its place (``next_command``)
        if item.variant_of:
            return self.cfg.form_weight
        if item.kind == "phrase" and item.instance_form:
            return self.cfg.form_weight  # #280: a form of a pattern is the same expression turned, not a new item
        if item.kind == "phrase" and self.pattern_instance_of(item) is not None:
            return 0.0
        new = list(dict.fromkeys(w for w in self._fixed_text_words(item) if w not in known))
        if item.kind == "construction":
            fixed = frozenset(self._fixed_text_words(item))
            return 0.0 if not new and any(fixed <= p for p in patterns) else 1.0
        if item.kind == "phrase":
            # a run of new words the curriculum already treats as one item counts once («taka mynd» in «Má ég taka mynd?»)
            words = self._fixed_text_words(item)
            fresh = set(new)
            cost = float(len(new))
            for chunk in self._chunk_runs():
                n = len(chunk)
                if all(w in fresh for w in chunk) and any(tuple(words[k : k + n]) == chunk for k in range(len(words) - n + 1)):
                    cost -= n - 1
                    fresh -= set(chunk)
            return cost
        return 1.0 if new else 0.0

    @staticmethod
    def item_traits(item: Item) -> list[str]:
        """What may make a new item hard to keep, read from the item alone (#518): the traits the dose's feedback loop keeps a rate for."""
        traits = []
        if item.word_count >= 5:
            traits.append("five words or more")
        if item.word_count == 1 and item.is_hard():
            traits.append("a long word")
        if item.difficulty >= 3:
            traits.append("difficulty 3 or more")
        if item.kind == "construction":
            traits.append("a pattern")
        if (item.noun and item.form and item.form != "nom") or getattr(item, "form_base", ""):
            traits.append("a noun in another form")
        return traits

    def trait_rates(self) -> dict[str, tuple[float, int]]:
        """#518's feedback loop: for each trait, (the share of its new items the next-day review found weak, how many it had), over the latest
        ``dose_window`` new items that have an outcome for the lesson that taught them. A failure counts 1, a hesitation ½, as the pace counts.
        Not an instruction (#666): it has no dose to raise, and its next-day question asks what it means, not to say it."""
        if getattr(self, "_trait_rates", None) is None:
            seen = []
            for item_id, st in self.learner.items.items():
                item = self.cur.by_id.get(item_id)
                entry = next((h for h in st.history if h.get("lesson") == st.introduced_lesson and h.get("outcome")), None)
                if item is not None and entry is not None and not item.command:
                    seen.append((st.introduced_lesson, item_id, item, {"recalled": 0.0, "hesitated": 0.5}.get(entry["outcome"], 1.0)))
            seen.sort(key=lambda t: (-t[0], t[1]))
            rates: dict[str, list[float]] = {}
            for _, _, item, weak in seen[: self.cfg.dose_window]:
                for trait in self.item_traits(item):
                    rates.setdefault(trait, []).append(weak)
            self._trait_rates = {t: (sum(v) / len(v), len(v)) for t, v in rates.items()}
        return self._trait_rates

    def dose(self, item: Item) -> str:
        """``intro``, ``light``, ``middle`` or ``heavy`` (#518): how much a new item is practised in the lesson that teaches it. The owner, 2026-11-12:
        start every item on less, and let the reviews say which kinds need more: «it cannot be judged before the lesson is taken and the review
        tried». Heavy needs evidence: a trait of the item whose new items were weak the next day at more than ``dose_heavy_rate``. An instruction
        is ``intro`` (#666, the owner's choice of 2026-12-03): the learner needs to understand it when heard, never to say it, and hears it in every
        exercise that says it; the written review asks what it means."""
        if item.command:
            return "intro"
        if plain_number(item, self.cur) or self.made_of_known_words(item):
            return "light"
        rates = self.trait_rates()
        failing = [t for t in self.item_traits(item) if t in rates and rates[t][1] >= self.cfg.dose_min_samples and rates[t][0] > self.cfg.dose_heavy_rate]
        return "heavy" if failing else "middle"

    def made_of_known_words(self, item: Item) -> bool:
        """#518, lesson 54 («the practice of two adults and two children is too thick»): a new fixed phrase every word of which the learner
        already says: each is a word of an item met before this lesson and not failing now (or embedded in an earlier one). «Tvo fullorðna og
        tvö börn, takk.» after «Tvo fullorðna, takk.» and «Ég á tvö börn.» was introduced as new, built up from its end and said nine times.
        Such a phrase is a use of what the learner has, as a plain number of known words is (#502): asked once from its meaning, once more
        after a gap, in its scene, and in the closing (a sentence keeps its late recall without a hint). Not a pattern's instance or form, which have their own paths, nor an instruction; a phrase with a
        word first met today, a part taught inside it included («aðeins» in «Aðeins eitt, takk.»), is new."""
        if item.kind != "phrase" or item.command or item.variant_of or item.instance_form or self.pattern_instance_of(item) is not None:
            return False
        if getattr(self, "_said_words", None) is None:
            had = [i for i in self.learner.items if self.learner.has_met(i) and not self.learner.is_open(i)] + list(self.learner.embedded)
            self._said_words = {w for i in had if i in self.cur.by_id for w in self._fixed_text_words(self.cur.by_id[i])}
        words = self._fixed_text_words(item)
        return bool(words) and all(w in self._said_words for w in words)

    def _chunk_runs(self) -> list[tuple[str, ...]]:
        """The word runs of the curriculum's multi-word vocab items («taka mynd»), longest first."""
        if getattr(self, "_chunks", None) is None:
            runs = {tuple(w.lower() for w in _WORD_RE.findall(i.target)) for i in self.cur.items if i.kind == "vocab"}
            self._chunks = sorted((r for r in runs if len(r) > 1), key=lambda r: -len(r))
        return self._chunks

    def _charge(self, item: Item) -> float:
        known, patterns = self._component_base()
        cost = self.component_cost(item, known, patterns)
        self.components_total += cost
        self.component_by_item[item.id] = cost
        known.update(self._fixed_text_words(item))
        if item.kind == "construction":
            patterns.append(frozenset(self._fixed_text_words(item)))
        return cost

    def _give_back_untaught(self, taught: set[str]) -> dict[str, float]:
        """#294: once nothing more can be taught, the items charged and never taught (selected, then the time ran out or a reordering left
        them) leave the lesson's total; what was given back, by item. The taught items are charged again, in their order, from what the
        learner knew when the lesson began: an item charged less because an untaught one before it held its words («Ég er» of «Ég er
        svöng.» before «Ég er þyrst.») costs what it really brought (review of #404)."""
        back = {i: c for i, c in self.component_by_item.items() if i not in taught}
        if not back:
            return back
        self._component_base()
        known, patterns = set(self._start_known[0]), list(self._start_known[1])
        by_item: dict[str, float] = {}
        for i in self.component_by_item:
            if i in back:
                continue
            item = self.cur.by_id[i]
            by_item[i] = self.component_cost(item, known, patterns)
            known.update(self._fixed_text_words(item))
            if item.kind == "construction":
                patterns.append(frozenset(self._fixed_text_words(item)))
        self.component_by_item = by_item
        self.components_total = sum(by_item.values())
        return back

    def components_meta(self) -> dict:
        """``plan.json`` ``new_components``: the weighted total, how much of it is forms, and the cost of each item."""
        forms = sum(c for i, c in self.component_by_item.items() if self.cur.by_id[i].variant_of)
        return {"total": round(self.components_total, 2), "forms": round(forms, 2), "target": self.cfg.new_target,
                "by_item": {i: c for i, c in self.component_by_item.items()}}

    def related_items(self, item: Item) -> list[Item]:
        """Items that say ``item``'s word in a sentence of their own and that the learner can say (#326): another form of the same noun
        (``lunda`` for ``lundi``, #317) and the phrases built on it (``prereqs``); not open, not the item. Course order."""
        found: list[Item] = []
        if item.noun and item.noun in self.cur.nouns:
            found += [self.cur.by_id[i] for i in self.cur.nouns[item.noun]["forms"].values() if i in self.cur.by_id and i != item.id]
        found += [c for c in self.cur.items if item.id in c.prereqs and c.kind in ("phrase", "vocab") and c.id != item.id]
        return [
            c for c in {i.id: i for i in found}.values()
            if (self.builder._available(c.id) or self.learner.has_met(c.id)) and not self.learner.is_open(c.id) and not c.variant_of and c.kind != "construction"
        ]

    def scene_line_of(self, item: Item, used: set[str], levels_played: frozenset[str] | set[str] = frozenset()) -> tuple[Dialogue, dict[int, list[str]], str, bool, dict[int, bool]] | None:
        """A line of ``item``'s scene (#326): the learner's line of a theme level that needs ``item``, with the partner's line before it and the
        reply after it, as a short exchange with the scene put first and the partner's lines translated. The line is asked or heard as ``line_role``
        decides on the turn's other items (#265: the item itself is the one practised), and a turn already used for this item is not used again.
        A partner's line inside the conversation answers the learner's line before it («Nú já! Hvar vinnur þú?» after «Ég er í vinnuferð.»), so
        that line comes first, as the lead-in (#427, lesson 40: «Oh, I see!» answered nothing), after the partner's line it answers, if any (lesson 45:
        «Já, ég hef verið hér áður.» opened the exchange with no «Hefurðu komið hingað áður?» before it): the last value maps its turn to True when it is
        asked (the learner can say it: the owner, 2026-11-25; it was voiced before, a known line heard as an example) or False when it is heard
        with its meaning. None when no theme level holds it.

        Lesson 53 («the same conversations repeat a lot, and where the speaking practice sits and where a conversation ends felt off»): no line is cut
        from a level in ``levels_played`` (``theme:level``: the level the lesson plays, whose plays are the item's scene already, and a level a line
        was cut from this lesson: the hotel desk was heard three times, the clothes shop twice). The partner's line before the lead-in opens the
        exchange only when it asks something or is the level's first line: «Æ, leiðinlegt.» opened one, a reaction to a line no one had said; the
        lead-in then opens it, with its cue. The partner's line after the learner's closes the exchange, unless it is only a question that the
        learner's next turn answers («En í kvöld?»: it answers nothing, and no one would answer it); then the learner's line does. A reply that
        ends in a question («Því miður. Viltu frekar skyr?») still closes it. And
        an exchange that stops before its level ends is a part (``Dialogue.part``): it is announced and closed as one."""
        rank = set(self.cfg.theme_scenarios)
        for theme in self.cfg.themes:
            if theme.scenario not in rank:
                continue
            for n, level in enumerate(theme.levels):
                if f"{theme.id}:{n + 1}" in levels_played:
                    continue
                for k, t in enumerate(level.turns):
                    key = f"{theme.id}:{n + 1}:{k}"
                    if t.who != "you" or item.id not in t.items or key in used:
                        continue
                    asked = self.line_role([i for i in t.items if i != item.id], text=t.say) == "ask"  # else the line is heard with its meaning (#240)
                    start = max(0, k - 1)
                    if level.turns[start].who == "you" and start != k:
                        start = k  # two learner lines in a row: the line itself opens
                    elif start >= 1 and level.turns[start].who == "partner" and level.turns[start - 1].who == "you":
                        start -= 1  # the learner's line the partner answers (#427)
                        if start >= 1 and level.turns[start - 1].who == "partner" and (start == 1 or "?" in level.turns[start - 1].say):
                            # and the partner's line that learner's line answers (lesson 45: «Já, ég hef verið hér áður.» opened with no question):
                            # a question, or the level's opening; a reaction to what came before it opens nothing (lesson 53)
                            start -= 1
                    end = k + 2
                    after = level.turns[k + 1] if k + 1 < len(level.turns) else None
                    if after is not None and after.who == "partner" and end < len(level.turns) and level.turns[end].who == "you" and all(
                        x.rstrip().endswith("?") for x in re.findall(r"[^.?!]+[.?!]", after.say)
                    ):
                        end = k + 1  # the partner's next line only asks the learner the next thing: the cut-out ends on the learner's line, not on an unanswered question
                    turns = level.turns[start:end]
                    sub = dataclasses.replace(level, turns=list(turns))  # the level's own fields kept, its scene line included (review of #458)
                    dlg = level_dialogue(dataclasses.replace(theme, levels=[sub]), 0, self.cur.known_lang, self.scene_picks(sub))
                    dlg.id = f"theme:{theme.id}:{n + 1}"  # the level the line is from, not the cut-out's own number: the label, and the scene the daily read counts
                    dlg.part = end < len(level.turns)  # the level goes on after the cut-out
                    mine = [x for x in turns if x.who == "you"]  # the learner's lines, in the cut-out's turn order
                    if len(mine) == 1:
                        return dlg, {0: list(t.items)}, key, asked, {}
                    lead = mine[0]
                    # a lead-in the learner can say is asked with its cue, as any line of the exchange is (the owner, 2026-11-25: «Hvað kostar
                    # nóttin?» led into a hard item, known and only heard); one the learner cannot say yet is heard with its cue and its meaning
                    return dlg, {0: list(lead.items), 1: list(t.items)}, key, asked, {0: self.line_role(list(lead.items), text=lead.say) == "ask"}
        return None

    def _hard_report(self, sc: Script, log: dict[str, list[tuple[str, str]]], at: dict[str, list[int]]) -> dict[str, dict]:
        """#326's daily-read row: for each item reported hard that was practised, how many times, through how many connections (a scene,
        another pattern, the same pattern with other words) and the most times one sentence of it was asked. Expected: two connections or
        more once it was practised three times, and no sentence more than three times; the others are the content gaps."""
        out: dict[str, dict] = {}
        for item_id in self.hard_items():
            asked = Counter(
                _norm_utterance(e.label.split(": ", 1)[-1]) for e in sc.exercises if item_id in e.item_ids and e.kind in ("recall", "generative")
            )
            scenes = {("scene", e.label.split(": ", 1)[-1].split(" ")[0]) for e in sc.exercises if e.kind == "dialogue" and item_id in e.item_ids}
            links = sorted(set(log.get(item_id, [])) | scenes)
            if not asked and not links:
                continue
            # the start of each connection's first exercise, read once the script is retimed: the build's running total has no switch gaps yet (#301)
            times = [round(next((e.start for e in sc.exercises[k:] if e.duration > 0), sc.total_duration), 1) for k in at.get(item_id, [])]
            out[item_id] = {"practices": sum(asked.values()), "connections": len(links), "kinds": sorted({k for k, _ in links}), "same_sentence_max": max(asked.values(), default=0), "connection_times_s": times}
        return out

    def covered_units(self, phrase: Item) -> list[Item]:
        """#336: the fillers of a linked phrase's pattern that are part of the phrase itself and not yet met («á flugvöllinn» in «Á flugvöllinn, takk.»), when the
        pattern is not available yet: they are met inside the phrase as a part is met inside its whole (#262), not introduced again out of it."""
        if phrase.kind != "phrase" or not phrase.instance_of or not phrase.instance_fill or self.pattern_instance_of(phrase) is not None:
            return []
        words = self._fixed_text_words(phrase)
        out = []
        for ref in phrase.instance_fill.values():
            f = self.cur.by_id.get(ref)
            if f is None or f.kind != "vocab" or self.learner.has_met(f.id) or f.id in self.learner.embedded or f.id in self.embedded or f.id in self.builder.in_lesson:
                continue
            fw = self._fixed_text_words(f)
            if fw and any(words[k : k + len(fw)] == fw for k in range(len(words) - len(fw) + 1)):
                out.append(f)
        return out

    def caught_seed(self, known: set[str]) -> list[str]:
        """#339: the words a learner file made before ``caught_words`` existed has been asked about. The catch takes a partner line only when exactly one of its words
        is unknown, so the words it asked are the glossed words of the lines of the levels already played that held that word as their only unknown one. Knowledge only
        grows: a line that does not qualify under what the learner knows now never did, and its glossed word was never asked (it is still to come, as ``known`` grows)."""
        out: set[str] = set()
        for t in self.cfg.themes:
            for n in range(min(self.learner.themes_done.get(t.id, 0), len(t.levels))):
                for turn in t.levels[n].turns:
                    if turn.who != "partner":
                        continue
                    for ln in turn.lines():
                        glossed = {w.lower() for w in (ln.word_glosses or {})}
                        unknown = [w.lower() for w in WORD.findall(ln.say) if w.lower() not in known]
                        if len(unknown) == 1 and unknown[0] in glossed:
                            out.add(unknown[0])
        return sorted(out)

    def catch_intro_task(self, item: Item, known: set[str], used_lines: set[str], caught: set[str] | None = None) -> ListeningTask | None:
        """#339: a new one-word item that a partner line of a scene holds as its only unknown word, so that the word can be introduced through the catch
        («Hvað þýðir …?»). The meaning is the item's own (no per-line gloss). None when the repair phrase cannot be said, the word was caught before (``caught``:
        the learner's and this lesson's), the item is not a single word, or no line qualifies. The word's own scene first (a theme or a dialogue that shares a
        topic with the item), then the others; within each, themes in file order, levels in order, the lines as authored."""
        words = self._fixed_text_words(item)
        caught = self.learner.caught_words if caught is None else caught
        repair = self.cur.by_id.get(REPAIR_ITEM)
        if len(words) != 1 or repair is None or not self.can_say_item(repair.id) or words[0] in caught or words[0] in self.learner.caught_words:
            return None
        word = words[0]
        lang = self.cur.known_lang.split("-")[0].lower()
        meaning = item.spoken_meaning or item.meaning
        rank = set(self.cfg.theme_scenarios)
        topics = set(item.topics)
        found: list[tuple[bool, ListeningTask]] = []

        def consider(say: str, line_meaning: str, source: str, scene: str, speaker: str, scene_topics: list[str]) -> None:
            task = catch_unknown(
                say, {word: {lang: meaning}}, known - {word}, self.cur.known_lang, repair, repair_known=True,
                source=source, scene=scene, speaker=speaker, line_meaning=line_meaning,
            )
            if task is not None and task.answer.lower() == word:
                found.append((bool(topics & set(scene_topics)), task))

        for t in self.cfg.themes:
            if t.scenario not in rank:
                continue
            for n, level in enumerate(t.levels):
                scene = level_dialogue(t, n, self.cur.known_lang).setting
                for k, v, ln in catchable_lines(level):
                    if ln.say not in used_lines:
                        consider(ln.say, ln.meaning_ja if lang == "ja" and ln.meaning_ja else ln.meaning, f"theme:{t.id}:{n + 1}:{k}:{v}", scene, level.partner_speaker, t.topics)
        for d in self.cur.dialogues:  # an authored dialogue's partner lines have meanings too (the opener and the reply)
            for k, turn in enumerate(d.turns):
                for kind, say, said_meaning in (("o", turn.opener, turn.opener_meaning), ("p", turn.partner, turn.partner_meaning)):
                    if say and said_meaning and say not in used_lines:
                        consider(say, said_meaning, f"dialogue:{d.id}:{k}:{kind}", d.setting, d.partner_speaker, d.topics)
        if not found and (home := self.builder.whole_home(item)) is not None:
            # #339 (the owner, 2026-10-15: about one new word in ten): with no authored line, the sentence its introduction would have taught it in, said by
            # the partner («Ég ætla að fá súpu.»): the frame is one the learner has, so the word is the line's only unknown
            frame, fills = home
            say, said_meaning = self.cur.resolve_slots(frame, fills)
            consider(say, said_meaning, f"home:{frame.id}", "", "native_b", list(item.topics))
        if not found:
            return None
        return next((task for in_scene, task in found if in_scene), found[0][1])

    def slow_owed_items(self) -> list[str]:
        """Items the learner reported hard (#337) in the last ``REPORTED_HARD_DAYS`` days that have something to model (a hard word or a sentence), oldest report first. Kept apart
        from ``reported_hard``: a confirmed recall settles the connections of #326, not the pronunciation, so only the model's being played clears it."""
        since = (self.today - timedelta(days=REPORTED_HARD_DAYS)).isoformat()
        owed = [(st.slow_owed, i) for i, st in self.learner.items.items() if st.slow_owed and st.slow_owed >= since and i in self.cur.by_id]
        return [i for _, i in sorted(owed) if self.builder.slow_model_possible(self.cur.by_id[i])]

    def hear_owed_items(self) -> list[str]:
        """Items the learner reported hard to hear (#444) in the last ``REPORTED_HARD_DAYS`` days and not yet given listening support, oldest report first."""
        since = (self.today - timedelta(days=REPORTED_HARD_DAYS)).isoformat()
        return [i for _, i in sorted((st.hear_owed, i) for i, st in self.learner.items.items() if st.hear_owed and st.hear_owed >= since and i in self.cur.by_id)]

    def reported_hard_items(self) -> list[str]:
        """The items the learner reported hard in the last ``REPORTED_HARD_DAYS`` days and has not recalled since (#326, #337)."""
        since = (self.today - timedelta(days=REPORTED_HARD_DAYS)).isoformat()
        return [i for i, st in self.learner.items.items() if st.reported_hard and st.reported_hard >= since and i in self.cur.by_id]

    def hard_items(self) -> list[str]:
        """The items reported hard (#326): open (failed at the last review, #162) and those that came out with hesitation at their last
        review, and those the learner reported hard (``reported_hard``: the feedback form's «sooner», or named with ``report --hard``) in the last
        ``REPORTED_HARD_DAYS`` days and not recalled since."""
        out = [i for i in self.learner.open_items() if i in self.cur.by_id]
        out += [i for i, st in self.learner.items.items() if st.last_outcome == "hesitated" and i in self.cur.by_id and i not in out]
        since = (self.today - timedelta(days=REPORTED_HARD_DAYS)).isoformat()
        out += [i for i, st in self.learner.items.items() if st.reported_hard and st.reported_hard >= since and i in self.cur.by_id and i not in out]
        return out

    @staticmethod
    def closing_order(introduced: list[Item], theme_pick: tuple | None) -> list[Item]:
        """The order the closing block asks today's new items in (#327): the ones outside the lesson's scene first, hardest first, then the ones
        the played level's learner turns need, in the order of the turns, so the lesson ends on the exchange its goal named. With no theme, hardest
        first and easiest last, as before. Only items introduced on their own: a linked phrase taught as a sentence of its pattern (``embedded``) keeps
        #192's rule of no closing recall, and the exchange's late play asks it (review of #370). Only the order changes: the closing's rules (one question per sentence, the caps, a part asked in its
        sentence) apply to it as they did."""
        if theme_pick is None:
            return sorted(introduced, key=lambda i: -i.difficulty)
        theme, level, _ = theme_pick
        rank = {item_id: n for n, item_id in enumerate(theme.levels[level].items)}
        return sorted(introduced, key=lambda i: (1, rank[i.id]) if i.id in rank else (0, -i.difficulty))

    @staticmethod
    def closing_queue(order: list[Item], waiting: set[str], lately: Callable[[Item], bool]) -> Iterator[Item]:
        """``order`` as the closing asks it, read one item at a time as the closing is built: an item in ``waiting`` (its sentence asked in the
        last minute before the closing) waits while ``lately`` still holds for it, then comes before the next item, or last when nothing else
        is left: the minute between two askings of a sentence (#273) holds in the closing too (lesson 87's remark: the item asked just before
        it was the closing's first question)."""
        held: list[Item] = []
        for item in order:
            for h in [h for h in held if not lately(h)]:
                held.remove(h)
                yield h
            if item.id in waiting and lately(item):
                held.append(item)
                continue
            yield item
        yield from held

    def _new_in_scene(self, theme_pick: tuple | None, introduced: list[Item], asked: set[str] = frozenset()) -> dict | None:
        """#327's daily-read rows: of the items taught new today (parts of a frame apart), how many belong to the scene the lesson plays
        (``inside``: an item of the played level's turns, or one with a topic of the theme), and of all of today's new items (forms and the
        ones taught inside a sentence, ``embedded``, included) those a play of the lesson's exchange asked the learner to say (``in_turns``,
        from the plays' ``item_ids``: a turn only heard does not count). A topic shared with the theme is not enough: lesson 36 on the
        lesson-30 replay read 6 of 6 inside, 0 said."""
        if not theme_pick:
            return None
        theme, n, _ = theme_pick
        level_items = {r for t in theme.levels[n].turns for r in t.items}
        new = [i for i in introduced if not i.variant_of]
        inside = [i.id for i in new if i.id in level_items or set(i.topics) & set(theme.topics)]
        today = list(dict.fromkeys([i.id for i in introduced] + list(self.embedded)))
        in_turns = [i for i in today if i in asked]
        return {"theme": theme.id, "inside": len(inside), "new": len(new), "in_turns": in_turns}

    def themes_exhausted(self) -> bool:
        """Every ranked theme has played all its levels (#327): there is no next level to take new material from, so the scenes
        come back as replays and the new items must bring their own scene. False when there are no themes."""
        rank = set(self.cfg.theme_scenarios)
        ranked = [t for t in self.cfg.themes if t.scenario in rank]
        return bool(ranked) and all(self.learner.themes_done.get(t.id, 0) >= len(t.levels) for t in ranked)

    def _group_by_scene(self, pool: list[Item], count: int, keep_first: set[str]) -> list[Item]:
        """New material as one scene (#327, part 1): when the target theme's next level wants nothing (the themes ran out, or the
        level is all met), the day's new items are a group that shares a topic, not whatever comes next. The day's topic is
        the first item's: of its topics, one a theme plays (so the lesson's scene can match it), else the one most of the next items
        share. Within the trip order's items, and within the rest, the items of that topic come first, in their own order: the trip order
        still goes before the course order, and a promoted cheap construction keeps its place. Set by the first call of a lesson, so the
        arcs that follow stay in the scene while it has items. No topic on the first item: the pool as it is. Only once every theme has played all its levels (``themes_exhausted``) and with no topics
        asked for: until then the course order and the themes' next levels decide, and a ``--topics`` choice is the scene."""
        head = [i for i in pool if i.id in keep_first]
        body = [i for i in pool if i.id not in keep_first]
        if not body:
            return pool
        window = body[: self.cfg.scene_window]
        topic = self.day_topic
        if topic is None and not self._day_topic_chosen:
            self._day_topic_chosen = True
            lead = body[0]
            now = self.learner.next_lesson_number()
            replayable = {
                t for th in self.cfg.themes
                if self.learner.themes_done.get(th.id, 0) >= 1 and now - self.learner.themes_last.get(th.id, 0) >= self.cfg.theme_match_rest
                for t in th.topics
            }
            near = [t for i in window for t in i.topics if t in replayable]
            mine = [t for t in lead.topics if t in replayable]
            if mine:  # the first item already belongs to a scene that can be played
                topic = max(mine, key=lambda t: (near.count(t), -lead.topics.index(t)))
            elif near:  # else the scene with most of the next items: they wait behind it no longer than the window
                topic = max(dict.fromkeys(near), key=near.count)
            elif lead.topics:
                topic = lead.topics[0]
            self.day_topic = topic
        if topic is None:
            return pool
        trip = set(self.cfg.priority)
        inside = {i.id for i in window}
        # at most ``scene_share`` of the day's places go ahead of the course order: a topic no theme plays (numbers, money) still comes
        # in its turn, and the listening that needs it (a price) is not starved
        room = max(1, round(count * self.cfg.scene_share))
        front = [i for i in body if i.id in inside and topic in i.topics and i.id not in trip][:room]
        taken = {i.id for i in front}
        trip_items = [i for i in body if i.id in trip]
        trip_front = [i for i in trip_items if i.id in inside and topic in i.topics]
        trip_rest = [i for i in trip_items if i not in trip_front]
        rest = [i for i in body if i.id not in trip and i.id not in taken]
        return head + trip_front + trip_rest + front + rest

    def select_new(self, count: int, exclude: set[str] | None = None, cheap: bool = False) -> list[Item]:
        chosen: list[Item] = []
        chosen_ids: set[str] = set(exclude or ())
        promoted_id: str | None = None
        mode = self.components_mode
        remaining_target = (self.cfg.new_target - self.components_total) if mode else 0.0
        if mode and remaining_target <= 0:
            return []  # the lesson's target is met (the last item may have gone over it)

        def tally() -> tuple[float, int]:
            """(the components of ``chosen`` so far, how many of them cost something), each item counting the words the earlier ones
            brought. Counting components, only a costed item counts against ``count``, the load cap (#218 b3, owner)."""
            known, patterns = set(self._component_base()[0]), list(self._component_base()[1])
            total, costed = 0.0, 0
            for x in chosen:
                c = self.component_cost(x, known, patterns)
                total += c
                costed += c > 0
                known.update(self._fixed_text_words(x))
                if x.kind == "construction":
                    patterns.append(frozenset(self._fixed_text_words(x)))
            return total, costed

        def spent() -> float:
            return tally()[0]

        def full() -> bool:
            if not mode:
                return len(chosen) >= count
            total, costed = tally()
            return costed >= count or (bool(chosen) and total >= remaining_target)
        pulled: set[str] = set()  # the frames and phrases brought in with a part: never the place given up for a cheap construction

        def ready(it: Item) -> bool:
            return all(self._prereq_met(it, p, lambda i: self.learner.knows(i) or i in chosen_ids) for p in it.prereqs)

        def known_fills(tag: str) -> int:
            return sum(1 for i in self.cur.items_with_tag(tag) if self.learner.knows(i.id) or i.id in chosen_ids)

        pool = [
            i for i in self.cur.items
            if not self.learner.has_met(i.id) and i.id not in chosen_ids and i.id not in self.learner.embedded and self.usual_item(i)
        ]
        # A close variant (another case, another gender) is not general material (#218 b1): it comes only when the theme's next level
        # wants it (#201), or something pulls it (#202: it is a prerequisite of a frame or phrase still to come; as a filler the
        # frame needs, it is found in ``fill_pool``). The trip order does not take variants, nor does the course order.
        fill_pool = list(pool)
        pulling = {p for i in pool if not i.variant_of for p in i.prereqs}
        in_scene = set(self.theme_wants())
        pool = [i for i in pool if not i.variant_of or i.id in pulling or i.id in in_scene]
        # #451 step 1 (the owner, 2026-11-09: numbers practised only as ages is not enough, and «fimm», «tíu», «þúsund» came back too often): a plain
        # number does not enter by the course or trip order, where the numbers module brings each as an age («Ég er nítján ára») or a price. It is
        # met where it is used: a theme level's line that needs it, an item that needs it, a word caught by ear (the catch), or an item asked for
        # by name (``PlanConfig.priority``)
        asked = set(self.cfg.priority)
        pool = [i for i in pool if not plain_number(i, self.cur) or i.id in pulling or i.id in in_scene or i.id in asked]
        if self.cfg.topics:
            preferred = [i for i in pool if set(i.topics) & set(self.cfg.topics)]
            rest = [i for i in pool if i not in preferred]
            pool = preferred + rest
        if self.cfg.priority:  # the trip ordering wins over topics
            rank = {i: n for n, i in enumerate(self.cfg.priority)}
            first = sorted((i for i in pool if i.id in rank), key=lambda i: rank[i.id])
            if cheap and self.cfg.cheap_place:
                # #171 B: a trip construction the learner can already fill moves to the front of the
                # remaining trip order (H6: teach a pattern when two fillings are known). A construction
                # with ``refresh`` counts as one (#180: the owner's traveller-core patterns), so it
                # competes on the same terms and goes to the front too. It takes one of the lesson's
                # new-item places; the trip items behind it only shift by one.
                refresh_ids = {c.id for c in self.cur.items if c.refresh}
                promoted = self.cheap_construction(chosen_ids, only=set(rank) | refresh_ids)
                if promoted is not None:
                    if promoted in first:
                        first.remove(promoted)
                    first.insert(0, promoted)
                    promoted_id = promoted.id
            pool = first + [i for i in pool if i.id not in rank and i.id != promoted_id]
        wants = self.theme_wants()
        if wants:  # the theme comes first (#149 step 2), ahead of the trip order; a promoted cheap construction keeps its place
            order = {i: n for n, i in enumerate(wants)}
            front = [promoted_id] if promoted_id else []
            theme_items = sorted((i for i in pool if i.id in order and i.id != promoted_id), key=lambda i: order[i.id])
            pool = [i for i in pool if i.id in front] + theme_items + [i for i in pool if i.id not in order and i.id not in front]
        if not wants and not self.cfg.topics and self.themes_exhausted():
            pool = self._group_by_scene(pool, count, keep_first={promoted_id} if promoted_id else set())
        pool = [i for i in pool if not i.command]  # #429: an instruction is taught by its own slot (``next_command``), never in a new-item place
        if (choice := set(self.choice_wants())):
            # #439 step 1b: after the theme's items and a promoted construction, the line that gives the number choice a missing gender
            ahead = set(wants or ()) | ({promoted_id} if promoted_id else set())
            k = next((n for n, i in enumerate(pool) if i.id not in ahead), len(pool))
            pool = pool[:k] + [i for i in pool[k:] if i.id in choice] + [i for i in pool[k:] if i.id not in choice]
        constructions = [c for c in self.cur.items if c.kind == "construction"]
        if (stranded := self.stranded_frame(ready, chosen_ids)) is not None and stranded in pool:
            # #270: a known noun whose only frame is unmet: the frame takes the place that is left over, behind the day's scene (the theme's items) and the trip order's items
            # (#293 review: first, it pushed the day's own line out and lesson 24 lost its second half); once per selection
            pool.remove(stranded)
            day_items = set(self.theme_wants()) | set(self.cfg.priority)
            behind = max((n for n, i in enumerate(pool) if i.id in day_items), default=-1)
            pool.insert(behind + 1, stranded)
            pulled.add(stranded.id)

        def met_fills(tag: str) -> int:
            return sum(1 for i in self.cur.items_with_tag(tag) if self.learner.has_met(i.id) or i.id in chosen_ids)

        def payoff(filler: Item) -> tuple[bool, Item | None]:
            """Capability-aware arcs: once a slot has two fillers, a third one just before its
            construction would be one more isolated word while the pattern that makes them all
            usable sits a few items on. Returns ``(hold, construction)``: the construction to
            teach now instead, if it is ready; else whether this filler should wait for it.

            Only a construction within ``capability_window`` items after the filler counts, and
            only one whose other prereqs are already met or chosen, so a hold never deadlocks."""
            for c in constructions:
                if not (0 < c.order - filler.order <= self.cfg.capability_window) or self.learner.knows(c.id):
                    continue
                if not any(tag in filler.tags for tag in c.slots.values()) or filler.id in c.prereqs:
                    continue
                if not all(self.learner.has_met(p) or p in chosen_ids for p in c.prereqs):
                    continue
                if not all(met_fills(tag) >= 2 for tag in c.slots.values()):
                    continue
                if c.id not in chosen_ids and not self.learner.has_met(c.id) and ready(c) and all(known_fills(t) >= 2 for t in c.slots.values()):
                    return False, c
                return True, None
            return False, None

        def slot_members(c: Item) -> set[str]:
            return {i.id for t in c.slots.values() for i in self.cur.items_with_tag(t)}

        def slot_tags(filler: Item) -> set[str]:
            return {t for t in filler.tags for c in constructions if t in c.slots.values()}

        def transfer_capped(filler: Item) -> bool:
            """Once a slot's construction has been met, its remaining fillers are transfer
            material: at most two of one slot per arc, never a homogeneous block of them."""
            for tag in slot_tags(filler):
                if any(self.learner.has_met(c.id) and tag in c.slots.values() for c in constructions):
                    if sum(1 for x in chosen if tag in x.tags and x.kind != "construction") >= 2:
                        return True
            return False

        def take(it: Item, fillers_first: bool = False) -> None:
            if not fillers_first:
                chosen.append(it)
                chosen_ids.add(it.id)
            # a pattern is only teachable with two things to put in its slot; a frame taken after its part gets
            # them before it, so its first sentences can use them
            if it.kind == "construction":
                for tag in it.slots.values():
                    if stranded is not None and it.id == stranded.id and met_fills(tag) >= 2:
                        continue  # #270: the stranded frame is made of nouns the learner has met («sturtan» and another): it brings no new noun with it
                    if known_fills(tag) < 2:
                        extra = next((f for f in pool if tag in f.tags and f.id not in chosen_ids), None) or next((f for f in fill_pool if tag in f.tags and f.id not in chosen_ids), None)
                        if extra is not None:
                            chosen.append(extra)
                            chosen_ids.add(extra.id)
            if fillers_first:
                chosen.append(it)
                chosen_ids.add(it.id)

        def frame_group(part: Item) -> tuple[Item, list[Item]] | None:
            """The frame to teach with ``part`` (already chosen) and the fillers it would pull: of the unmet, ready
            constructions that list the part as a prerequisite, the one needing the fewest new fillers,
            then course order."""
            best = None
            for c in self.frames_of(part):
                if c.id in chosen_ids or self.learner.has_met(c.id) or not ready(c):
                    continue
                fillers: list[Item] = []
                for tag in c.slots.values():
                    if known_fills(tag) + sum(1 for f in fillers if tag in f.tags) < 2:
                        extra = next((f for f in pool if tag in f.tags and f.id not in chosen_ids and f not in fillers), None) or next((f for f in fill_pool if tag in f.tags and f.id not in chosen_ids and f not in fillers), None)
                        if extra is not None:
                            fillers.append(extra)
                key = (len(fillers), c.order)
                if best is None or key < best[0]:
                    best = (key, c, fillers)
            if best is None:  # no construction to bring: a phrase that holds it, if one is ready
                whole = next((w for w in self.candidate_wholes(part) if w.id not in chosen_ids and not self.learner.has_met(w.id) and ready(w)), None)
                return (whole, []) if whole is not None else None
            return (best[1], best[2])

        scene = set(self.theme_wants())  # what the theme's next level is made of is a scene, not a bare set (#149 step 2)

        def set_full(it: Item) -> bool:
            """Whether the lesson already has ``max_set_items`` new items of a semantic set ``it`` belongs to (#149 step 2),
            counting this lesson's earlier arcs (``exclude``) and what this call chose. The items the theme's next level
            wants are exempt, neither stopped by the cap nor counted: a price level needs several numbers together."""
            sets = [g for g in semantic_set_tags(self.cfg.semantic_sets) if g & set(it.tags)]
            if not sets or it.kind == "construction" or it.id in scene:
                return False
            lesson = [self.cur.by_id[i] for i in chosen_ids if i in self.cur.by_id and i not in scene]
            return any(sum(1 for x in lesson if g & set(x.tags) and x.kind != "construction") >= self.cfg.max_set_items for g in sets)

        def slot_full(it: Item) -> bool:
            """#579 step 2 (H5): whether the lesson already has ``max_slot_fillers`` new fillers of a slot ``it`` fills, counting this
            lesson's earlier arcs (``exclude``) and what this call chose. The items the theme's next level wants are exempt, neither stopped
            nor counted, as for ``set_full``. Lessons 62–65 taught the illness fillers of «Ég er með {…}» three to five a lesson, and they were
            the next-day failures (6 of 7 weak items in lesson 63)."""
            if it.kind == "construction" or it.id in scene:
                return False
            tags = slot_tags(it)
            if not tags:
                return False
            lesson = [self.cur.by_id[i] for i in chosen_ids if i in self.cur.by_id and i not in scene]
            return any(sum(1 for x in lesson if t in x.tags and x.kind != "construction") >= self.cfg.max_slot_fillers for t in tags)

        # walk in order, but a not-yet-ready item is skipped rather than blocking
        progress = True
        while not full() and progress:
            progress = False
            for it in pool:
                if full():
                    break
                if it.id in chosen_ids or not ready(it) or set_full(it) or slot_full(it):
                    continue
                n0 = len(chosen)
                if it.kind != "construction" and it.tags:
                    hold, target = payoff(it)
                    if hold or (target is None and transfer_capped(it)):
                        continue
                    if target is not None:
                        it = target  # the payoff construction goes in now; this filler waits
                take(it)
                if it.kind == "vocab":
                    # a part (not a complete utterance, #187) comes with its frame (#149 step 2): one construction that
                    # lists it as a prerequisite, with the fillers its slots still need, the whole group at most one
                    # item over ``count``; a group that doesn't fit leaves the part for a lesson with room, since a
                    # part alone is how it was drilled bare
                    group = frame_group(it) if not self.part_has_home(it, chosen_ids) else None
                    if group is not None:
                        frame, fillers = group
                        if len(chosen) + len(fillers) + 1 > count + 1:
                            chosen.pop()
                            chosen_ids.discard(it.id)
                            continue
                        take(frame, fillers_first=True)
                        pulled.add(frame.id)
                    elif not self.part_has_home(it, chosen_ids) and self.part_waits_for_home(it):
                        chosen.pop()  # its phrase is known but not in this lesson and no frame comes with it: it waits (#206 review)
                        chosen_ids.discard(it.id)
                        continue
                if mode and n0 > 0 and spent() - remaining_target > OVERSHOOT:
                    # the target would be passed by more than one item (a part pulling in a two-word phrase): "the last may go over"
                    # means one item, so this unit waits for a lesson with room, and cheaper picks fill the place
                    for x in chosen[n0:]:
                        chosen_ids.discard(x.id)
                        pulled.discard(x.id)
                    del chosen[n0:]
                    continue
                progress = True
                if full():
                    break
        # Don't end the arc between a slot's fillers and the nearby construction they unlock:
        # take the construction too if it is ready (one over ``count``), else drop the trailing
        # filler so it starts the next arc with its siblings and pattern.
        if chosen and chosen[-1].kind != "construction" and slot_tags(chosen[-1]):
            last = chosen[-1]
            nearby = [
                c
                for c in constructions
                if 0 < c.order - last.order <= self.cfg.capability_window
                and any(t in last.tags for t in c.slots.values())
                and c.id not in chosen_ids
                and not self.learner.has_met(c.id)
            ]
            if nearby:
                c = nearby[0]
                if ready(c) and all(known_fills(t) >= 2 for t in c.slots.values()):
                    chosen.append(c)
                    chosen_ids.add(c.id)
                elif len(chosen) > 1 and all(
                    self.learner.has_met(p) or p in chosen_ids or p in slot_members(c) for p in c.prereqs
                ):
                    # only when nothing else the pattern needs is missing, or the filler would
                    # be dropped from arc after arc
                    chosen.pop()
                    chosen_ids.discard(last.id)
        if stranded is not None and any(i.id == stranded.id for i in chosen):
            self.stranded_placed.append(stranded.id)
        if promoted_id is not None and any(i.id == promoted_id for i in chosen):
            self.cheap_placed.append(promoted_id)
        if cheap and self.cfg.cheap_place and not any(i.kind == "construction" for i in chosen):
            # #171 B: one place for a cheap construction, from the non-trip items: never a trip item's
            candidate = self.cheap_construction(chosen_ids)
            trip = set(self.cfg.priority)
            drop = next((i for i in reversed(chosen) if i.id not in trip and i.kind != "construction" and i.id not in pulled), None)
            if candidate is not None and drop is not None:
                chosen[chosen.index(drop)] = candidate
                self.cheap_placed.append(candidate.id)
        if mode:
            for it in chosen:
                self._charge(it)  # one running total for the lesson, over every path that adds new material
        return chosen

    def select_reviews(self) -> list[Item]:
        """The review queue: items due, or due within ``review_ahead_days``, most urgent first.
        Not-due items further off are left for ``select_early_reviews``, the last filler."""
        # the trust check: an item met before the table had it, with a pair no Icelandic text has, is not practised again. #666: nor an instruction,
        # which the learner understands when heard and never says: the written review asks what it means, and every exercise that says it plays it
        met = [self.cur.by_id[i] for i in self.learner.items if i in self.cur.by_id and self.usual_item(self.cur.by_id[i]) and not self.cur.by_id[i].command]
        horizon = self.today + timedelta(days=self.cfg.review_ahead_days)
        met = [i for i in met if not self.learner.items[i.id].due or date.fromisoformat(self.learner.items[i.id].due) <= horizon]
        return self._by_urgency([i for i in met if not self.reviewed_today(i.id)])

    def said_in_target(self, sc: Script, b: Builder) -> None:
        """#429: the way in («Listen.»), the ways back («Back to speaking.», «That's the end of the conversation.», «Enough of this conversation.»,
        «The exercise is over.») and a conversation's opening («Now a short conversation.», «Now part of a conversation.», «Now another short conversation.»), written on the
        finished script after ``close_tasks``, in the target language once taught; a way back keeps its role, which ``unmarked_turns`` reads."""
        openings = {self.prompts.get(k): k for k in OPENING_SAID}
        backs = {self.prompts.get(k): k for k in WAYS_BACK_SAID}
        segs = []
        for seg in sc.segments:
            said = None
            if seg.type == "narrate" and seg.role == "listen":
                said = b.command_segments("listen", seg.exercise)
            elif seg.type == "narrate" and seg.role in WAY_BACK.values() and seg.text in backs:
                said = b.command_segments(backs[seg.text], seg.exercise, role=seg.role)
            elif seg.type == "narrate" and seg.speaker == "instructor" and seg.role is None and seg.text in openings:
                said = b.command_segments(openings[seg.text], seg.exercise)
                if said and len(said) == 1:
                    # alone, a beat keeps it apart from the scene's setting, which follows in the learner's language (as ``Builder._instruct``)
                    said.append(Segment("pause", None, None, None, 1.0, b.timing.beat, "beat", seg.exercise))
            segs.extend(said if said else [seg])
        sc.segments = segs

    def _spare_time(self, sc: Script, introduced: list[Item], theme_pick: tuple | None, early_ids: set[str], delivered_at: float | None = None) -> dict:
        """The daily-read figures for #238. ``target_reached_at``: the end of the last introduction of a new item that costs something.
        ``spare_unserved_s``: the seconds after it that serve neither a target expression of the lesson (an item new today, or one of
        the scene's) nor the scene and the ear (a theme or dialogue play, a heard-only play): a generated sentence of a pattern outside the
        scene, or a recall of a not-due item taken as filler. Due reviews are scheduled, not filler, and are not counted.
        ``asked_after_review``: items the learner's own review asked today that this lesson asks again (open items' repair excepted)."""
        today_ids = {i.id for i in introduced} | set(self.embedded)
        paid = {i.id for i in introduced if not self.components_mode or self.component_by_item.get(i.id, 1.0) > 0}
        reached = max((e.start + e.duration for e in sc.exercises if e.kind == "intro" and e.item_ids and e.item_ids[0] in paid), default=0.0)
        if delivered_at is not None:
            reached = delivered_at  # when the introduction that completed the target ended, whatever way it was taught (#248)
        scene_cons = self.scene_constructions(theme_pick) or set()
        scene_items: set[str] = set()
        if theme_pick:
            theme, n, _ = theme_pick
            scene_items = {ref for t in theme.levels[n].turns if t.who == "you" for ref in t.items}
        closing_at = next((e.start for e in sc.exercises if e.kind == "closing"), float("inf"))
        unserved = 0.0
        for e in sc.exercises:
            if e.start < reached or e.start >= closing_at or e.kind not in ("recall", "generative", "connect"):
                continue
            if set(e.item_ids) & (today_ids | scene_items | scene_cons):
                continue
            if e.kind == "generative" or set(e.item_ids) & early_ids:
                unserved += e.duration
        open_ids = set(self.learner.open_items())
        again = [
            i for i in dict.fromkeys(e.item_ids[0] for e in sc.exercises if e.kind in ("recall", "generative", "connect") and e.item_ids)
            if self.reviewed_today(i) and i not in open_ids
        ]
        run = longest = 0
        for e in sc.exercises:
            run = run + 1 if e.kind == "generative" else 0
            longest = max(longest, run)
        after = (
            [e for e in sc.exercises if delivered_at <= e.start < closing_at and e.kind not in ("opening", "closing")] if delivered_at is not None else []
        )
        lesson_end = next((e.start for e in sc.exercises if e.kind == "closing"), sc.total_duration)
        edge = 0.0
        longest_without_scene = 0.0
        for e in sc.exercises:
            if e.kind in SCENE_UNIT_KINDS:
                longest_without_scene = max(longest_without_scene, e.start - edge)
                edge = e.start + e.duration
        longest_without_scene = round(max(longest_without_scene, lesson_end - edge))
        # #273: the same sentence asked again within ``spacing_report`` of the end of its last asking. Keyed by what the learner is asked to say (the answer), not by the
        # item: a construction practised with other fillers is not the same sentence
        answers: dict[int, list[str]] = {}
        for g in sc.segments:
            if g.type == "answer" and g.exercise is not None and g.text:
                answers.setdefault(g.exercise, []).append(_norm_utterance(g.text))
        last_asked: dict[str, float] = {}
        asked_again = 0
        for e in sc.exercises:
            if e.kind not in ("recall", "generative", "connect") or e.start >= lesson_end:
                continue
            for text in dict.fromkeys(answers.get(e.index, [])):
                if text in last_asked and e.start - last_asked[text] < self.cfg.spacing_report:
                    asked_again += 1
                last_asked[text] = e.start + e.duration
        counts = Counter(e.kind for e in after)
        kind_run = max((sum(1 for _ in g) for _, g in groupby(after, key=lambda e: e.kind)), default=0)
        return {
            "target_reached_at": round(reached), "target_reached_s": reached, "spare_unserved_s": round(unserved), "asked_after_review": again, "longest_generated_run": longest,
            "pick_out_count": counts["pick_out"], "catch_unknown_count": counts["catch_unknown"],
            # a pick-out of a drilled frame plus its answer rather than a line of a scene (#248 step 2)
            "pick_out_echo_count": sum(1 for e in after if e.kind == "pick_out" and self._is_echo(sc, e)),
            "longest_kind_run_after_target": kind_run,
            "target_delivered": delivered_at is not None,  # false when the lesson ran out of time before the target's items were all taught
            "longest_without_scene_s": longest_without_scene,  # #273: the longest stretch with no conversation, pick-out or catch task
            "asked_again_within_spacing": asked_again,  # #273: a sentence asked again less than ``spacing_report`` after it was last asked
            # #270: a noun asked from its translation alone, in the lesson's own recall (the written review has its own row)
            # #277: a lesson recall whose spoken cue is its answer and whose answer is the bare part (0 expected; a recall through its sentence is not counted)
            "trivial_questions": [e.label for e in sc.exercises if e.kind == "recall" and e.stage != "intro" and len(e.item_ids) == 1
                                  and (it := self.cur.by_id.get(e.item_ids[0])) is not None and it.kind == "vocab" and cue_is_answer(it)
                                  and any(g.type == "answer" and g.exercise == e.index and _norm_utterance(g.text or "") == _norm_utterance(it.target) for g in sc.segments)],  # a recall through its sentence is the point, not a hit
            # #287: a recombine prompt that promises a link («Use it in a sentence», «Use the pattern again») to the exercise just before, which did not practise that item (0 expected)
            "unkept_links": self._unkept_links(sc),
            # a framing line whose promise does not hold («other words», «again», «something new»; ``audiolesson/claims.py``, 0 expected)
            "unkept_claims": unkept_claims(sc, self.prompts, {i.target: i.command for i in self.cur.items if i.command}),
            "doses": dict(getattr(self, "doses_given", {})),  # #518: each new item's dose in this lesson (light / middle / heavy)
            "trait_rates": {t: [round(r, 2), n] for t, (r, n) in sorted(self.trait_rates().items())},  # #518: next-day weak rate and count, by trait
            "reviews_starved": getattr(self, "reviews_starved", False),  # #439: today's new items gave up a middle rung to the due reviews
            "apply_in_sentence_parts": list(getattr(self, "step2_parts", [])),  # #287 step 2: today's new parts whose first reactivation applied them in a sentence
            "bare_noun_recalls": [e.label for e in sc.exercises if e.kind == "recall" and e.stage in BARE_STAGES and len(e.item_ids) == 1
                                  and (it := self.cur.by_id.get(e.item_ids[0])) is not None and it.noun
                                  and any(g.type == "answer" and g.exercise == e.index and _norm_utterance(g.text or "") == _norm_utterance(it.target) for g in sc.segments)],
        }

    def _unkept_links(self, sc: Script) -> list[str]:
        """The labels of generative recombine exercises whose narration promises a link to the exercise before (#287) that is not there."""
        promises = tuple(
            t.split("{meaning}")[0].strip()
            for key in ("recombine_again", "recombine_vocab_again")
            for t in ([self.prompts.data[key]] if isinstance(self.prompts.data[key], str) else self.prompts.data[key])
        )
        first_narration: dict[int, str] = {}
        for g in sc.segments:
            if g.type == "narrate" and g.exercise is not None and g.text:
                first_narration.setdefault(g.exercise, g.text)
        out = []
        for e in sc.exercises:
            if e.kind != "generative" or e.stage != "recombine" or e.index == 0 or not e.item_ids:
                continue
            text = first_narration.get(e.index, "")
            if any(text.startswith(p) for p in promises) and e.item_ids[0] not in sc.exercises[e.index - 1].item_ids:
                out.append(e.label)
        return out

    @staticmethod
    def _is_echo(sc: Script, e) -> bool:
        """A pick-out whose line is a drilled frame plus its answer (#248 step 2): not a line of a scene, or a single piece that is most of its line
        (the words outside the answer do not outnumber the answer's)."""
        if not e.label.startswith("theme:"):
            return True
        if e.stage == "multi":
            return False
        segs = [s for s in sc.segments if s.exercise == e.index]
        line = next((s.text for s in segs if s.type == "speak"), "")
        answer = next((s.text for s in segs if s.type == "answer"), "")
        n_line, n_answer = len(_words(line)), len(_words(answer))
        return n_line - n_answer <= n_answer

    def reviewed_today(self, item_id: str) -> bool:
        """The learner's own review asked it today, before this lesson (#238): the audio does not ask it again (an open item's repair
        practice is a different path and stays)."""
        st = self.learner.items.get(item_id)
        return st is not None and st.last_reviewed == self.today.isoformat()

    def scene_constructions(self, theme_pick: tuple | None) -> set[str] | None:
        """The patterns of the lesson's scene (#238): the constructions the learner's turns of the theme level use, and the pattern a linked
        phrase is an instance of. A generated sentence in spare time is a parallel of one of these. None when the lesson has no theme (a first
        lesson), where nothing is restricted."""
        if not theme_pick:
            return None
        theme, n, _ = theme_pick
        out: set[str] = set()
        for turn in theme.levels[n].turns:
            if turn.who != "you":
                continue
            for ref in turn.items:
                it = self.cur.by_id.get(ref)
                if it is None:
                    continue
                if it.kind == "construction":
                    out.add(it.id)
                elif it.instance_of:
                    out.add(it.instance_of)
        return out

    def select_early_reviews(self, exclude: set[str], rested_only: bool = True, prefer: frozenset[str] = frozenset()) -> list[Item]:
        """Not-due items for a lesson that has run out of everything else (due reviews, new
        material, the second pass), the longest ago practised first, so none comes back lesson
        after lesson (#94). ``rested_only``: only those last practised at least half their
        interval ago. Never a stable item (#151): it waits for its date."""
        out = [
            (i.id not in prefer, self.learner.items[i.id].last_practiced, i.order, i)
            for i in self.cur.items
            if i.id in self.learner.items and i.id not in exclude and (not rested_only or self._rested(i.id)) and not self._stable(i)
            and not self.reviewed_today(i.id) and self.usual_item(i) and not i.command  # #666: an instruction is never asked to be said
        ]
        return [i for *_, i in sorted(out, key=lambda t: t[:3])]

    def _stable(self, item: Item) -> bool:
        """Issue #151: plainly known. See ``PlanConfig.stable_successes``."""
        st = self.learner.items.get(item.id)
        if st is None or st.stage in ("intro", "cloze", "hinted"):
            return False
        if any(h.get("ok") is False or h.get("outcome") in ("hesitated", "not_recalled") for h in st.history[-3:]):
            return False
        if st.successes < self.cfg.stable_min_successes:
            return False
        return st.durable_successes + (st.last_outcome == "recalled") >= self.cfg.stable_successes

    def _rested(self, item_id: str) -> bool:
        """Last practised at least half its interval ago (and not today)."""
        st = self.learner.items[item_id]
        if not st.last_practiced:
            return True
        since = (self.today - date.fromisoformat(st.last_practiced)).days
        return since >= max(1.0, st.interval_days / 2)

    def _may_review(self, item_id: str) -> bool:
        """Due, or rested enough to be practised early."""
        return self.learner.review_priority(item_id, self.today) >= 1.0 or self._rested(item_id)

    def _by_urgency(self, items: list[Item]) -> list[Item]:
        scored = [(self.learner.review_priority(i.id, self.today), i) for i in items]
        scored.sort(key=lambda t: (-t[0], t[1].order))
        if self.cfg.topics:
            on_topic = [i for _, i in scored if set(i.topics) & set(self.cfg.topics)]
            off = [i for _, i in scored if i not in on_topic]
            # keep urgency first, but let topic pull ties forward
            return sorted(on_topic + off, key=lambda i: -self.learner.review_priority(i.id, self.today) - (0.4 if i in on_topic else 0))
        return [i for _, i in scored]

    def _may_start_arc(self, arcs: int, early_tier: int, far_short: bool = True) -> bool:
        """Whether a fresh arc may start, with ``arcs`` already in the lesson: up to
        ``max_arcs`` while other work remains; once every review filler (the early reviews and
        the second pass) is used up, no limit, so a lesson with nothing else left fills its
        time with something new rather than ending far short (#34, #94). Only while it would
        end far short (``far_short``: under half its time used): since stable items no longer
        fill (#151), the fillers run out sooner, and a lesson at pace 3 took 13 new items."""
        return (early_tier >= 2 and far_short) or arcs < self.cfg.max_arcs

    def review_stage(self, item: Item) -> str:
        st = self.learner.items[item.id]
        ladder = self.ladder(item)
        cur = st.stage if st.stage in ladder else ladder[min(1, len(ladder) - 1)]
        # climb when the memory looks strong; otherwise repeat the current stage
        if st.successes >= 2 and st.failures <= st.successes:
            return next_stage(ladder, cur)
        return cur if cur != "intro" else ladder[min(1, len(ladder) - 1)]

    def _second_pass(self, reviewed: list[str], recent) -> list[Item]:
        """Today's reviews once more, harder; a stable item was reviewed once and is done (#151)."""
        items = [self.cur.by_id[i] for i in reviewed if i in self.cur.by_id and i not in recent and not self._stable(self.cur.by_id[i])]
        items.sort(key=lambda i: -self.learner.review_priority(i.id, self.today))
        return items

    def _harder_than_today(self, item: Item) -> str:
        ladder = self.ladder(item)
        done = [s for s in self.exposures.get(item.id, []) if s != "intro"]
        top = max((stage_index(ladder, s) for s in done), default=0)
        return ladder[min(top + 1, len(ladder) - 1)]

    def _trailing_drill_streak(self, sc: Script) -> int:
        """The number of consecutive recalls at the end of the script. Recomputed each time:
        one loop iteration can append several exercises (a milestone and its discrimination)."""
        streak = 0
        for ex in reversed(sc.exercises):
            if ex.kind != "recall":
                break
            streak += 1
        return streak

    # ------------------------------------------------------------------ notes

    def _aside_played(self) -> bool:
        """Whether an ordinary (non-milestone) note has played this lesson."""
        return any(self._is_aside(nid) for nid in self.notes_played)

    def _is_aside(self, note_id: str) -> bool:
        """An ordinary note: not a milestone, and not one that teaches a form (#171), which has its
        own trigger (``forms_note_due``) and neither draws on nor counts against the aside ration."""
        n = self.cur.note_by_id[note_id]
        return not n.milestone and not n.teaches

    def _note_budget_left(self) -> bool:
        """Rations ordinary asides; milestones neither draw on nor count against it. Also
        closed once the lesson's total for every kind of note is used up."""
        limit = self.cfg.max_notes if self.cfg.max_notes is not None else max(1, int(self.cfg.minutes // 12))
        played_asides = sum(1 for nid in self.notes_played if self._is_aside(nid))
        return played_asides < limit and self._total_notes_left()

    def _total_notes_left(self) -> bool:
        """Room under ``max_notes_total``, which counts milestones, asides and streak relief."""
        limit = self.cfg.max_notes_total if self.cfg.max_notes_total is not None else max(2, int(self.cfg.minutes // 10))
        return len(self.notes_played) < limit

    def _eligible_milestone(self, related: list[str]) -> object | None:
        """A due milestone related to ``related``: every one of its ``items`` met, or exposed
        this lesson (the learner state only updates after the lesson). Due, never a coin flip."""
        for i in related:
            for n in self._notes_by_item.get(i, []):
                if (
                    n.milestone
                    and self._note_available(n)
                    and n.id not in self.notes_played
                    and self.learner.notes_heard.get(n.id, 0) == 0
                    and all(self.learner.has_met(x) or x in self.exposures for x in n.items)
                ):
                    return n
        return None

    def _note_available(self, note) -> bool:
        """Everything the note recommends saying (``Note.requires``) is learned, or was
        introduced earlier in this lesson."""
        return all(self.learner.knows(i) or i in self.builder.in_lesson for i in note.requires) and self.usual_note(note)

    def _pick_note(self, related: list[str] | None) -> object | None:
        """An ordinary note to play: related to ``related`` items if given; as filler, one about
        material the learner has met, else about material coming up within ``note_lookahead``
        items. Unheard notes come first; a heard one may come back once ``note_repeat_gap``
        lessons have passed. An unheard note about distant material is never spent as filler:
        the only unrelated filler is a repeat, and only when nothing closer is left."""
        heard = self.learner.notes_heard
        now = self.learner.next_lesson_number()

        def rested(n) -> bool:
            last = self.learner.notes_last_heard.get(n.id)
            return heard.get(n.id, 0) == 0 or last is None or now - last >= self.cfg.note_repeat_gap

        def met(n) -> bool:  # a note with no items is general and always in context
            return not n.items or any(self.learner.has_met(i) or i in self.exposures for i in n.items)

        reached = max((self.cur.by_id[i].order for i in list(self.learner.items) + list(self.exposures) if i in self.cur.by_id), default=0)

        def near(n) -> bool:
            return any(i in self.cur.by_id and self.cur.by_id[i].order <= reached + self.cfg.note_lookahead for i in n.items)

        pool = [n for i in related for n in self._notes_by_item.get(i, [])] if related else list(self.cur.notes)
        def contrast_ready(n) -> bool:  # #198: the contrast waits until both forms are met or were introduced earlier in this lesson
            return not n.contrast or all(self.learner.has_met(i) or i in self.exposures or i in self.builder.in_lesson for i in n.items)

        pool = [n for n in pool if not n.milestone and not n.teaches and n.id not in self.notes_played and self._note_available(n) and rested(n) and contrast_ready(n)]
        unheard = [n for n in pool if heard.get(n.id, 0) == 0]
        repeats = [n for n in pool if heard.get(n.id, 0) > 0]
        if related:
            tiers = [unheard, repeats]
        else:
            tiers = [[n for n in unheard if met(n)], [n for n in unheard if near(n)], [n for n in repeats if met(n)], repeats]
        for tier in tiers:
            if tier:
                tier = [n for n in tier if n.contrast] or tier  # #198: a grammar contrast outranks a cultural aside on the same items
                least = min(heard.get(n.id, 0) for n in tier)
                return self.rng.choice([n for n in tier if heard.get(n.id, 0) == least])
        return None

    def _maybe_note(self, sc: Script, related: list[str], remaining: float) -> object | None:
        """Play a due milestone, else maybe a related aside. Returns the milestone, if one
        played, so ``build()`` can follow it with discrimination practice. A milestone skips
        the aside ration and ``note_chance``; at most ``max_reactive_milestones`` fire this way
        per lesson, the rest wait for the next lesson."""
        fired = sum(1 for nid in self.notes_played if self.cur.note_by_id[nid].milestone)
        if remaining >= 40 and fired < self.cfg.max_reactive_milestones:
            milestone = self._eligible_milestone(related)
            if milestone is not None:
                self._play_note(sc, milestone)
                return milestone
        if not self._note_budget_left() or remaining < 40:
            return None
        if self.rng.random() > self.cfg.note_chance:
            return None
        note = self._pick_note(related)
        if note is not None:
            self._play_note(sc, note)
        return None

    def _play_note(self, sc: Script, note) -> None:
        self.builder.note(sc, note)
        self.notes_played.append(note.id)
        self.builder.notes_taught.add(note.id)

    def forms_note_due(self) -> object | None:
        """The note that teaches the negative or the question form of constructions (#171), once the
        learner knows ``forms_after_constructions`` constructions that have the form: the negative
        first, the question in a later lesson (the forms are contrasted with the plain sentence one
        at a time, never all at the introduction, H5). One a lesson."""
        if any(self.cur.note_by_id[n].teaches for n in self.notes_played):
            return None
        heard = {n.teaches for n in self.cur.notes if n.teaches and self.learner.notes_heard.get(n.id, 0) > 0}
        for n in self.cur.notes:
            if not n.teaches or n.teaches in heard or n.id in self.notes_played:
                continue
            if n.teaches == "question" and "negative" not in heard:
                continue
            known = [c for c in self.cur.items if c.kind == "construction" and n.teaches in c.forms and self.learner.knows(c.id)]
            if len(known) >= self.cfg.forms_after_constructions:
                return n
        return None

    def next_command(self) -> Item | None:
        """#429 (the long run): the instruction in Icelandic this lesson teaches, one a lesson in course order («Endurtaktu.», then «Hlustaðu.»),
        once the learner has completed ``PlanConfig.commands_from`` lessons; None when all are taught. It is taught first, on top of the day's new
        material: its component cost is 0, so it takes no place among them (a simulated lesson lost a planned item to it)."""
        if self.learner.lessons_completed < self.cfg.commands_from:
            return None
        # #429, lesson 75's remark: an instruction of several sentences (``made_of``) is never taught whole, and a part of one the learner met
        # whole (taught before the split) is not taught again
        had_whole = {p for i in self.cur.items if i.made_of and self.learner.has_met(i.id) for p in i.made_of}
        return next((i for i in self.cur.items if i.command and not i.made_of and i.id not in had_whole and not self.learner.has_met(i.id)
                     and i.id not in self.learner.embedded and self.usual_item(i)), None)

    def choice_wants(self) -> list[str]:
        """#439 step 1b: a line not met yet that would give the number choice a gender it lacks («fyrir tvær nætur» once «tvo miða» and «tvö þúsund»
        are known: lesson 50 still set masculine against neuter only), for the number with the most genders known; the first in course order, one at a
        time, so the choice grows a gender with new material the path would have brought later anyway."""
        groups = choice_lines(self.number_choice_candidates())
        best: tuple[int, int, str] | None = None
        for it in self.cur.items:
            if not it.counts or self.learner.has_met(it.id) or it.target_m or not (it.kind == "phrase" or (it.kind == "vocab" and it.word_count >= 2)):
                continue
            found, gender = number_in(it.target), noun_gender(self.cur, it.counts)
            # only for a number the choice already plays (two genders known): the line completes a choice the learner hears, and early in a course,
            # with one gender known, it would take a place the day's scene needs (the scene's lines and pick-outs)
            if found is None or gender is None or len(groups.get(found[1], {})) < 2 or gender in groups[found[1]]:
                continue
            key = (-len(groups[found[1]]), it.order, it.id)
            if best is None or key < best:
                best = key
        return [best[2]] if best else []

    def subject_candidates(self) -> list[tuple[Item, list[str]]]:
        """#528 step 1: the sentences the learner says with «ég» that the course holds with other subjects (``Item.subjects``), in course order,
        each with the subjects that can be set now: the item met and not failing, every word of its «ég» sentence one the learner says, and the
        subject's pronoun too. An item with fewer than two such subjects waits."""
        known = self.builder._known_words()
        out = []
        for it in self.cur.items:
            if not it.subjects or not self.learner.has_met(it.id) or self.learner.is_open(it.id):
                continue
            if not all(w.lower() in known for w in _WORD_RE.findall(it.subjects_base)):
                continue
            keys = [k for k in it.subjects if SUBJECTS[k] in known]
            if len(keys) >= 2:
                out.append((it, keys))
        return out

    def said_of_candidates(self) -> list[Item]:
        """#439 step 2: the gendered lines the learner has met in an earlier lesson and is not failing that say their word of him and of her
        (``Item.said_of``), in course order."""
        return [it for it in self.cur.items if it.said_of and self.learner.has_met(it.id) and not self.learner.is_open(it.id)]

    def agreement_choice_candidates(self, practised: bool = False) -> list[tuple[Item, list[tuple[str, str, str, str, list[str]]]]]:
        """Lesson 95's remark (the colours' forms by gender): each pattern whose word follows its noun's gender (``Item.agreement``: «Þetta er
        {colour} {noun}.», «{adj} {noun}.») with ``(sentence, meaning, noun, form, item ids)`` for one of its words in a noun of each gender the
        learner has («Þetta er blár bíll.», «Þetta er blá bók.», «Þetta er blátt hús.»), the word taking turns by lesson. A pattern met and not
        failing, its fills known and not failing, every sentence one the trust check lets say (#631). ``practised``: only a pattern asked
        earlier in this lesson, so the choice follows its practice the day it comes."""
        b = self.builder

        def known(item_id: str) -> bool:
            return (self.learner.has_met(item_id) or item_id in b.in_lesson) and not self.learner.is_open(item_id)

        out = []
        for it in self.cur.items:
            if it.kind != "construction" or len(it.agreement) != 1 or not known(it.id) or (practised and not self.exposures.get(it.id)):
                continue
            ((slot, rule),) = it.agreement.items()
            noun_slot = rule["from"]
            if set(it.slots) - {slot, noun_slot} or noun_slot not in it.slots:
                continue
            nouns: dict[str, Item] = {}
            for f in self.cur.items_with_tag(it.slots[noun_slot], it):
                if f.gender in GENDERS and f.gender not in nouns and known(f.id):
                    nouns[f.gender] = f
            if len(nouns) < len(GENDERS):
                continue
            words = [f for f in self.cur.items_with_tag(it.slots[slot], it) if known(f.id)] if slot in it.slots else [None]
            if not words:
                continue
            word = words[self.learner.next_lesson_number() % len(words)]
            lines = []
            for g in GENDERS:
                fills = {noun_slot: nouns[g], **({slot: word} if word is not None else {})}
                sentence, meaning = self.cur.resolve_slots(it, fills)
                form = word.gender_forms.get(g, word.target) if word is not None else rule[g]
                lines.append((sentence, meaning, nouns[g].target.rstrip(".").lower(), form.rstrip(".").lower(), [it.id, *(f.id for f in fills.values())]))
            if all(self.usual_line(line[0]) for line in lines):
                out.append((it, lines))
        return out

    def noun_choice_candidates(self) -> list[list[tuple]]:
        """#528 step 2, the noun by its frame: each noun the learner has met in two forms or more, each form in a sentence the learner knows that
        holds it, read from the current curriculum as the written review reads it (``review_wholes.whole_for``: «Hvar er bankinn?», «Ég er að
        leita að bankanum.»), as ``Builder.noun_choice`` takes them: ``(item, case, sentence, prompt, frame)`` per form, at most one a case, the
        nominative first. Not the stored ``learned_wholes`` text: a sentence a native check corrected since («Hvernig kemst ég að hótelinu?», #533)
        would come back (review of #539). A form not met in an earlier lesson, open (failing), with no sentence or said by the speaker's gender is
        left out; a noun with fewer than two forms that differ in their word waits."""
        rank = {c: n for n, c in enumerate(NOUN_CASES)}
        met = {i for i in self.cur.by_id if self.learner.has_met(i)}
        out = []
        for entry in self.cur.nouns.values():
            lines: dict[str, tuple] = {}
            for form, item_id in sorted(entry["forms"].items(), key=lambda f: (rank.get(f[0].split("_")[0], 9), f[0])):
                case, it = form.split("_")[0], self.cur.by_id.get(item_id)
                if case not in rank or case in lines or it is None or it.target_m or item_id not in met or self.learner.is_open(item_id):
                    continue
                if any(_norm_utterance(it.target) == _norm_utterance(other[0].target) for other in lines.values()):
                    continue  # «eldfjall» is the nominative and the accusative alike: no choice between them
                whole = whole_for(self.cur, it, met, self.prompts, usual=self.allowed_line)
                if whole is None or _norm_utterance(it.target) not in _norm_utterance(whole["answer"]).split():
                    continue
                lines[case] = (it, case, whole["answer"], whole["prompt"], self.cur.by_id.get(whole["through"]))
            if len(lines) >= 2:
                out.append(list(lines.values())[:3])
        return out

    def form_choice_pool(self) -> list[tuple]:
        """#548: what the noun choice can set this lesson. An authored contrast (``Curriculum.contrasts``: «Ég fer á flugvöllinn.» / «Ég er á
        flugvellinum.», what changes the form said with no grammatical term) once every item it requires is met and not failing, as
        ``("contrast", contrast, likes)``, ``likes`` the sentence each line links to (``ContrastLine.like``) or None while that is not known; then a
        noun's forms in their frames (``noun_choice_candidates``) as ``("noun", lines)``."""
        out: list[tuple] = []
        ok = lambda i: self.learner.has_met(i) and not self.learner.is_open(i)  # noqa: E731
        met = {i for i in self.cur.by_id if self.learner.has_met(i)}
        for c in self.cur.contrasts:
            if not all(ok(i) for i in c.requires):
                continue
            likes = []
            for ln in c.lines:
                like = self.cur.by_id.get(ln.like) if ln.like else None
                text = None
                if like is not None and ok(like.id):
                    whole = whole_for(self.cur, like, met, self.prompts, usual=self.allowed_line) if like.kind == "vocab" and like.word_count < 2 else None
                    text = whole["answer"] if whole else (None if like.kind == "construction" else like.target)
                likes.append(text if text and _norm_utterance(text) != _norm_utterance(ln.target) else None)
            out.append(("contrast", c, likes))
        covered = {i for entry in out for i in entry[1].requires}  # a noun an authored contrast sets is set by it, not by its frames' sentences
        out += [("noun", lines) for lines in self.noun_choice_candidates() if not any(it.id in covered for it, *_ in lines)]
        return out

    def noun_choice_wants(self) -> list[str]:
        """#528 step 4, a form set as a choice is new material: the next form the noun choice could set. A form not met of a noun the learner
        has in another form (met, not failing), that a frame the learner knows takes (a slot of a known pattern asks one of its tags:
        «sundlauginni» for «Ég er að leita að {place}.», beside «sundlaugin» of «Hvar er {place}?»), and whose word differs from the forms
        met. One a lesson, the earliest in the course: the lesson adds it after its first batch of new items, past the rule that holds a
        close variant back (#218 b1: a form comes in with a purpose, and the choice is one), in no item's place. On the replay of lesson
        55's export the noun choice had three nouns (the bank, fish, the hotel) and nothing brought a fourth."""
        frames = {tag for c in self.cur.items if c.kind == "construction" and self.learner.knows(c.id) for tag in c.slots.values()}
        out = []
        for entry in self.cur.nouns.values():
            forms = [self.cur.by_id[i] for i in entry["forms"].values() if i in self.cur.by_id]
            have = [f for f in forms if self.learner.has_met(f.id) and not self.learner.is_open(f.id)]
            if not have:
                continue
            said = {_norm_utterance(f.target) for f in forms if self.learner.has_met(f.id)}
            cases = {f.form.split("_")[0] for f in have}  # «kaffið» beside «kaffi» is the same case: no choice of a case between them
            out += [
                f for f in forms
                if not self.learner.has_met(f.id) and f.id not in self.learner.embedded and not f.target_m and set(f.tags) & frames and self.usual_item(f)
                and _norm_utterance(f.target) not in said and f.form.split("_")[0] in NOUN_CASES and f.form.split("_")[0] not in cases
            ]
        return [min(out, key=lambda f: f.order).id] if out else []

    def number_choice_candidates(self) -> list[tuple]:
        """#439 step 1b: the sentences the learner has met and is not failing whose form of 1–4 agrees with a noun they name (``Item.counts``), as ``numbers.choice_lines``
        takes them: a phrase (its pattern's noun when it is an instance of one), or a pattern of one slot filled with a form of 1–4 the learner knows.
        A gendered phrase is left out: its line would need the speaker's form too."""
        b = self.builder
        out = []

        def usable(item_id: str) -> bool:  # met in an earlier lesson and not failing now: the choice is practice, not a check (lesson 50: «fyrir tvær nætur»)
            return self.learner.has_met(item_id) and not self.learner.is_open(item_id)

        for it in self.cur.items:
            if not usable(it.id):
                continue
            if (it.kind == "phrase" or (it.kind == "vocab" and it.word_count >= 2)) and not it.target_m:
                counts = it.counts or (self.cur.by_id[it.instance_of].counts if it.instance_of in self.cur.by_id else "")
                if counts:
                    # a part is said in the sentence it was taught in («Ég vil herbergi fyrir tvær nætur.»), never bare (G14)
                    whole = self.learner.learned_wholes.get(it.id) if it.kind == "vocab" else None
                    if whole and whole.get("answer") and not self.usual_line(whole["answer"]):
                        continue  # #631: a sentence taught before the trust check that it refuses is not said again, and the part is not said bare
                    sentence, meaning = (whole["answer"], whole.get("meaning") or it.spoken_meaning) if whole and whole.get("answer") else (it.target, it.spoken_meaning)
                    out.append((sentence, meaning, noun_gender(self.cur, counts), [it.id], None))
            elif it.kind == "construction" and it.counts and len(it.slots) == 1:
                ((slot, tag),) = it.slots.items()
                for f in self.cur.items_with_tag(tag, it):
                    # one is left to the phrases: a price says «þúsund krónur», not «eitt þúsund krónur»
                    if value_of(f.target.strip(".?!")) in (None, 1) or not usable(f.id):
                        continue
                    gender, sentence = b._filled(it, {slot: f})
                    out.append((sentence, self.cur.resolve_slots(it, {slot: f})[1], noun_gender(self.cur, it.counts), [it.id, f.id], gender))
        return out

    def recombine_or_instead(self, item: Item) -> str:
        """Issue #105: recombine only when it can make a sentence not yet heard this lesson.
        Otherwise practise the item at the hardest stage it already reached today (or
        ``meaning``), so stages never go down within a lesson; if it already did recombine
        today, its situation when usable, else a meaning recall: never replay a line under a
        "make a sentence" prompt, but never drop the recall either. Repeating an item in a
        lesson is fine (owner, lesson 12 feedback): dropping it left new items unheard from
        the third minute to the end. "impossible" (no known fills) keeps the builder's own
        fallback."""
        if self.builder.recombine_status(item) != "heard":
            return "recombine"
        ladder = self.ladder(item)
        today = [s for s in self.exposures.get(item.id, []) if s in ladder and s != "intro"]
        instead = max(today + ["meaning"], key=lambda s: stage_index(ladder, s))
        if stage_index(ladder, instead) < stage_index(ladder, "recombine"):
            return instead
        if "situation" in ladder and stage_index(ladder, "situation") > stage_index(ladder, instead) and self.builder.situation_usable(item):
            return "situation"
        return "meaning"

    def below_dialogue(self, item: Item) -> str:
        """The hardest non-dialogue stage for an item (used when no dialogue fits right now)."""
        ladder = [s for s in self.ladder(item) if s != "dialogue"]
        return ladder[-1] if ladder else "meaning"

    def eligible_dialogue(self, prefer_item: Item | None = None) -> Dialogue | None:
        limit = self.cfg.max_dialogues if self.cfg.max_dialogues is not None else max(2, int(self.cfg.minutes // 10))
        if len(self.dialogues_played) >= limit:
            return None
        cands = []
        for d in self.cur.dialogues:
            if d.id in self.dialogues_played:
                continue
            if not all(self.learner.knows(i) or i in self.builder.in_lesson for i in d.required_items):
                continue
            if prefer_item and prefer_item.id not in d.required_items:
                continue
            if self._dialogue_resting(d) or self._dialogue_familiar(d):
                continue
            if self.repeats_scene(d):
                continue
            times = self.learner.dialogues_done.get(d.id, 0)
            cands.append((times, d))
        if not cands:
            return None
        cands.sort(key=lambda t: t[0])
        least = [d for t, d in cands if t == cands[0][0]]
        return self.rng.choice(least)

    def repeats_scene(self, d: Dialogue) -> bool:
        """Two or more of the dialogue's learner lines are each a different line of the level the lesson plays: a dialogue turn
        says a level turn when the item it expects is one that turn asks, or its literal line is that turn's. The scene's exchange
        already says them; the dialogue would say them again in another setting (lesson 34 of the lesson-33 replay: «kynning»,
        Anna from Akureyri, two minutes before small talk 1, whose Anna is from Akureyri too). One shared line («Takk.») is not a
        repeat, and neither is one level turn said by two dialogue turns (review of #384: supermarket 2's «Nei, takk.» against
        «kaffihus»'s «Nei, takk.» and «Takk.»): each dialogue turn is paired with a level turn of its own."""
        if not self.scene_turns:
            return False

        def says(t, s) -> bool:
            lines = {_norm_utterance(s.say)} | ({_norm_utterance(s.say_m)} if s.say_m else set())
            return bool((t.expect and t.expect in s.items) or (t.expect_text and _norm_utterance(t.expect_text) in lines))

        options = [[k for k, s in enumerate(self.scene_turns) if says(t, s)] for t in d.turns]
        paired: dict[int, int] = {}  # level turn → dialogue turn (a bipartite matching: each level turn counted once)

        def pair(j: int, seen: set[int]) -> bool:
            for k in options[j]:
                if k not in seen:
                    seen.add(k)
                    if k not in paired or pair(paired[k], seen):
                        paired[k] = j
                        return True
            return False

        return sum(pair(j, set()) for j in range(len(d.turns)) if options[j]) >= 2

    def embed_source(self, item: Item) -> Item | None:
        """The item ``item`` is taken out of, when it is introduced inside an easy sentence, not
        on its own (#149, lesson 13 feedback: «opið», «miða»… came back as single words long after
        the learner could say the phrase that holds them): a vocab word with a slot to go in
        (``embed`` finds the sentence) whose words sit inside another item the learner has met
        (and hasn't failed), or met earlier this lesson, and that wasn't embedded before. The
        shortest such item, so "you know it" is as easy to hear as it can be. None otherwise."""
        if item.kind != "vocab" or not item.tags:
            return None
        if item.id in self.learner.embedded or item.id in self.learner.embed_failed or self.learner.has_met(item.id):
            return None
        words = wholes.words(item.target)
        if not words:
            return None
        found: list[tuple[int, Item]] = []
        for whole in self.cur.items:
            if whole.id == item.id or whole.kind not in ("phrase", "vocab"):
                continue
            if not (whole.id in self.builder.in_lesson or (self.learner.has_met(whole.id) and not self.learner.is_open(whole.id))):
                continue
            ww = wholes.words(whole.target)
            if wholes.holds(ww, words, longer=True):
                found.append((len(ww), whole))
        return min(found, key=lambda t: t[0])[1] if found else None

    def phrase_first(self, item: Item, queued: set[str] | frozenset[str] = frozenset()) -> Item | None:
        """The phrase a new part is introduced inside when no construction takes it (#262: «klósettið» in «Hvar er klósettið?»): the shortest phrase that holds the
        part's words, that the learner has not met and the lesson does not have, whose other words are known but for one and whose prerequisites are
        available. The phrase comes in first, as a new item of the lesson, and the part after it, inside it. None when the part is introduced as usual (a
        sentence it can be embedded in already exists, or a construction is its whole, or no phrase fits)."""
        if item.kind != "vocab" or item.variant_of or item.target_m or self.learner.has_met(item.id) or item.id in self.learner.embed_failed:
            return None
        if self.embed_source(item) is not None or self.builder.whole_home(item) is not None:
            return None
        known = self.builder._known_words()
        part_words = {w.lower() for w in _WORD_RE.findall(item.target)}
        for phrase in self.candidate_wholes(item):
            if self.learner.has_met(phrase.id) or phrase.id in self.learner.embedded or phrase.id in self.learner.embed_failed or phrase.id in self.builder.in_lesson:
                continue
            others = {w.lower() for w in _WORD_RE.findall(phrase.target)} - part_words - known
            # a prerequisite that is itself a new item of this lesson comes after the phrase, out of it (hundrað and krónur in «Hundrað krónur, takk.»)
            if len(others) <= 1 and all(p == item.id or self.learner.knows(p) or p in self.builder.in_lesson or p in queued for p in phrase.prereqs):
                return phrase
        return None

    def frame_first(self, item: Item, queue: list[Item]) -> tuple[Item, str] | None:
        """The pattern of this lesson's queue that a new part is introduced inside (#262: «matseðilinn» in «Get ég fengið matseðilinn?»), with the slot it
        fills: a construction still to come whose slot takes the part and whose other prerequisites are available. Its worked example is made of the part,
        so the pattern comes first and the part is taken out of the sentence just heard. None when the part has a whole already (a sentence it can be in
        now, a phrase, an embed) or no such pattern is queued. A form of a known noun («bankanum» of «bankinn», #270) counts as a part: with the frame
        still to come and two of its words new (no ``whole_home``), it was said and asked alone (review of #368)."""
        if item.kind != "vocab" or (item.variant_of and not item.noun) or item.target_m or self.learner.has_met(item.id) or item.id in self.learner.embed_failed:
            return None

        def frames(named_only: bool):
            for c in queue:
                if c.kind != "construction" or not c.slots or self.learner.has_met(c.id) or c.id in self.learner.embedded:
                    continue
                if named_only and item.id not in {**c.example, **c.situation_fill}.values():
                    continue
                slot = next((sl for sl, tag in c.slots.items() if self.cur.takes(tag, c, item)), None)
                if slot is None or len(c.slots) != 1:
                    continue
                if all(p == item.id or self.learner.knows(p) or p in self.builder.in_lesson for p in c.prereqs):
                    yield c, slot

        if self.embed_source(item) is not None or self.builder.phrase_home(item) is not None:
            return None
        home = self.builder.whole_home(item)
        if home is not None:
            # a pattern of this lesson whose example is the part comes first where the part's sentence would be another frame: the part is taught
            # in the one frame the lesson teaches, not also in a second one with the same form («mjólk» in «Eruð þið með mjólk?», not «Áttu mjólk?»)
            named = next(frames(named_only=True), None)
            return named if named is not None and named[0].id != home[0].id else None
        return next(frames(named_only=False), None)

    def _repeated_new_sentences(self, sc: Script, introduced: list[Item], limit: int = 3) -> dict[str, int]:
        """#311, the daily read: a phrase new today and linked to a pattern (``instance_of``: the #311 case; an ordinary new phrase may be asked five times or more,
        §9 "Identical sentences") that the lesson asked as the same sentence in more than ``limit`` exercises (an answer segment per exercise), {item id: exercises}."""
        asked: Counter[str] = Counter()
        for ex in sc.exercises:
            for text in {_norm_utterance(g.text or "") for g in sc.segments if g.exercise == ex.index and g.type == "answer"}:
                asked[text] += 1
        return {i.id: asked[_norm_utterance(i.target)] for i in introduced if i.kind == "phrase" and i.instance_of and asked[_norm_utterance(i.target)] > limit}

    def filler_taught_today(self, item: Item) -> tuple[Item, dict[str, Item]] | None:
        """#311 follow-up (lesson 26, «Get ég fengið reikninginn?»): the word of a linked phrase was introduced today, inside this very phrase as its whole
        (#262: a part comes with the phrase that holds it), so the phrase is not new any more: introduced again as «Something new» two minutes later it was heard
        twice and laddered. (pattern, fillers) when the pattern is available, every filler is known or taught today and at least one was taught today; else None."""
        if item.kind != "phrase" or not item.instance_of or not item.instance_fill or item.instance_form or self.learner.has_met(item.id) or item.id in self.learner.embed_failed:
            return None
        pattern = self.cur.by_id.get(item.instance_of)
        if pattern is None or not (self.builder._frame_available(pattern.id) or pattern.id in self.builder.in_lesson):
            return None
        fills = {slot: self.cur.by_id[ref] for slot, ref in item.instance_fill.items()}
        today = [f for f in fills.values() if f.id in self.builder.in_lesson or f.id in self.embedded]
        if not today or not all(self.learner.knows(f.id) or f in today for f in fills.values()):
            return None
        return pattern, fills

    def new_filler_of(self, item: Item) -> Item | None:
        """#311: the new word of a fixed phrase that is a sentence of a pattern the learner knows («Ég þarf úlpu.» of «Ég þarf {thing}.», `úlpu` not met yet): the one
        vocab filler of ``instance_fill`` the learner has not met, when the pattern and every other filler are known. None otherwise. The word is then taught as a
        word (in the pattern, or another frame that takes it), not the phrase as a sentence with a ladder of its own."""
        if item.kind != "phrase" or not item.instance_of or not item.instance_fill or item.instance_form or self.learner.has_met(item.id):
            return None
        pattern = self.cur.by_id.get(item.instance_of)
        if pattern is None or item.id in self.learner.embed_failed or not (self.learner.knows(pattern.id) or self.builder._frame_available(pattern.id)):
            return None  # the weaker test of #206, not the owner's «known» of #192: the word still gets its own full introduction, so this only decides which sentences it is practised in (#316 review)
        fills = [self.cur.by_id[ref] for ref in item.instance_fill.values()]
        new = [f for f in fills if not self.learner.knows(f.id) and f.id not in self.builder.in_lesson and f.id not in self.embedded]
        if len(new) != 1 or new[0].kind != "vocab" or new[0].variant_of or new[0].target_m or self.learner.has_met(new[0].id):
            return None
        return new[0]

    def pattern_instance_of(self, item: Item) -> tuple[Item, dict[str, Item]] | None:
        """(pattern, fillers) when ``item`` is a fixed phrase that is an instance of a pattern the learner *knows* with fillers
        they all know (#192, the owner's decision after lesson 18: «known»; #206 uses the weaker ``_frame_available``), and the
        phrase is neither met nor failed when heard inside a sentence: it then comes in as a sentence of its pattern, not as a
        new item. None otherwise: the introduction is as usual."""
        if item.kind != "phrase" or not item.instance_of or not item.instance_fill:
            return None
        pattern = self.cur.by_id.get(item.instance_of)
        if pattern is None or item.id in self.learner.embed_failed or self.learner.has_met(item.id):
            return None
        fills = {slot: self.cur.by_id[ref] for slot, ref in item.instance_fill.items()}
        # a form of a pattern (#280) also follows the plain sentence taught earlier in this lesson, not only one known from before
        said = (lambda i: self.learner.knows(i) or i in self.builder.in_lesson or i in self.embedded) if item.instance_form else self.learner.knows
        if not (said(pattern.id) and all(said(f.id) for f in fills.values())):
            return None
        return pattern, fills

    def containing_items(self, item: Item) -> list[Item]:
        """Phrases and words the learner can say (known, or introduced or practised earlier this lesson, not
        open) whose words contain ``item``'s words in order, the shortest first: a sentence the
        part can be practised in when no pattern takes it («Hvenær?» in «Hvenær leggjum við af
        stað?»). Not one the trust check refuses (#631: «hvar» in «Hvar er rútustöðin?»)."""
        words = [w.lower() for w in _WORD_RE.findall(item.target)]
        if not words:
            return []
        found: list[tuple[int, Item]] = []
        for whole in self.cur.items:
            if whole.id == item.id or whole.kind not in ("phrase", "vocab") or whole.target_m:
                continue
            if not (self.builder._available(whole.id) or whole.id in self.exposures) or self.learner.is_open(whole.id) or not self.usual_item(whole):
                continue
            ww = [w.lower() for w in _WORD_RE.findall(whole.target)]
            if len(ww) > len(words) and any(ww[k : k + len(words)] == words for k in range(len(ww) - len(words) + 1)):
                if NEGATION & (set(ww) - set(words)):
                    continue  # «Ég skil ekki.» says the opposite of «Ég skil.»: no holder of it
                found.append((len(ww), whole))
        return [w for _, w in sorted(found, key=lambda t: (t[0], t[1].id))]

    def taught_today(self, item_id: str) -> bool:
        """Introduced earlier in this lesson, by its own introduction (``builder.in_lesson``) or inside a sentence (``embedded``: a linked
        phrase said as a sentence of its pattern, a part heard in a known pattern's sentence). Review of #365: an embedded «Get ég fengið
        reikninginn?» was still only heard in the exchange's late play."""
        return item_id in self.builder.in_lesson or item_id in self.embedded

    def can_say_item(self, item_id: str, practised: bool = True) -> bool:
        """Whether the learner can say an item now (#179): met and not open, or (``practised``)
        practised or taught earlier this lesson (``taught_today``). ``knows()`` is a scheduling notion (two
        durable recalls), not "can produce"."""
        if practised and (self.taught_today(item_id) or item_id in self.exposures):
            return True
        return self.learner.has_met(item_id) and not self.learner.is_open(item_id)

    def _say_chunks(self, practised: bool) -> set[tuple[str, ...]]:
        """The word chunks the learner can say (#179): a sayable item's target, a sayable construction's
        fixed text between its slots («Það kostar»). Cached while the lesson's practice is unchanged."""
        key = (practised, len(self.exposures), len(self.builder.in_lesson), len(self.embedded), len(self.learner.items))
        if self._chunk_cache is not None and self._chunk_cache[0] == key:
            return self._chunk_cache[1]
        chunks: set[tuple[str, ...]] = set()
        for it in self.cur.items:
            if not self.can_say_item(it.id, practised):
                continue
            texts = re.split(r"\{[^}]*\}", it.target) if it.kind == "construction" else [it.target]
            for text in texts:
                words = tuple(w.lower() for w in _WORD_RE.findall(text))
                if words:
                    chunks.add(words)
        self._chunk_cache = (key, chunks)
        return chunks

    def can_say_turn(self, turn, practised: bool = True) -> bool:
        """Whether the learner can say a dialogue turn's line (#179): its item (and its fills) can be
        said, or, for a construction turn, the filled line is covered, in order, by chunks they can say
        («Það kostar | fimm | þúsund krónur.»: «Það kostar {price}.», «fimm» and «þúsund krónur»). A line
        with any word outside what they can say is not sayable."""
        if not turn.expect:
            return True
        item = self.cur.by_id[turn.expect]
        fills = {s: self.cur.by_id[f] for s, f in turn.expect_fill.items()}
        text = self.cur.resolve_slots(item, fills)[0] if item.kind == "construction" else item.target
        return self.can_say_line([item.id, *(f.id for f in fills.values())], text, practised)

    def can_say_line(self, items, text: str, practised: bool = True) -> bool:
        """The one policy on whether a line can be said, whichever play mode asks (#263 review): every item of it can be said; or, when a construction is
        among them, its filled line is covered by chunks the learner can say. A phrase or a word is a unit with its own introduction: pieces
        that happen to cover it do not make it sayable, in a dialogue or in a theme alike. A phrase that is an instance of a pattern the learner can
        say, with fills they can say (``says_as_instance``), is not pieces: it is that pattern's sentence (#265, lesson 61: «Hvar er
        morgunmaturinn?», asked in the written review for «morgunmaturinn», was heard in the hotel's fourth level)."""
        ids = [i for i in items if i in self.cur.by_id]
        if ids and all(self.can_say_item(i, practised) or self.says_as_instance(i, practised) for i in ids):
            return True
        if not text or not any(self.cur.by_id[i].kind == "construction" for i in ids):
            return False
        return self._covered(text, practised)

    def says_as_instance(self, item_id: str, practised: bool = True) -> bool:
        """Whether a phrase is the sentence of a pattern the learner can say with fills they can say (``instance_of``, ``instance_fill``): «Hvar er
        morgunmaturinn?» is «Hvar er {place}?» with «morgunmaturinn». A form of a pattern (``instance_form``, #280) changes the pattern's words, so it is
        not one: it keeps its own introduction."""
        item = self.cur.by_id.get(item_id)
        if item is None or item.kind != "phrase" or not item.instance_of or not item.instance_fill or item.instance_form:
            return False
        if item.instance_of not in self.cur.by_id or not self.can_say_item(item.instance_of, practised):
            return False
        return all(f in self.cur.by_id and self.can_say_item(f, practised) for f in item.instance_fill.values())

    def _covered(self, text: str, practised: bool = True) -> bool:
        """Whether ``text`` is covered, in order, by chunks the learner can say."""
        words = tuple(w.lower() for w in _WORD_RE.findall(text))
        chunks = self._say_chunks(practised)
        longest = max((len(c) for c in chunks), default=0)
        reach = [True] + [False] * len(words)  # reach[k]: the first k words are covered
        for k in range(len(words)):
            if reach[k]:
                for n in range(1, min(longest, len(words) - k) + 1):
                    if words[k : k + n] in chunks:
                        reach[k + n] = True
        return reach[len(words)]

    def can_say_part(self, turn) -> bool:
        """Whether the learner can say *some* of a turn's line (#183 tried), judged at word level: a word of the
        line occurs in a line they can say («þarf» from «Ég þarf hjálp.», «ég» from «Ég er frá Japan.»). The
        words of a whole known line almost never sit inside another line, so chunks would never fire. A turn with
        no such word stays heard only."""
        if not turn.expect:
            return False
        item = self.cur.by_id[turn.expect]
        fills = {s: self.cur.by_id[f] for s, f in turn.expect_fill.items()}
        line = self.cur.resolve_slots(item, fills)[0] if item.kind == "construction" else item.target
        known = {w for chunk in self._say_chunks(True) for w in chunk}
        return any(w.lower() in known for w in _WORD_RE.findall(line))

    def reply_familiarity(self, ids: list[str], text: str, literal: bool) -> tuple[list[str], bool]:
        """A learner's line's items and whether the learner has said it before (#272), for its reply pause: one rule (``lines.familiarity``),
        decided here beside ``line_role`` (#281 finding 2), and handed to ``Builder.dialogue`` through ``Builder.familiarity``."""
        return familiarity(self.cur, self.learner, ids, text, literal)

    def line_role(self, items, turn=None, text: str = "") -> str:
        """The one decision on a learner's line in every play mode (#263, step 1 of #265): ``"ask"`` or ``"hear"``. A line is asked when the learner can
        say it, or every item in it is met or taught earlier in this lesson (an open item being repaired, #199); else it is heard with its meaning (#240:
        a line never taught is never asked). *Can say* is judged on the expression itself, whichever the caller: a dialogue ``turn`` (``can_say_turn``),
        or a theme turn's ``items`` and ``text``; both go through ``can_say_line``. A dialogue turn with no item
        to name is a literal, asked."""
        if turn is not None:
            if not turn.expect:
                return "ask"
            if self.can_say_turn(turn):
                return "ask"
        elif self.can_say_line(items, text):
            return "ask"
        return "ask" if all(self.learner.has_met(i) or self.taught_today(i) for i in items) else "hear"

    def known_set_reply(self, items, text: str) -> bool:
        """#416, a limited exception to "sayable → asked" (#263, LD §9 "Parts against utterances"): a learner line of an exchange played
        again that is a set reply the learner plainly knows is voiced, not asked. It is one: every item of it a set reply (``Item.set_reply``:
        a thanks, a yes, a no; a line that does the scene's work, «Vatn, takk.», «Til hægri?», is never one) and ``set_reply_words`` words at
        most; every item learned (two recalls at a due date, ``is_learned``), not reported hard or hesitated or open (``hard_items``), not taught
        today; and not due for review unless already asked in this lesson (a due reply keeps one ask, its review)."""
        if self.cfg.set_reply_words <= 0 or not items or len(_WORD_RE.findall(text)) > self.cfg.set_reply_words:
            return False
        hard = set(self.hard_items())
        for i in items:
            st = self.learner.items.get(i)
            if i not in self.cur.by_id or not self.cur.by_id[i].set_reply or st is None or not st.is_learned or i in hard or self.taught_today(i):
                return False
            if i not in self.exposures and st.due and st.due <= self.today.isoformat():
                return False
        return True

    def voiced_replies(self, you: list, heard: set[int]) -> set[int]:
        """#416: the learner's turns of an exchange played again that are voiced (``known_set_reply``), not those already heard. ``you``: a theme
        level's learner turns, or ``(items, text)`` pairs (an authored dialogue's turns, ``dialogue_turn_reply``). A play that would then ask
        nothing keeps them asked: its opening tells the learner to answer when told what to say."""
        pairs = [t if isinstance(t, tuple) else (t.items, t.say) for t in you]
        voiced = {k for k, (items, text) in enumerate(pairs) if k not in heard and items and self.known_set_reply(items, text)}
        return voiced if len(voiced) + len(heard) < len(pairs) else set()

    def dialogue_turn_reply(self, turn) -> tuple[list[str], str]:
        """An authored dialogue turn as ``(items, text)`` for ``known_set_reply`` (#416, lesson 40: `kynning` and `kaffihus` asked «Takk.»): the
        item it expects and its fills, or, for a literal line («Nei, takk.»), the set reply whose target it is; no items otherwise."""
        if turn.expect:
            item = self.cur.by_id.get(turn.expect)
            return [turn.expect, *turn.expect_fill.values()], item.target if item else ""
        text = turn.expect_text or ""
        replies = {_norm_utterance(i.target): i.id for i in self.cur.items if i.set_reply}
        whole = replies.get(_norm_utterance(text))
        if whole is not None and self.learner.has_met(whole):
            return [whole], text
        # word by word, as a theme's literal line names them («Nei, takk.»: «nei», «takk»), when the phrase itself was never met
        words = [replies.get(w) for w in _words(text, lower=True)]
        return ([w for w in words if w] if words and all(words) else []), text

    def classify_turns(self, dlg: Dialogue) -> tuple[set[str], set[str]]:
        """The turns of a listening dialogue that the learner can't say in full: ``(nothing sayable, partly sayable)``
        as sets of turn items. A turn they can say in full, or whose items are all met (an open item being repaired),
        is in neither. Since #240 a listening scene hears both kinds (``_play_listening``); the split is kept for the
        daily read and for #183's tried lines elsewhere."""
        heard: set[str] = set()
        tried: set[str] = set()
        for t in dlg.turns:
            if self.line_role([t.expect, *t.expect_fill.values()], t) == "ask":
                continue
            (tried if self.can_say_part(t) else heard).add(t.expect)
        return heard, tried

    def listening_dialogue(self) -> tuple[Dialogue, set[str]] | None:
        """A dialogue to play as listening: one or two of its lines short (``listening_missing_max``),
        not played this lesson, not heard as listening within ``listening_rest_lessons``. A line
        is short when the learner can't say it (``can_say_turn``, #179), not when ``knows()`` says
        so. With none short, the dialogue is an ordinary one (an empty ``missing``): played with
        its pauses, and not counted against the listening rest. The one with the fewest missing
        wins, then the one least often practised."""
        now = self.learner.next_lesson_number()
        cands = []
        for d in self.cur.dialogues:
            if d.id in self.dialogues_played or d.id in self.dialogues_listened or self.repeats_scene(d) or self._dialogue_familiar(d):
                continue
            # the required items the learner can't say, less those of a turn whose line they can say
            missing = {i for i in d.required_items if not self.can_say_item(i)}
            for t in d.turns:
                if t.expect and missing and self.can_say_turn(t):
                    missing -= {t.expect, *t.expect_fill.values()}
            if len(missing) > self.cfg.listening_missing_max:
                continue
            if not missing:
                # an ordinary dialogue; the regular route takes it when every item is known
                if (
                    self._dialogue_resting(d)
                    or all(self.learner.knows(i) or i in self.builder.in_lesson for i in d.required_items)
                    or not all(self.can_say_turn(t, practised=False) for t in d.turns)
                    or not all(self.can_say_item(i, practised=False) for i in d.requires)
                ):
                    continue
            else:
                if len(self.dialogues_listened) >= self.cfg.max_listening_dialogues:
                    continue
                last = next((l["number"] for l in reversed(self.learner.lessons) if d.id in l.get("dialogues_listened", [])), None)
                if last is not None and now - last <= self.cfg.listening_rest_lessons:
                    continue
            cands.append((len(missing), self.learner.dialogues_done.get(d.id, 0), d.id, d, missing))
        if not cands:
            return None
        best = min(c[:2] for c in cands)
        d, missing = self.rng.choice([(c[3], c[4]) for c in cands if c[:2] == best])
        return d, missing

    def _untaught_turns(self, you: list) -> set[int]:
        """The learner's turns of a theme level with an item never met: those are heard, not asked (#240, the owner: a line
        never taught can't be said at all). An open item is met: the learner is repairing it, so its line is asked (#199)."""
        return {k for k, t in enumerate(you) if self.line_role(t.items, text=t.say) == "hear"}

    def ready_level(self, coming: set[str] | frozenset = frozenset(), exclude: set[str] | frozenset = frozenset()) -> tuple | None:
        """The level ready to be played for the first time that ``pick_theme`` chooses first, as (theme, level, the learner's turns only heard),
        or None; a theme in ``exclude`` is passed over (#327: the lesson's second new level is another theme's)."""
        rank = {sid: n for n, sid in enumerate(self.cfg.theme_scenarios)}
        best = None
        for order, theme in enumerate(self.cfg.themes):
            if theme.id in exclude:
                continue
            level = self.learner.themes_done.get(theme.id, 0)
            while level < len(theme.levels) and not self.usual_level(theme, level):
                level += 1  # the trust check: a level with a line no Icelandic text has the words of is passed over
            if level >= len(theme.levels) or (theme.scenario not in rank and not self.cfg.play_unranked):
                continue
            you = [t for t in theme.levels[level].turns if t.who == "you"]
            untaught = self._untaught_turns(you)
            waiting = {k for k in untaught if all(self.learner.has_met(i) or self.taught_today(i) or i in coming for i in you[k].items)}
            # a quarter of the turns may be heard, and one in a level of three or more (#327: on the lesson-36 replay, lesson 40 taught two of small talk 4's
            # three lines and the third the next day, so the level waited and the café was played again over today's lines)
            if len(untaught - waiting) > max((1 - self.cfg.theme_ready) * len(you), 1 if len(you) >= self.cfg.theme_heard_one else 0):
                continue
            # a level whose lines this lesson teaches comes first (#327): another ready level, all of it known, would leave today's lines without
            # their scene (lesson 40 of the lesson-33 replay: café 4, rank A4, over small talk 4, whose lines that lesson taught)
            key = (not waiting, level, rank.get(theme.scenario, len(rank)), order)
            if best is None or key < best[0]:
                best = (key, theme, level, untaught)
        return best[1:] if best is not None else None

    def pick_theme(self, coming: set[str] | frozenset = frozenset()) -> tuple | None:
        """The lesson's theme, its level (0-based) and the learner's turns of it that are only heard (#149 1b-ii, #240).
        Among the themes whose next level the learner can say in all but a quarter of their turns, or all but one in a level of three or more
        (``theme_ready``, ``theme_heard_one``; every item
        of a turn met and not open), a level whose lines this lesson teaches comes first (#327, below), then the lowest level
        not yet played, then the trip profile's boosted scenarios, Tier A, Tier B, in file order. A turn with an item they lack is *heard*, as in a listening
        scene (#183).

        When no next level is ready the lesson still has a theme (#149 step 1, the owner's decision: the theme comes
        first): the last level already played of the highest-ranked theme that has rested ``theme_rest_lessons`` lessons,
        else the one that rested longest (which can be a theme played two lessons ago when none has rested enough), played
        again: its partner lines are not translated, and its early play says only partner wordings already heard with their meaning. None only when no level
        was ever played and none is ready (a first lesson).

        ``coming`` (#327): the items this lesson has queued to introduce. A turn whose missing items are all coming counts as one the learner
        can say for readiness: the level is played in the lesson that teaches its lines, heard in the early play and asked in the late one,
        once they are taught (``play_theme``), instead of in a later lesson whose own new material is another scene's. The turns returned as
        heard are still those with an item not met yet."""
        best = self.ready_level(coming)
        if best is not None:
            return best
        rank = {sid: n for n, sid in enumerate(self.cfg.theme_scenarios)}
        now = self.learner.next_lesson_number()
        if self.themes_exhausted():
            weakest = self._weakest_played_level(rank, now)
            if weakest is not None:
                theme, level = weakest
                you = [t for t in theme.levels[level].turns if t.who == "you"]
                return theme, level, self._untaught_turns(you)
        again = None
        for order, theme in enumerate(self.cfg.themes):
            done = min(self.learner.themes_done.get(theme.id, 0), len(theme.levels))
            while done >= 1 and not self.usual_level(theme, done - 1):
                done -= 1  # the trust check: the last level played that it lets play again
            if done < 1 or theme.scenario not in rank:
                continue
            since = now - self.learner.themes_last.get(theme.id, 0)
            rested = since >= self.cfg.theme_rest_lessons
            # #327: the scene the day's new material belongs to is played again even before the rest is over (not the lesson just before)
            matched = self.day_topic is not None and self.day_topic in theme.topics and since >= self.cfg.theme_match_rest
            key = (not matched, not rested, rank[theme.scenario] if rested else -since, order)
            if again is None or key < again[0]:
                again = (key, theme, done - 1)
        if again is None:
            return None
        _, theme, level = again
        you = [t for t in theme.levels[level].turns if t.who == "you"]
        return theme, level, self._untaught_turns(you)

    def item_weak(self, item_id: str) -> bool:
        """#759 option 2: an item the learner holds least well: open (its latest outcome a failure), reported hard, hesitated at its latest ask, or
        with an ease fallen below the starting one (failures lower it, recalls at a real gap raise it)."""
        st = self.learner.items.get(item_id)
        if st is None:
            return False
        return self.learner.is_open(item_id) or bool(st.reported_hard) or st.last_outcome == "hesitated" or st.ease < ItemState().ease

    def level_weakness(self, theme, n: int) -> int:
        """How many of the items a level's learner lines say are weak (``item_weak``)."""
        return sum(self.item_weak(i) for i in theme.levels[n].items)

    def _weakest_played_level(self, rank: dict, now: int) -> tuple | None:
        """#759 option 2 (the owner, 2026-12-17: «as recommended»): once every ranked theme has played all its levels, no new level is left
        to bring new material, and the lesson's scene is one played before: the level that says the most of the learner's weak items, then the
        one played longest ago, so what is left of the course goes to what the learner holds least well, in its scene. A level, or a theme,
        played in the last ``weak_level_rest`` lessons waits, whether or not it holds a weak item (review of #782: with the only weak level
        resting, the usual replay order took its theme again three lessons on). A theme that plays the day's topic comes first, after
        ``theme_match_rest`` (#327). None only when nothing has rested that long."""
        best = None
        for order, theme in enumerate(self.cfg.themes):
            if theme.scenario not in rank:
                continue
            since = now - self.learner.themes_last.get(theme.id, 0)
            # #327: the scene of the day's new material comes first, after its own shorter rest, as in the usual replay order
            matched = self.day_topic is not None and self.day_topic in theme.topics and since >= self.cfg.theme_match_rest
            if not matched and since < max(self.cfg.theme_rest_lessons, self.cfg.weak_level_rest):
                continue
            for n in range(min(self.learner.themes_done.get(theme.id, 0), len(theme.levels))):
                if not self.usual_level(theme, n) or now - self.learner.levels_last.get(f"{theme.id}:{n + 1}", 0) < self.cfg.weak_level_rest:
                    continue
                key = (not matched, -self.level_weakness(theme, n), self.learner.levels_last.get(f"{theme.id}:{n + 1}", -1), order, n)
                if best is None or key < best[0]:
                    best = (key, theme, n)
        return None if best is None else (best[1], best[2])

    def _bonus_review(self) -> list[dict]:
        """Up to ``max_bonus_questions`` of the lines tried this lesson, as bonus questions for the next review
        (#183): the lines of the trip ordering's items first, then the most recent. A bonus question may be
        said (it then counts) and costs nothing when it isn't."""
        trip = set(self.cfg.priority)
        order = sorted(enumerate(self.listening_tried), key=lambda t: (not set(t[1]["items"]) & trip, -t[0]))
        return [
            {"items": list(t["items"]), "prompt": t["prompt"], "answer": t["answer"], "stage": "bonus", "bonus": True}
            for _, t in order[: self.cfg.max_bonus_questions]
        ]

    def _dialogue_familiar(self, d: Dialogue) -> bool:
        """#416, lesson 53 (the owner: retire the whole replay and keep single lines): a fixed dialogue played in full
        ``dialogue_full_play_limit`` times does not return, whatever the state of its items.

        Earlier encounters grow one turn at a time, so those partial plays do not count toward the limit. An item of it that is due, failed or
        reported hard is practised as a line of its own (the review, the open items, a hard item's connections), not by playing the script again:
        lesson 53 played three such scripts whole, for the fifth, sixth and seventh time, in its first thirteen minutes.
        """
        if any(key in self.learner.levels_last for key in d.superseded_by):
            return True  # the owner, 2026-11-19: a theme level that plays its scene, its partner lines varying, has played
        if not self.usual_dialogue(d):
            return True  # the trust check: a line of it has a pair of words no Icelandic text has, so it is not played again
        limit = self.cfg.dialogue_full_play_limit
        return limit > 0 and self._dialogue_whole_plays(d) >= limit

    def _dialogue_whole_plays(self, d: Dialogue) -> int:
        """How often ``d`` was played whole: ``LearnerState.dialogues_whole``; for a dialogue played before that was recorded, its plays less
        the ones that grew it a turn at a time (#416's count)."""
        if d.id in self.learner.dialogues_whole:
            return self.learner.dialogues_whole[d.id]
        return max(0, self.learner.dialogues_done.get(d.id, 0) - max(0, len(d.turns) - self.cfg.dialogue_first_turns))

    def _dialogue_resting(self, d: Dialogue) -> bool:
        """Heard in full at its last encounter, and that was fewer than
        ``dialogue_rest_lessons`` lessons ago."""
        times = self.learner.dialogues_done.get(d.id, 0)
        if not times or self.cfg.dialogue_first_turns + times - 1 < len(d.turns):
            return False  # new, or still growing
        last = next((l["number"] for l in reversed(self.learner.lessons) if d.id in l.get("dialogues", [])), None)
        return last is not None and self.learner.next_lesson_number() - last <= self.cfg.dialogue_rest_lessons

    # -------------------------------------------------------------- recording

    def _record(self, primary: list[str], stage: str, all_ids: list[str]) -> None:
        for i in primary:
            self.exposures.setdefault(i, []).append(stage)
        for i in all_ids:
            if i not in primary:
                self.support[i] = self.support.get(i, 0) + 1

    # ------------------------------------------------------------------ build

    def build(self) -> Script:
        """The lesson. A lesson that took a last-resort extra (a cheap construction beyond the limit, a variant) after a long
        idle stretch is built again with those extras known (``PlanConfig.planned_extras``), so the idle stretch takes them
        when it starts instead of at the very end: the same items, spread over the lesson (#187). A lesson that never runs
        idle takes no extra, so it is built once."""
        sc = self._build()
        planned = list(self.cfg.planned_extras)
        for _ in range(2):
            new = [i for i in self._extras_taken if i not in planned]
            if not new:
                break  # the rebuild took only the extras it was told of: it is the lesson
            planned += new
            again = Planner(self.cur, self.learner, self.prompts, self.timing, dataclasses.replace(self.cfg, planned_extras=planned), today=self.today)
            sc = again._build()
            self.__dict__.update(again.__dict__)
        return sc

    # #281 finding 1 (one decision, one place): what a lesson asks a part in, and how often a sentence was asked, read from the builder and the script
    # alone, so the build loop's steps share one answer and each can be tested on its own

    def part_whole(self, b: Builder, item: Item) -> dict | None:
        """The sentence a noun is asked in: the one it was taught in today, else the one it was taught in before (``learned_wholes``), else a construction or
        phrase the learner has that holds it (``review_wholes.whole_for``, the rule the written review uses); a sentence the trust check refuses is passed
        over for the next one (#631)."""
        met = {i for i in self.cur.by_id if self.learner.has_met(i) or i in b.in_lesson}
        taught = b.wholes_taught.get(item.id) or self.learner.learned_wholes.get(item.id)
        return whole_for(self.cur, item, met, self.prompts, taught, self.allowed_line)

    @staticmethod
    def sentence_asks(sc: Script, text: str) -> int:
        """How often the sentence ``text`` was asked in this lesson, whatever path it came by (#336): a ladder's recall of a phrase or of a pattern's example, a
        connection, a generated sentence."""
        want = _norm_utterance(text)
        return sum(1 for e in sc.exercises if e.kind in ("recall", "connect", "generative") and _norm_utterance(e.label.split(": ", 1)[-1]) == want)

    @staticmethod
    def asked_times(sc: Script, whole: Item) -> int:
        """How often ``whole`` was asked (recall or connect) in this lesson."""
        return sum(1 for e in sc.exercises if e.kind in ("recall", "connect") and whole.id in e.item_ids)

    @staticmethod
    def said_in_sentence(sc: Script, item: Item) -> bool:
        """Whether ``item`` has been said inside a sentence in this lesson (#179): a generated
        sentence, or a whole sentence that holds it."""
        return any(e.kind == "generative" and item.id in e.item_ids or e.kind == "recall" and item.id in e.item_ids[1:] for e in sc.exercises)

    def holds_sentence(self, item: Item) -> bool:
        """A sentence that can be said holds ``item`` (a known or practised phrase that contains it, not a stable one)."""
        return any(not self._stable(w) for w in self.containing_items(item))

    def whole_spent(self, sc: Script, state: _BuildState, whole: dict) -> bool:
        """A part's whole that is a pattern's sentence, asked ``construction_asks_per_filling`` times this lesson by any path (#336): the part is not asked
        through it again (nor bare in its place), so «á flugvöllinn» does not keep its pattern's sentence going past the cap. Not while the bare cap
        has lapsed (``state.bare_cap`` 0: nothing else is left to ask)."""
        through = self.cur.by_id.get(whole.get("through", ""))
        return state.bare_cap > 0 and through is not None and through.kind == "construction" and self.sentence_asks(sc, whole["answer"]) >= self.cfg.construction_asks_per_filling

    def part_sentence_capped(self, b: Builder, sc: Script, state: _BuildState, item: Item) -> bool:
        """A noun has a sentence but it has been said as often as a lesson allows: nothing more is asked of it, not the bare word in its place (#270)."""
        whole = self.part_whole(b, item)
        return whole is not None and (self.whole_spent(sc, state, whole) or bool(b.said_cap) and b.said[_norm_utterance(whole["answer"])] >= b.said_cap)

    def item_sentences(self, state: _BuildState, item: Item) -> list[str]:
        """The sentences a recall of ``item`` can ask now: a one-slot pattern's with each filler the learner has (met or taught today), a part's
        sentence, else its own line. [] for a pattern with more slots or none: not counted."""
        if item.kind == "construction":
            if len(item.slots) != 1:
                return []
            (slot, tag), = item.slots.items()
            fills = [f for f in self.cur.items_with_tag(tag, item) if self.learner.has_met(f.id) or f.id in state.b.in_lesson]
            return [self.cur.resolve_slots(item, {slot: f})[0] for f in fills]
        if item.kind == "transform":
            return []
        whole = self.part_whole(state.b, item) if item.kind == "vocab" else None
        return [whole["answer"] if whole else item.target]

    def saturated(self, state: _BuildState, item: Item) -> bool:
        """#439: a pattern practised as a substitution, not a new frame, so its later timed and «today» recalls pass: one whose sentences
        other items' practice said once each on average («Ég fer á morgun.» is «á morgun»'s sentence), or one with a filler taught today,
        recalled once from its meaning alone, whose every sentence was said at least once by any path. A filler practised in another frame («Ég kem í kvöld.») or met inside another phrase («Sjáumst seinna!»)
        never says the pattern's sentence, so the first count alone would leave such a family its whole ladder. A pattern whose fillers are
        all older keeps its ladder, and so do phrases and words."""
        if item.kind != "construction":
            return False
        sentences = {_norm_utterance(t) for t in self.item_sentences(state, item)}
        if not sentences:
            return False
        said = [
            (e.item_ids[0] != item.id, _norm_utterance(re.sub(r"\s*\([^()]*\)\s*$", "", e.label.split(": ", 1)[-1])))
            for e in state.sc.exercises if e.kind in ("intro", "recall", "generative", "connect") and e.item_ids
        ]
        if sum(1 for other, text in said if other and text in sentences) >= len(sentences):
            return True
        (_, tag), = item.slots.items()
        if not any(f.id in state.b.in_lesson and not self.learner.has_met(f.id) for f in self.cur.items_with_tag(tag, item)):
            return False
        unhinted = any(e.kind == "recall" and e.item_ids and e.item_ids[0] == item.id and e.stage not in ("intro", "hinted") for e in state.sc.exercises)
        return unhinted and sentences <= {text for _, text in said}

    def said_since_own(self, state: _BuildState, item: Item) -> bool:
        """#439: the learner said ``item`` in a recall of another of today's items since its own last practice, which counts as its practice:
        «Ég kem á morgun.» asked for «Ég kem {time}.» is a retrieval of «á morgun» too."""
        since = state.own_practice.get(item.id, -1)
        return any(
            item.id in e.item_ids and e.item_ids[0] != item.id
            for e in state.sc.exercises[since + 1 :]
            if e.kind in ("recall", "generative")
        )

    def is_part(self, state: _BuildState, item: Item) -> bool:
        """A part is not a complete utterance: every slot filler in the course is a ``vocab`` item and no ``phrase`` is
        one («fara á safnið», «peysu»), whatever its length. A part is said alone only at its introduction and its
        early recall; every other practice is a sentence. An utterance («Hvenær?», «Vá!», «Takk.») is a complete
        thing to say: a scene that calls for it is its proper use (#187, the owner's decision)."""
        return item.kind == "vocab"

    def cap_concerns(self, state: _BuildState, item: Item) -> bool:
        """The items the bare cap is about: parts, and short utterances (``short_item_words``)."""
        return item.kind not in ("construction", "transform") and (self.is_part(state, item) or item.word_count <= self.cfg.short_item_words)

    def counts_alone(self, state: _BuildState, item: Item, stage: str) -> bool:
        """Whether a practice at ``stage`` says ``item`` alone against its cap: for a part any bare practice; for an
        utterance only the meaning-cued ones, since situation turns and mixed review are scenes."""
        if self.is_part(state, item):
            return stage in BARE_STAGES or stage == "intro"
        return stage in ("intro", "cloze", "hinted", "meaning")

    def bare_short(self, state: _BuildState, item: Item) -> bool:
        """An item the cap concerns, introduced today, while the cap is on (§9 "Repetition")."""
        return state.bare_cap > 0 and self.cap_concerns(state, item) and any(i.id == item.id for i in state.introduced)

    def bare_uses(self, state: _BuildState, item: Item) -> int:
        return sum(1 for st in self.exposures.get(item.id, []) if self.counts_alone(state, item, st))

    def bare_capped(self, state: _BuildState, item: Item) -> bool:
        """An item that has had its share of bare uses, the closing recall's one kept back."""
        return self.bare_short(state, item) and self.bare_uses(state, item) >= state.bare_cap - 1

    def short_today(self, state: _BuildState, item: Item) -> bool:
        """An item the cap concerns, introduced today, whatever the cap says (#179)."""
        return self.cap_concerns(state, item) and any(i.id == item.id for i in state.introduced)

    def short_review(self, state: _BuildState, item: Item) -> bool:
        """A part or short utterance due for review (not introduced today, not open): said alone only when no sentence holds it (#187)."""
        return self.cap_concerns(state, item) and not any(i.id == item.id for i in state.introduced) and not self.learner.is_open(item.id)

    def over_utterance_cap(self, state: _BuildState, item: Item) -> bool:
        """``item``'s own sentence has been said as often as a lesson allows (#192), while the caps are on."""
        return state.bare_cap > 0 and item.kind not in ("construction", "transform") and state.b.said[_norm_utterance(item.target)] >= self.cfg.max_sentence_utterances

    def over_hard_cap(self, state: _BuildState, item: Item, closing: bool = False) -> bool:
        """A fixed phrase said ``max_sentence_hard`` times already in this lesson (#192): nothing more is asked of it. A new
        item keeps one place for its closing recall, so everything before the closing stops one short of the cap."""
        if item.kind != "phrase" or self.cfg.max_sentence_hard <= 0 or state.bare_cap <= 0:
            return False
        reserve = 0 if closing or not any(i.id == item.id for i in state.introduced) else 1
        limit = self.cfg.max_sentence_hard
        if item.instance_of and item.instance_of in self.cur.by_id and state.b._frame_available(item.instance_of):
            limit = min(limit, self.cfg.max_sentence_utterances + 1)  # a linked phrase hands the rest to its pattern's other instances (#192)
        capped = state.b.said[_norm_utterance(item.target)] >= limit - reserve
        if not capped and item.instance_of and item.instance_of in self.cur.by_id and (state.b._frame_available(item.instance_of) or item.instance_of in state.b.in_lesson):
            capped = self.sentence_asks(state.sc, item.target) >= self.cfg.construction_asks_per_filling - reserve  # #336: the sentence counts whatever path asked it (its pattern taught today too)
        state.hard_cap_held = state.hard_cap_held or capped
        return capped

    def holders_all_capped(self, state: _BuildState, item: Item) -> bool:
        """Every sentence that holds ``item`` has been said as often as a lesson allows (#192)."""
        wholes = [w for w in self.containing_items(item) if not self._stable(w)]
        return bool(wholes) and all(self.over_hard_cap(state, w) for w in wholes)

    def pattern_spent(self, state: _BuildState, c: Item) -> bool:
        """Every sentence the learner can be asked of the pattern ``c`` has been asked ``construction_asks_per_filling`` times (#336): past that the practice
        goes to another pattern, not to more of the same sentences."""
        sentences = state.b.filling_sentences(c)
        return bool(sentences) and all(self.sentence_asks(state.sc, t) >= self.cfg.construction_asks_per_filling for t in sentences)

    def recall_ex(self, state: _BuildState, item: Item, stage: str, **kw):
        """``b.recall``, or None when the trust check allows no sentence of the pattern with the fillers the learner has (nothing is said)."""
        try:
            return state.b.recall(state.sc, item, stage, **kw)
        except NoAllowedSentence:
            return None

    def sentence_lately(self, state: _BuildState, item: Item) -> bool:
        """Whether the sentence a recall of ``item`` would ask (a part's sentence, else its own line) was asked within the last minute."""
        if item.kind == "construction" or item.kind == "transform":
            return False  # asked with other fillers: not the same sentence
        whole = self.part_whole(state.b, item) if item.kind == "vocab" else None
        return _norm_utterance(whole["answer"] if whole else item.target) in self.answered_lately(state)

    def ask_part(self, state: _BuildState, item: Item) -> bool:
        """Ask a noun in its sentence from the sentence's meaning (``Builder.recall_whole``), credited to the noun. False when no sentence exists or it has been said as often as a
        lesson allows: the caller asks it as it would have (#270)."""
        whole = self.part_whole(state.b, item)
        if whole is not None and (lately := self.asked_lately_as(state, whole["answer"])) is not None:
            if item.id not in lately.item_ids:
                lately.item_ids.append(item.id)  # #280, #273: this sentence was asked within the last minute (the one just asked for a part of the same line, or its whole): that question counts for the part, it is not asked again
            self._record([item.id], "meaning", lately.item_ids)
            state.touch(item)
            return True
        if whole is None or self.whole_spent(state.sc, state, whole) or (ex := state.b.recall_whole(state.sc, item, whole)) is None:
            return False
        self._record([item.id], "meaning", ex.item_ids)
        state.touch(item)
        return True

    def one_sentence_part(self, state: _BuildState, item: Item) -> bool:
        """A part introduced today that no sentence but its own can hold (one frame, no phrase containing it), whose sentence was not asked within the
        last minute: ``ask_part`` then plays the sentence again. One asked within the minute would be credited without taking time, and a caller that
        fills the lesson until its time is up would ask it for ever."""
        if not any(i.id == item.id for i in state.introduced) or len(self.homes_of(item)) > 1 or self.candidate_wholes(item):
            return False
        whole = self.part_whole(state.b, item)
        return whole is not None and self.asked_lately_as(state, whole["answer"]) is None

    def ask_a_sentence(self, state: _BuildState, item: Item, repeat: bool = False, review: bool = False) -> bool:
        """A short item already said in a sentence is asked as a sentence from then on (#179):
        another one where there is one, else (``repeat``, the closing) a sentence it was in, its ``context`` one first. Credited to the item."""
        if self.sentence_practice(state, item, review=review):
            return True
        if repeat:
            ex = state.b.sentence_recall(state.sc, item)
            if ex is not None:
                self._record([item.id], "meaning", ex.item_ids)
                state.touch(item)
                return True
            for whole in sorted(self.containing_items(item), key=lambda w: self.over_utterance_cap(state, w)):  # one not yet said as often as a lesson allows first
                if self._stable(whole) or self.over_hard_cap(state, whole) or (review and (self.bare_capped(state, whole) or whole.id in state.recent or self.asked_times(state.sc, whole) >= 2)):
                    continue  # a stable one keeps to its date, a short whole to its own bare uses, the one just asked is not asked again
                ex = self.recall_ex(state, whole, "meaning")
                if ex is None:
                    continue
                ex.item_ids.append(item.id)  # the part was practised inside it: the exercise says so
                self._record([item.id, whole.id] if review else [whole.id], ex.stage or "meaning", ex.item_ids)
                state.touch(whole)
                return True
            if review:
                produced = next((w for w in self.containing_items(item) if not self._stable(w) and (w.id in state.recent or self.asked_times(state.sc, w) >= 2)), None)
                if produced is not None:  # the part was just said inside that sentence: the review is done through it, nothing more to play (#190)
                    self._record([item.id], "meaning", [produced.id])
                    state.touch(item)
                    return True
        return False

    def sentence_practice(self, state: _BuildState, item: Item, review: bool = False) -> bool:
        """One more practice of ``item`` inside a sentence, a different one where possible:
        a known pattern with a slot for it, else a known item whose words contain it.
        False when there is none (the item stops at its bare uses)."""
        used = state.sentence_used.setdefault(item.id, set())
        if item.instance_of and (pattern := self.cur.by_id.get(item.instance_of)) is not None and state.b._frame_available(pattern.id) and not (
            self.reviewed_today(pattern.id) and not self.taught_today(pattern.id)
        ):  # the learner's own review asked the pattern this morning (#238): not another of its sentences for the phrase
            # a fixed phrase that is an instance of a known pattern (#192): another sentence of the pattern with other
            # fillers. It is credited to the pattern and its fillers, never to the phrase, whose own review stays in its own form
            own = {slot: self.cur.by_id[ref] for slot, ref in item.instance_fill.items()}
            ex = state.b._recombine(state.sc, pattern, met_fills=True, exclude=own) or state.b.sibling_recall(state.sc, pattern, own)
            if ex is not None:
                self._record(list(ex.item_ids), ex.stage or "recombine", ex.item_ids)
                state.touch(pattern)
                return True
        if state.b.recombine_status(item) == "novel":
            ex = self.recall_ex(state, item, "recombine")
            if ex is not None and ex.kind == "generative":
                self._record([item.id], ex.stage or "recombine", ex.item_ids)
                state.touch(item)
                used.add(ex.label)
                return True
        for whole in sorted(self.containing_items(item), key=lambda w: self.over_utterance_cap(state, w)):
            if whole.id in used or whole.id in state.recent or self.bare_capped(state, whole) or self.over_hard_cap(state, whole) or (review and self.asked_times(state.sc, whole) >= 2):
                continue  # a short whole item has its own bare uses to keep to
            if self._stable(whole):
                continue  # a stable item is practised on its own dates, never as the sentence for another (#94, #151)
            ex = self.recall_ex(state, whole, "meaning")
            if ex is None:
                continue
            ex.item_ids.append(item.id)  # the part was practised inside it: the exercise says so
            if review:  # the review of ``item``: it is credited (its due date moves), and so is the whole, which was asked
                self._record([item.id, whole.id], ex.stage or "meaning", ex.item_ids)
                state.touch(item)
            else:
                self._record([whole.id], ex.stage or "meaning", ex.item_ids)
            state.touch(whole)
            used.add(whole.id)
            return True
        return False

    def asked_lately(self, state: _BuildState) -> set[str]:
        """The items asked (recall, generative, connect) in the last ``spacing_report`` seconds of the script so far (#273): the same sentence a minute apart is massed, not
        spaced. Read from the segments, which are always current."""
        asked: set[str] = set()
        elapsed = 0.0
        for seg in reversed(state.sc.segments):
            if elapsed >= self.cfg.spacing_report:
                break
            if seg.exercise is not None and (e := state.sc.exercises[seg.exercise]).kind in ("recall", "generative", "connect") and e.item_ids:
                asked.add(e.item_ids[0])
            elapsed += seg.duration
        return asked

    def asked_lately_as(self, state: _BuildState, answer: str):
        """The latest recall, generative or connect exercise of the last ``spacing_report`` seconds whose answer is ``answer``, or None (#273)."""
        key = _norm_utterance(answer)
        elapsed = 0.0
        for seg in reversed(state.sc.segments):
            if elapsed >= self.cfg.spacing_report:
                break
            if seg.type == "answer" and seg.exercise is not None and _norm_utterance(seg.text or "") == key and (e := state.sc.exercises[seg.exercise]).kind in ("recall", "generative", "connect"):
                return e
            elapsed += seg.duration
        return None

    def answered_lately(self, state: _BuildState) -> set[str]:
        """What the learner was asked to say in the last ``spacing_report`` seconds (normalised answers of recall, generative and connect exercises, #273)."""
        said: set[str] = set()
        elapsed = 0.0
        for seg in reversed(state.sc.segments):
            if elapsed >= self.cfg.spacing_report:
                break
            if seg.type == "answer" and seg.text and seg.exercise is not None and state.sc.exercises[seg.exercise].kind in ("recall", "generative", "connect"):
                said.add(_norm_utterance(seg.text))
            elapsed += seg.duration
        return said

    def connected_practice(self, state: _BuildState, item: Item) -> str:
        """#326: an item reported hard (open, or hesitated at its last review) is not asked as the same sentence again: its 2nd to
        ``hard_connection_turns``th practice of a lesson goes through one connection, in turn: a line of its scene (a dialogue that
        holds it, heard with the exchange), the word in another pattern than it was in, or the same pattern with other words of the slot
        (contrast, and support). The first practice and the later ones are the ladder's own. "played", or "ladder": nothing connects it, the ladder goes on."""
        done = state.hard_calls[item.id]
        state.hard_calls[item.id] += 1
        if any(i.id == item.id for i in state.introduced):
            return "ladder"
        if done == 0:
            return "ladder"
        if done > self.cfg.hard_connection_turns:
            return "ladder"
        order = ["scene", "pattern", "sibling", "form"] if item.kind == "vocab" else ["scene", "pattern", "form"]
        log = state.hard_log.setdefault(item.id, [])
        first_ex = len(state.sc.exercises)

        def linked(kind: str, key: str) -> str:
            log.append((kind, key))
            state.hard_at.setdefault(item.id, []).append(first_ex)  # where each connection practice began: a sibling or a scene line does not name the item
            return "played"
        turn = len(log) % len(order)
        used_patterns = frozenset(key for kind, key in log if kind in ("pattern", "sibling"))
        for kind in order[turn:] + order[:turn]:
            if kind == "scene":
                if len(state.hard_scene_lines) < self.cfg.hard_scene_lines and (line := self.scene_line_of(
                    item, state.hard_scene_turns.setdefault(item.id, set()), {self.scene_level} | {k.rsplit(":", 1)[0] for k in state.hard_scene_lines}
                )) is not None:
                    dlg, turn_items, key, asked, lead = line
                    target = len(lead)
                    heard = {k for k, said in lead.items() if not said} | (set() if asked else {target})
                    ex = state.b.dialogue(state.sc, dlg, translate=True, turn_items=turn_items, heard_turns=frozenset(heard))
                    if asked:
                        self._record([item.id], "dialogue", ex.item_ids)
                    for k, said in lead.items():
                        if said:  # the lead-in asked: its items are practised too (they are known, so it is a review, not new material)
                            self._record(list(turn_items[k]), "dialogue", ex.item_ids)
                    state.touch(item)
                    state.hard_scene_lines.append(key)
                    state.hard_scene_turns[item.id].add(key)
                    return linked("scene", dlg.id)  # the scene as its exercise names it, so the daily read counts it once
                dlg = self.eligible_dialogue(prefer_item=item) or next((d for c in self.related_items(item) if (d := self.eligible_dialogue(prefer_item=c)) is not None), None)
                if dlg is None:
                    continue
                self._play_dialogue(state.sc, dlg)
                state.since_dialogue = 0
                state.touch(item)
                return linked("scene", dlg.id)
            if kind == "form":
                # the word in a sentence of its own: another form of the same noun («lunda» for «lundi»), or a phrase built on it
                used_forms = {key for k_, key in log if k_ == "form"}
                cand = next((c for c in self.related_items(item) if c.id not in used_forms and not self.over_hard_cap(state, c) and not self.bare_capped(state, c) and c.id not in state.recent), None)
                if cand is None:
                    continue
                ex = self.recall_ex(state, cand, "meaning")
                if ex is None:
                    continue
                self._record([cand.id], ex.stage or "meaning", ex.item_ids)
                state.touch(cand)
                return linked("form", cand.id)
            if kind == "pattern":
                if item.kind != "vocab":
                    if self.sentence_practice(state, item, review=True):
                        return linked("pattern", "sentence")
                    continue
                ex = state.b._recombine(state.sc, item, avoid=used_patterns)
                if ex is None:
                    continue
                self._record([item.id], "recombine", ex.item_ids)
                state.touch(item)
                return linked("pattern", next((i for i in ex.item_ids[1:] if self.cur.by_id[i].kind == "construction"), "?"))
            for c, slot in sorted(state.b.homes_of(item), key=lambda h: (h[0].id in used_patterns, h[0].order)):
                if (ex := state.b.sibling_recall(state.sc, c, {slot: item})) is not None:
                    self._record(list(ex.item_ids), ex.stage or "meaning", ex.item_ids)
                    state.touch(c)
                    return linked("sibling", c.id)
        return "ladder"  # nothing connects it (a content gap, listed by the daily read): the ladder goes on, the dose is not cut

    def do_recall(self, state: _BuildState, item: Item, stage: str, allow_cap: bool = True) -> bool:
        """Practise ``item`` at ``stage``; False when nothing was played (a capped short item
        with no sentence to go in)."""
        if allow_cap and item.kind == "construction" and self.pattern_spent(state, item):
            return False  # #336: a pattern with one or two fillings known can only be asked as the same one or two sentences: each at most this many times a lesson
        if allow_cap and (frame := state.b.number_frame_of(item)) is not None and state.b.frame_spent(state.sc, frame):
            return False  # #451 step 3b: a number sentence and its pattern are one frame, asked about as often as one new sentence's ladder
        if allow_cap and item.id in state.hard_ids and self.connected_practice(state, item) == "played":
            return True
        if stage == "dialogue":
            # An item introduced this lesson always tries its dialogue (its arc's connected
            # use); older review items keep the spacing between dialogues.
            fresh_arc_item = any(i.id == item.id for i in state.introduced)
            dlg = self.eligible_dialogue(prefer_item=item) if (fresh_arc_item or state.since_dialogue >= self.cfg.dialogue_every // 2) else None
            if dlg is not None:
                self._play_dialogue(state.sc, dlg)
                state.since_dialogue = 0
                state.touch(item)
                return True
            stage = self.below_dialogue(item)
        if stage == "recombine":
            stage = self.recombine_or_instead(item)
        if self.over_utterance_cap(state, item):
            if self.sentence_practice(state, item, review=not any(i.id == item.id for i in state.introduced)):  # the same line again is ten identical drills: another sentence that holds it
                return True
        if allow_cap and self.over_hard_cap(state, item):
            return False  # no other sentence holds it and it has been said as often as a lesson allows (#192, the owner's rule: never ten)
        scene = stage == "situation" and state.b.situation_usable(item) and state.b.situation_room(item)  # not the short meaning cue it falls back to
        if allow_cap and (stage in BARE_STAGES or stage == "recombine") and (self.is_part(state, item) or not scene) and self.bare_capped(state, item):
            # another sentence that holds it, else, for a part introduced today that only one sentence can ever hold, that sentence again from the
            # meaning (#270): lesson 44's «hinum megin við götuna» («Það er {direction}.» is its one frame) lost every rung after its first and was asked 3
            # times in 29 minutes. A part with other frames keeps its own sentence's cap and waits for another sentence («Ég þarf úlpu.»), and an older
            # item's extra rung is still dropped (its open ladder's rungs can bunch up: the same sentence twice a minute apart is a drill)
            return self.sentence_practice(state, item) or (item.kind == "vocab" and self.one_sentence_part(state, item) and self.ask_part(state, item))
        if allow_cap and stage in BARE_STAGES and self.bare_short(state, item) and self.bare_uses(state, item) == state.bare_cap - 2:
            # the one bare recall a short item gets between its introduction and the closing:
            # at "meaning" at least, since a hint of one word is the whole answer, and it
            # leaves the item ready for a situation (connect)
            ladder = self.ladder(item)
            if "meaning" in ladder and stage_index(ladder, stage) < stage_index(ladder, "meaning"):
                stage = "meaning"
        if allow_cap and item.kind == "vocab" and (stage in BARE_STAGES or (stage == "recombine" and state.b.recombine_status(item) != "novel")) and self.ask_part(state, item):
            return True  # #270: a noun is never a context-free memory question, whatever stage asked it, when a sentence exists
        if allow_cap and item.kind == "vocab" and (stage in BARE_STAGES or stage == "recombine") and self.part_sentence_capped(state.b, state.sc, state, item):
            return False  # its sentence has been said as often as a lesson allows: the bare word does not take its place
        if allow_cap and item.kind == "vocab" and not scene and cue_is_answer(item):
            return False  # #277: a question whose cue is its own answer asks nothing: the sentence above, or nothing
        if allow_cap and stage in BARE_STAGES and self.short_today(state, item) and self.said_in_sentence(state.sc, item) and self.ask_a_sentence(state, item):
            return True
        if allow_cap and stage in BARE_STAGES and self.short_review(state, item) and self.ask_a_sentence(state, item, repeat=True, review=True):
            return True  # #187: a due review item is a sentence too, where one holds it
        ex = self.recall_ex(state, item, stage)
        if ex is None:
            return False
        self._record([item.id], ex.stage or stage, ex.item_ids)
        state.touch(item)
        return True

    def play_timed(self, state: _BuildState, entry: tuple[float, int, Item, str], force: bool = False) -> bool:
        """A today's-item recall off ``intro_timeline``; one dropped for want of a sentence
        waits in ``capped_backlog`` for the cap to lapse. A rung whose item was said in another item's recall since its own last practice is
        that practice (#439), and so is one whose sentences were said enough (``saturated``): it is not asked again, its later rungs keep
        their times; never an item's first rung (a part's is #287's too), nor an item reported hard (#326)."""
        state.intro_timeline.remove(entry)
        item = entry[2]
        if not force and state.first_timed.get(item.id) != entry[1] and item.id not in self.hard_items() and (self.said_since_own(state, item) or self.saturated(state, item)):
            state.own_practice[item.id] = len(state.sc.exercises) - 1
            state.shared_recalls.append(item.id)
            return False
        if not force and self.sentence_lately(state, entry[2]) and state.spacing_deferrals[entry[2].id] < 2:
            # #273: the sentence this recall would ask was asked within the last minute: it waits a minute (twice at most), so the same words are spaced, not massed
            state.spacing_deferrals[entry[2].id] += 1
            seq_later = 10**6 + sum(state.spacing_deferrals.values())  # unique, after every introduction's own sequence number
            state.intro_timeline.append((state.sc.total_duration + self.cfg.spacing_report, seq_later, entry[2], entry[3]))
            if state.first_rung.get(entry[2].id) == entry[1]:
                state.first_rung[entry[2].id] = seq_later  # the deferred entry keeps being the part's first rung (#287)
            if state.first_timed.get(entry[2].id) == entry[1]:
                state.first_timed[entry[2].id] = seq_later  # and the item's first rung (#439)
            return False
        first = state.first_rung.get(entry[2].id) == entry[1]
        if self.do_recall(state, entry[2], entry[3]):
            state.own_practice[entry[2].id] = len(state.sc.exercises) - 1
            if first and state.b.recombine_status(entry[2]) == "novel":
                # #287 step 2: right after the retrieval, "use it in a sentence" (H6: chunk, then pattern, then transfer). The exercise just before practised the part, so the cue's
                # promise is true. Once per part; the rungs and their spacing are as before
                before = len(state.sc.exercises)
                if self.do_recall(state, entry[2], "recombine") and len(state.sc.exercises) > before and state.sc.exercises[-1].kind == "generative":
                    self.step2_parts.append(entry[2].id)
            return True
        state.capped_backlog.append(entry)
        return False

    # The steps of building one lesson (#281): Planner methods taking the lesson being built (``state``).

    def taught(self, state: _BuildState) -> set[str]:
        return {i.id for i in state.introduced} | set(self.embedded)  # one set of what this lesson taught, for every select_new exclude (with ``deferred``)

    def arc_size(self, state: _BuildState, capped: bool = True) -> int:
        """Items a later arc may take. Counting items, a share of the pace; counting components (#218 b3), what the new-item
        ceiling leaves: the target itself stops the arc."""
        if not self.components_mode:
            return self.cfg.resolved_extra_arc_items(capped=capped)
        costed = sum(1 for i in self.taught(state) | {q.id for q in state.new_queue} if self.component_by_item.get(i, 1.0) > 0)
        return max(0, self.cfg.new_items_ceiling() - costed) if capped else self.cfg.new_items_ceiling()

    def closing_cost(self, state: _BuildState, n: int) -> float:
        """Seconds kept for the closing block of ``n`` new items: a recall each (~14 s) and the announcement. Nothing else comes inside it
        (#421, lesson 38: a pick-out that broke its run of recalls felt nested), so no time is kept for a listening task there: it comes
        before the closing."""
        return 8 + 14 * n

    def in_new_block(self, state: _BuildState) -> bool:
        return state.new_first and bool(state.new_queue)

    def is_today(self, state: _BuildState, item_id: str) -> bool:
        return item_id in self.embedded or any(i.id == item_id for i in state.introduced)

    def schedule_open(self, state: _BuildState, item: Item, k: int) -> None:
        """An open item (#149): practices at fractions of the lesson's time, each a step
        further up its ladder from the stage it stands at (a failure demoted it, and
        practice that isn't confirmed doesn't raise it)."""
        ladder = self.ladder(item)
        st = self.learner.items[item.id]
        stage = st.stage if st.stage in ladder and st.stage != "intro" else ladder[min(1, len(ladder) - 1)]
        usable = state.budget - state.closing_reserve
        fractions = self.cfg.open_item_times
        for j, f in enumerate(fractions):
            # the items interleave across each interval (item k of n at k/n of the way to the
            # next fraction) instead of stacking: five practices in a row were a drill streak
            nxt = fractions[j + 1] if j + 1 < len(fractions) else 1.0
            state.seq += 1
            state.open_timeline.append((usable * (f + k * (nxt - f) / state.n_open), state.seq, item, stage))
            stage = next_stage(ladder, stage)

    def load_early(self, state: _BuildState, rested_only: bool) -> list[Item]:
        items = self.select_early_reviews(exclude=set(self.exposures), rested_only=rested_only, prefer=state.scene_pref)
        state.early_ids.update(i.id for i in items)
        return items

    def do_intro(self, state: _BuildState, item: Item, worked_fills: dict[str, Item] | None = None) -> None:
        state.introducing.append(item.id)
        try:
            self._do_intro(state, item, worked_fills)
        finally:
            state.introducing.pop()

    def taught_inside(self, state: _BuildState, item: Item, instance: tuple[Item, dict[str, Item]] | None = None, stamp: bool = True, count: bool = True) -> None:
        """The bookkeeping of an item taught inside a sentence rather than introduced, as ``_do_intro``'s embed exits leave it: ``instance`` the
        pattern and fillers that sentence practised (#192, #311), ``stamp`` the time of the last introduction, ``count`` the item's turn of its arc."""
        if instance is not None:
            pattern, fills = instance
            credited = [pattern.id, *(f.id for f in fills.values())]
            self._record(credited, "recombine", credited)
        self.embedded.append(item.id)
        if instance is not None:
            self.pattern_instances.append(item.id)
        state.touch(item)
        if stamp:
            state.last_intro = state.idx
            state.last_intro_at = state.sc.total_duration
        if count:
            state.arc_target[state.current_arc_id] = max(0, state.arc_target.get(state.current_arc_id, 0) - 1)
        self.mark_delivered_target(state)

    def _intro_skipped(self, state: _BuildState, item: Item, worked_fills: dict[str, Item] | None) -> bool:
        """An item this introduction does not teach, its turn of the arc going to the next item: one taught already this lesson, one the trust
        check bars, or a pattern with no worked example the trust check allows with the fillers the learner has (it waits for a later lesson)."""
        if item.id in self.embedded or any(i.id == item.id for i in state.introduced) or not self.usual_item(item):
            # taught already this lesson (embedded, then queued again: «miða» in lesson 19, #217): its turn goes to the
            # next item. Checked here because every path to an introduction ends here, whatever queue it came from
            state.intro_skipped.append(item.id)
            state.arc_target[state.current_arc_id] = max(0, state.arc_target.get(state.current_arc_id, 0) - 1)
            return True
        if item.kind == "construction" and item.slots and state.b.worked_example_fills(item, worked_fills) is None:
            # the trust check: no worked example of the pattern it allows with the fillers the learner has: it waits for a later lesson, and its turn
            # goes to the next item, as an item taught already does
            state.deferred.add(item.id)
            if item in state.new_queue:
                state.new_queue.remove(item)
            state.arc_target[state.current_arc_id] = max(0, state.arc_target.get(state.current_arc_id, 0) - 1)
            return True
        return False

    def _intro_plainly(self, state: _BuildState, item: Item) -> None:
        """What marks an item to be asked plainly, whichever path introduces it: an instruction, a number, one made of known words."""
        if item.command:
            state.b.plain.add(item.id)  # #429, #666: no slow model and no sentence made of it; its introduction is all the lesson asks of it
        if plain_number(item, self.cur):
            state.b.plain.add(item.id)  # #439 step 1a: introduced plainly, whichever path introduces it
            cost = self.component_by_item.get(item.id)
            if (self.component_cost(item) if cost is None else cost) == 0:
                state.b.from_known.add(item.id)  # lesson 51: made only of words the learner has: asked as a use of them, not named new
        if self.made_of_known_words(item):
            state.b.plain.add(item.id)  # #518: one timed recall, as a plain number
            state.b.from_known.add(item.id)  # asked as a use of known words, the model after it; not named new, not built up

    def _intro_in_known_pattern(self, state: _BuildState, item: Item) -> bool:
        """A phrase of a known pattern whose word is new (#311): the word is taught as a word and the phrase is covered once as a sentence of the
        pattern, never a ladder of the same sentence. True when it was handled so."""
        if (taught := self.filler_taught_today(item)) is not None:
            # #311 follow-up: the phrase's word was taught today inside this very phrase: it is covered as one pattern sentence, never introduced again as new
            pattern, fills = taught
            inside = any(_norm_utterance((state.b.wholes_taught.get(f.id) or {}).get("answer", "")) == _norm_utterance(item.target) for f in fills.values())
            if not inside:  # #333: a word introduced inside this very phrase has had the phrase said to it already: covered, not played again as «a sentence from a pattern you know»
                state.b.pattern_instance(state.sc, item, pattern, fills)
            else:
                # ... but the phrase still needs its next-day question, or it stays embedded for ever (never selected again, never reported, so never known): the question
                # of the word's introduction asks the sentence (``Script.review_questions``), so it covers the phrase too
                intro_ex = next(
                    (e for e in reversed(state.sc.exercises) if e.kind == "intro" and any(f.id in e.item_ids and _norm_utterance((state.b.wholes_taught.get(f.id) or {}).get("answer", "")) == _norm_utterance(item.target) for f in fills.values())),
                    None,
                )
                if intro_ex is None:
                    # the word was not the first of the parts taken out of one line together (#280): the exercise names only the first, so nothing would carry the
                    # phrase's question. Played once as before #333, it gets its own
                    state.b.pattern_instance(state.sc, item, pattern, fills)
                elif item.id not in intro_ex.item_ids:
                    intro_ex.item_ids.append(item.id)
            self.taught_inside(state, item, (pattern, fills), stamp=False)
            return True
        if (filler := self.new_filler_of(item)) is not None and filler.id not in state.introducing:
            # #311: «Ég þarf úlpu.» is a sentence of a known pattern with a new word: the word is taught as a word (its own introduction, in the pattern or
            # another frame that takes it), and the phrase is covered once as a sentence of the pattern, never a ladder of the same sentence. Not when the
            # word is what is being introduced: no frame took it, so #262 brought this phrase in for it (`phrase_first`), and handing the turn back to the
            # word would bring the phrase in again, for ever (lesson 58 of a simulated course: «á flugvöllinn» and «Á flugvöllinn, takk.»)
            if filler in state.new_queue:
                state.new_queue.remove(filler)
            self.do_intro(state, filler)
            pattern = self.cur.by_id[item.instance_of]
            fills = {slot: self.cur.by_id[ref] for slot, ref in item.instance_fill.items()}
            if state.b.is_new_utterance(item.target):
                state.b.pattern_instance(state.sc, item, pattern, fills)
            self.taught_inside(state, item, (pattern, fills), stamp=False, count=False)
            return True
        return False

    def _intro_what_comes_first(self, state: _BuildState, item: Item) -> None:
        """What must be heard before ``item``: a milestone its prereqs complete, the phrase it is taken out of, the pattern it goes in (#262)."""
        # A milestone this item's prereqs complete plays before the intro: a construction's
        # intro speaks its worked example, which must not come before the note naming the
        # pattern. A loop, since the prereqs can complete more than one milestone.
        while (milestone := self._eligible_milestone(item.prereqs)) is not None:
            self._play_note(state.sc, milestone)
            self.do_discriminate(state, milestone)
        if (phrase := self.phrase_first(item, {i.id for i in state.new_queue})) is not None:
            # #262: a part is taken out of an utterance the learner has or is given now: the phrase that holds it comes first, as a new item of the lesson
            if self.components_mode and phrase.id not in self.component_by_item:
                self._charge(phrase)
            if phrase in state.new_queue:
                state.new_queue.remove(phrase)
            self.do_intro(state, phrase)
            state.closing_reserve = min(state.budget * self.cfg.closing_share, self.closing_cost(state, len(state.introduced) + len(state.new_queue)))
        if (given := self.frame_first(item, state.new_queue)) is not None:
            # #262: a part is taken out of an utterance the learner is given now: the pattern it goes in comes first, its worked example made of the part
            frame, slot = given
            if state.sc.exercises and state.sc.exercises[-1].kind == "intro":
                # #86: the pattern and the part taken out of it are two introductions: the one just before them is recalled first, so no three
                # new items come back to back
                last = set(state.sc.exercises[-1].item_ids)
                # another item's recall where there is one, so no item comes twice in a row; else that introduction's own first recall
                prev = min((e for e in state.intro_timeline if e[2].id not in last), default=None) or min((e for e in state.intro_timeline if e[2].id in last), default=None)
                if prev is not None:
                    self.play_timed(state, prev, force=True)
            if self.components_mode and frame.id not in self.component_by_item:
                self._charge(frame)
            state.new_queue.remove(frame)
            self.do_intro(state, frame, {slot: item})
            state.closing_reserve = min(state.budget * self.cfg.closing_share, self.closing_cost(state, len(state.introduced) + len(state.new_queue)))

    def _intro_inside_a_line(self, state: _BuildState, item: Item) -> bool:
        """A part taken out of a line the learner knows (#262, #280), or a linked phrase of a known pattern (#192): taught inside that sentence,
        with no introduction of its own. True when it was handled so."""
        source = self.embed_source(item)
        if source is not None and state.b.embed(state.sc, item, source) is None:
            # #262: no known pattern makes a new sentence of the part, but the learner knows a line that holds it («krónur» in «þúsund krónur»):
            # the part is taken out of that line, not given alone
            state.b.modeled_wholes.setdefault(item.id, state.b.whole_of(source))
            # #280: the other new parts of the same line are taken out of it in this exercise too, once, not one exercise each
            together = [s for s in list(state.new_queue) if s.id != item.id and s.kind == "vocab" and self.embed_source(s) is source and state.b.generate_with(s, avoid_heard=True) is None]
            for s in together:
                state.new_queue.remove(s)
                state.b.modeled_wholes.setdefault(s.id, state.b.modeled_wholes[item.id])
            state.b.joint_parts[item.id] = together
            source = None
        if source is not None:
            self.taught_inside(state, item)
            return True
        if (instance := self.pattern_instance_of(item)) is not None:
            # a linked phrase of a known pattern and fillers (#192): one sentence of the pattern, no ladder, no closing recall.
            # The practice is credited to the pattern and its fillers (one way, as in sentence_practice); the phrase waits
            # for the next day's question like an embedded part, and stays in new_items
            pattern, fills = instance
            state.b.pattern_instance(state.sc, item, pattern, fills, form=item.instance_form or None)
            self.taught_inside(state, item, instance)
            return True
        return False

    def _intro_exercise(self, state: _BuildState, item: Item, worked_fills: dict[str, Item] | None):
        """The introduction itself: through the catch for some new words (#339), else the plain introduction."""
        catch = None
        if item.kind == "vocab" and worked_fills is None and len(state.catch_introduced) < self.cfg.catch_intros():
            # why a new word is not introduced through the catch, for the daily read (#339): where the supply runs out
            longer = any(x.id != item.id and set(self._fixed_text_words(item)) < set(self._fixed_text_words(x)) for x in state.new_queue)
            if not state.b.intro_catchable(item):
                state.catch_seen["a form of a word met"] += 1
            elif hard_sounds(item) or hard_words_of(item):
                state.catch_seen["hard to say (keeps the slow model)"] += 1  # #212: the plain introduction holds the slow, split model, once
            elif longer:
                state.catch_seen["held by a longer new item"] += 1  # «þúsund» in «þúsund krónur»: met inside that whole (#262)
            elif not (item.noun or state.b.homes_of(item)):
                state.catch_seen["not a content word"] += 1  # a conjunction or a particle is not a word a traveller asks about
            elif (catch := self.catch_intro_task(item, self.known_now(state), state.catch_lines, state.caught_words)) is None:
                state.catch_seen["no line holds it as the only unknown"] += 1
            else:
                state.catch_seen["introduced"] += 1
        if catch is not None:
            # #339 (the owner's decision): some new words are introduced through the catch, the form that pins down an unknown word in a line of its scene
            whole = state.b.intro_whole(item)  # the sentence the replaced introduction would have taught: kept for the word's practice and next-day question
            ex = introduce_by_catch(state.b, state.sc, catch, item)
            if whole is not None:
                state.b.wholes_taught[item.id] = whole
            state.catch_lines.add(catch.line)
            state.catch_introduced.append(item.id)
            state.caught_now.append(item.target.lower())
            state.caught_words.add(item.target.lower())
        else:
            ex = state.b.intro(state.sc, item, worked_fills)
        return ex

    def _intro_rungs(self, state: _BuildState, item: Item, ex) -> None:
        """Each item the introduction taught gets its dose and its timed recalls on ``intro_timeline``."""
        for part in [item, *state.b.joint_parts.pop(item.id, [])]:  # #280: parts of one line taken out together are each introduced by this one exercise
            state.b.in_lesson.add(part.id)
            state.introduced.append(part)
            state.arc_items.setdefault(state.current_arc_id, []).append(part)
            self._record([part.id], "intro", ex.item_ids)
            state.own_practice[part.id] = len(state.sc.exercises) - 1
            state.touch(part)
            ladder = self.ladder(part)
            if part.command:
                # #666 (the owner's choice of 2026-12-03): an instruction is to be understood when heard, never said. Its introduction is
                # all the lesson asks of it; it is heard in every exercise that says it, and the next day's written review asks what it means
                state.doses[part.id] = "intro"
                continue
            if part.id in state.b.plain:
                state.doses[part.id] = "light"
                # #439 step 1a (lesson 49: «sextán», «tvö þúsund krónur» each recalled four times, «use it in another sentence» included): a plain number
                # is asked once more, from its meaning, after a real gap; it comes back as it is used, in its expression and in the scene's pick-outs
                state.seq += 1
                state.first_timed[part.id] = state.seq
                state.intro_timeline.append((state.sc.total_duration + self.cfg.plain_recall_time * (state.budget - state.closing_reserve), state.seq, part, ladder[min(1, len(ladder) - 1)]))
                continue
            level = "heavy" if self.dose(part) == "heavy" else "middle"  # light is the one recall above; a part taught inside it has the ladder
            state.doses[part.id] = level
            for k, after in enumerate(self.cfg.intro_recall_times):
                if k in state.reviews_starved_skip and level != "heavy":
                    # #439 (lesson 45): the due reviews cannot fit, so a new item gives up a middle rung to them. #518: not an item of a
                    # kind the next-day reviews find weak, which costs more as a failure than one review left for tomorrow
                    continue
                state.seq += 1
                if k == 0:
                    state.first_timed[part.id] = state.seq  # #439: the first rung of every item is asked, shared practice or not
                if k == 0 and part.kind == "vocab":
                    state.first_rung[part.id] = state.seq
                state.intro_timeline.append((state.sc.total_duration + after * (state.budget - state.closing_reserve), state.seq, part, ladder[min(k + 1, len(ladder) - 1)]))

    def _intro_covered_units(self, state: _BuildState, item: Item) -> None:
        """The units ``item`` holds that are met inside it, not introduced out of it (#336)."""
        for unit in [u for u in self.covered_units(item) if u.id not in state.introducing]:
            # #336 (the review): a unit that is only the filler of a linked phrase just introduced («á flugvöllinn» in «Á flugvöllinn, takk.») is part of it: met
            # inside its whole, not introduced again out of it. Its next-day question asks the phrase; once it is known the pattern has its fillers
            if unit in state.new_queue:
                state.new_queue.remove(unit)
            self.embedded.append(unit.id)
            state.b.in_lesson.add(unit.id)  # heard inside its phrase this lesson: usable as a filler of the pattern's sentences, so the pattern does not fall back to its example
            state.b.wholes_taught[unit.id] = {"through": item.id, "answer": item.target, "meaning": item.spoken_meaning}
            state.units_covered.append(unit.id)

    def _do_intro(self, state: _BuildState, item: Item, worked_fills: dict[str, Item] | None = None) -> None:
        if self._intro_skipped(state, item, worked_fills):
            return
        self._intro_plainly(state, item)
        if self._intro_in_known_pattern(state, item):
            return
        self._intro_what_comes_first(state, item)
        if self._intro_inside_a_line(state, item):
            return
        ex = self._intro_exercise(state, item, worked_fills)
        self._intro_rungs(state, item, ex)
        self._intro_covered_units(state, item)
        state.last_intro = state.idx
        state.last_intro_at = state.sc.total_duration
        self.mark_delivered_target(state)

    def try_extra(self, state: _BuildState) -> bool:
        """The lesson has run out of other material (§9 "Repetition"): an extra the lesson takes beyond the new-item limit. Only
        a construction the learner can fill at once (#171 B), or one a first build of this lesson already took (#187); never a
        close variant as filler (#218 b1): a form comes in with a purpose (a scene, a frame, a contrast), not to fill time."""
        if state.idx - state.last_intro < 1:
            return False
        taken = {i.id for i in state.introduced} | set(self.embedded) | {i.id for i in state.new_queue}
        while state.planned_left and (state.planned_left[0] in taken or state.planned_left[0] not in self.cur.by_id):
            state.planned_left.pop(0)
        if not state.planned_left and self.remaining_time(state) < state.need_for_new * 0.5:
            return False  # a planned extra was within the limits of the first build, time included: only an unplanned one is counted
        if state.planned_left:  # an extra this lesson takes anyway (a first build took it): now, not at the end
            item = self.cur.by_id[state.planned_left.pop(0)]
            if item.kind == "construction":
                state.cheap_used.append(item.id)
            self.do_intro(state, item)
            self._extras_taken.append(item.id)
            state.closing_reserve = min(state.budget * self.cfg.closing_share, self.closing_cost(state, len(state.introduced) + len(state.new_queue)))
            return True
        if self.components_mode and self.components_total >= self.cfg.new_target:
            return False  # it is new material: it counts against the target like any other path (#218 b3)
        if len(state.cheap_used) >= self.cfg.max_cheap_extra or (cand := self.cheap_construction(taken)) is None:
            return False
        state.cheap_used.append(cand.id)  # a pattern the learner can fill at once, beyond the new-item limit (#171 B)
        if self.components_mode:
            self._charge(cand)
        self.do_intro(state, cand)
        self._extras_taken.append(cand.id)
        state.closing_reserve = min(state.budget * self.cfg.closing_share, self.closing_cost(state, len(state.introduced) + len(state.new_queue)))
        return True

    def remaining_time(self, state: _BuildState) -> float:
        return state.budget - state.closing_reserve - state.sc.total_duration

    def open_run(self, state: _BuildState) -> int:
        """Open items' practices at the end of the script, back to back."""
        run = 0
        for ex in reversed(state.sc.exercises):
            if not (ex.item_ids and ex.item_ids[0] in state.open_today):
                break
            run += 1
        return run

    def form_models_due(self, state: _BuildState, only: str | None = None) -> list[tuple[Item, str]]:
        """(construction, form) pairs to model (#211): the learner knows the construction, the form's note has been heard, and
        the form was not modelled before; the trip profile's priority items first, then curriculum order."""
        taught = state.b.forms_taught()
        out = [
            (c, f) for c in self.cur.items
            if c.kind == "construction" and c.forms and c.id not in state.recent and self.learner.knows(c.id)
            for f in c.forms if f in taught and (only is None or f == only) and f"{c.id}:{f}" not in state.b.forms_modelled
        ]
        return sorted(out, key=lambda cf: state.rank.get(cf[0].id, len(state.rank)))  # stable: curriculum order within a rank

    def do_form_model(self, state: _BuildState, c: Item, form: str) -> bool:
        ex = state.b.model_form(state.sc, c, form)
        if ex is None:
            return False
        self._record([c.id], "recombine", ex.item_ids)
        state.touch(c)
        state.models_done += 1
        state.idx += 1
        state.since_dialogue += 1
        return True

    def do_forms_practice(self, state: _BuildState, form: str) -> None:
        """Right after the note that teaches a form: it is modelled on known constructions, not produced cold (#171, #211):
        the plain sentence, the same sentence in the form, then the form with another filler, heard and asked."""
        for c, f in self.form_models_due(state, form):
            # ``forms_practice`` is how many the note's lesson models straight away; ``forms_models`` caps every lesson, this one included
            if state.models_done >= min(self.cfg.forms_practice, self.cfg.forms_models):
                break
            self.do_form_model(state, c, f)

    def form_model_due_now(self, state: _BuildState) -> bool:
        """A later lesson models a form for a construction the learner has come to know since the note (#211): one or two a lesson,
        spread over its length."""
        return (
            state.models_done < self.cfg.forms_models
            and state.sc.total_duration >= (0.35 + 0.3 * state.models_done) * (state.budget - state.closing_reserve)
            and state.budget - state.closing_reserve - state.sc.total_duration >= 90
            and bool(self.form_models_due(state))
        )

    def do_discriminate(self, state: _BuildState, note) -> None:
        """After a milestone names a pattern, recall two of its examples back to back from
        their own situations: notice, name, discriminate. Known ``transfer_items`` come
        first, so the pattern is applied to new words rather than replaying the same
        examples. An example whose situation isn't usable now (none authored, or a
        construction whose bound fill isn't available) is recalled from its meaning instead,
        so the contrast keeps two recalls whenever two other examples exist (#84). Excludes
        only the item just exercised, and always completes once the milestone has played."""
        just_touched = state.recent[-1] if state.recent else None
        known_transfer = [i for i in note.transfer_items if self.learner.has_met(i) or i in self.exposures]
        # not one the learner's own review asked this morning (#238): the audio does not ask it again, a milestone's follow-up included
        others = list(dict.fromkeys(i for i in known_transfer + note.items if i != just_touched and i in self.cur.by_id and not self.reviewed_today(i)))
        # a situation already narrated in full twice (G12) would come back as a bare meaning cue: prefer the others
        by_situation = [i for i in others if state.b.situation_usable(self.cur.by_id[i]) and state.b.situation_room(self.cur.by_id[i])]
        by_meaning = [i for i in others if i not in by_situation]
        picks = [(i, "situation") for i in by_situation] + [(i, "meaning") for i in by_meaning]
        if len(picks) > 2:
            # the second example contrasts with the first: one that shares no word with it, when there is one («með sykri», then «án mjólkur», not «með mjólk»;
            # lesson 33: the learner found choosing between the two forms hard, and two «með» examples contrast nothing)
            first = {w.lower() for w in _WORD_RE.findall(self.cur.by_id[picks[0][0]].target)}
            other = next((p for p in picks[1:] if not first & {w.lower() for w in _WORD_RE.findall(self.cur.by_id[p[0]].target)}), None)
            if other is not None:
                picks = [picks[0], other]
        for item_id, stage in picks[:2]:
            item = self.cur.by_id[item_id]
            if not (item.kind == "vocab" and self.ask_part(state, item)):  # a part is asked in its sentence, as every other path asks it (#270, #277)
                self.do_recall(state, item, stage, allow_cap=False)
            state.idx += 1
            state.since_dialogue += 1

    def _ready_for_situation(self, state: _BuildState, it: Item) -> bool:
        """Whether recording ``it`` at the situation stage now continues its climb rather
        than skipping stages it hasn't practised (a stage is never lowered afterwards): its
        current stage is at most one step short of ``situation``."""
        ladder = self.ladder(it)
        if "situation" not in ladder:
            return False
        situation_idx = stage_index(ladder, "situation")
        if it.id in self.learner.items:
            st = self.learner.items[it.id]
            cur = st.stage if st.stage in ladder else ladder[0]
        else:
            done = [s for s in self.exposures.get(it.id, []) if s != "intro"]
            cur = done[-1] if done and done[-1] in ladder else ladder[0]
        return stage_index(ladder, cur) >= situation_idx - 1

    def _connect_pair(self, state: _BuildState, pool: list[Item], last_touched_id: str | None, anchor: set[str] | None = None, exchange_only: bool = False) -> list[Item] | None:
        """The pair from ``pool`` for connect(), never one already played this lesson.
        Preference: an authored bridge (in its authored order), then two items sharing a
        topic, then any pair; within a tier, the items least used in earlier connects.

        ``anchor`` requires one of the pair to come from it (an arc's own material);
        ``exchange_only`` allows authored bridges only. ``last_touched_id`` goes second in
        a non-bridge pair rather than repeating immediately. ``None`` if no pair is left."""
        seen: set[str] = set()
        valid: list[Item] = []
        for it in pool:
            if it.id in seen or not state.b.situation_usable(it) or not self._ready_for_situation(state, it):
                continue
            if not self.usual_item(it):
                continue  # #631: an item the trust check holds back is not said in a scene either («Hvenær er útritun?»)
            if self.is_part(state, it) and self.bare_capped(state, it):
                continue  # a part is not said alone in a scene either: its situation turn counts against the cap (#187)
            if self.short_review(state, it) and self.holds_sentence(it):
                continue  # a sentence that holds it can be said: not the bare word (#187)
            if self.over_hard_cap(state, it):
                continue  # said as often as a lesson allows: not in a scene either (#192)
            if state.connect_item_uses.get(it.id) and self._stable(it):
                continue  # a stable item takes part in one connect a lesson (#151)
            if (frame := state.b.number_frame_of(it)) is not None and state.b.frame_spent(state.sc, frame):
                continue  # #451 step 3b: a number frame asked as often as a lesson allows is not asked in a scene either (review of #539)
            seen.add(it.id)
            valid.append(it)
        def search(cands: list[Item]) -> tuple | None:
            found: tuple | None = None
            for i, a in enumerate(cands):
                for j in range(i + 1, len(cands)):
                    b_ = cands[j]
                    if frozenset((a.id, b_.id)) in state.connect_pairs_used:
                        continue
                    if anchor is not None and a.id not in anchor and b_.id not in anchor:
                        continue
                    if b_.partner_cue and b_.partner_cue_after == a.id:
                        pair, tier = [a, b_], 0
                    elif a.partner_cue and a.partner_cue_after == b_.id:
                        pair, tier = [b_, a], 0
                    else:
                        if exchange_only:
                            continue
                        pair = [a, b_]
                        tier = 1 if a.topics and b_.topics and a.topics[0] == b_.topics[0] else 2
                    reuse = state.connect_item_uses.get(a.id, 0) + state.connect_item_uses.get(b_.id, 0)
                    key = (tier, reuse, i, j)
                    if found is None or key < found[0]:
                        found = (key, pair)
            return found

        best: tuple | None = None
        # a pair of items whose sentences have not been said as often as a lesson allows, and not the item just
        # practised (#192: a recall, then a pair that asks the same line in the same situation again), when one can be made
        not_last = [it for it in valid if not (state.recent and it.id == state.recent[-1])]
        for cands in ([it for it in not_last if not self.over_utterance_cap(state, it)], not_last, [it for it in valid if not self.over_utterance_cap(state, it)], valid):
            best = search(cands)
            if best is not None:
                break
        if best is None:
            return None
        (tier, *_), pair = best
        if tier != 0 and pair[0].id == last_touched_id:
            pair = [pair[1], pair[0]]
        return pair

    def not_due_stable(self, state: _BuildState, it: Item) -> bool:
        return self._stable(it) and self.learner.review_priority(it.id, self.today) < 1.0

    def pick_consolidation(self, state: _BuildState) -> Item | None:
        """Issue #151: today's new item least practised so far (then the earliest
        introduced), not just exercised, under ``consolidations_per_item`` extra recalls."""
        cands = [
            it for it in state.introduced
            if it.id not in state.recent and state.consolidations.get(it.id, 0) < self.cfg.consolidations_per_item and not self.bare_capped(state, it)
        ]
        return min(cands, key=lambda it: len(self.exposures.get(it.id, [])), default=None)

    def continue_substitution(self, state: _BuildState) -> Item | None:
        """The construction of a substitution drill that was the last exercise, while it
        can make another sentence: a run stays in one frame (#151)."""
        last = state.sc.exercises[-1] if state.sc.exercises else None
        if last is None or last.kind != "generative" or not last.item_ids or last.item_ids[0] not in state.substitutions:
            return None
        c = self.cur.by_id[last.item_ids[0]]
        if state.substitutions[c.id] < self.cfg.substitutions_per_construction and state.b.recombine_status(c, met_fills=True) == "novel":
            return c
        return None

    def do_substitution(self, state: _BuildState, c: Item) -> None:
        state.substitutions[c.id] = state.substitutions.get(c.id, 0) + 1
        ex = self.recall_ex(state, c, "recombine", met_fills=True)
        if ex is None:
            return
        self._record([c.id], ex.stage or "recombine", ex.item_ids)
        state.touch(c)

    def fresh_arc(self, state: _BuildState) -> list[Item] | None:
        """A fresh arc of new material rather than a second review pass: the new-item cap bounds an arc, not the lesson
        (see _may_start_arc). Only once the review pool ran dry (a first lesson still ends short on purpose) and the
        previous arc is fully introduced (a queued prereq would look ready to select_new)."""
        if not (state.reviews_used and not state.new_queue and state.remaining >= state.need_for_new
                and self._may_start_arc(state.current_arc_id + 1, state.early_tier, far_short=state.sc.total_duration < state.budget / 2)):
            return None
        return self.select_new(self.arc_size(state, capped=state.early_tier < 2), exclude=self.taught(state) | state.deferred) or None

    def pick_substitution(self, state: _BuildState, scene_only: bool = True) -> Item | None:
        """Issue #151: a construction past its hint stages (met before, not failed; if
        stable, due or rested, as for early reviews) that can still make a sentence not
        heard this lesson, its slots filled with words met before, under
        ``substitutions_per_construction``. The one just drilled goes on while it can, so a
        run swaps words in one frame («Talar þú dönsku?» → «… japönsku?»); then
        constructions sharing a topic with today's new items, the least used, and
        curriculum order."""
        restrict = state.scene_cons if scene_only else None
        if (c := self.continue_substitution(state)) is not None and (restrict is None or c.id in restrict):
            return c
        today_topics = {t for it in state.introduced for t in it.topics}
        best: tuple | None = None
        for c in self.cur.items:
            if c.kind != "construction" or c.id in state.recent:
                continue
            if self.reviewed_today(c.id) and not self.taught_today(c.id):
                # the learner's own review asked it this morning (#238). Not unlocked by a part's sentence going through it: «Ég er að leita að
                # hótelinu.» (the form's practice, in the frame it was taught in, #270) then made the pattern a substitution run of its own
                continue
            if restrict is not None and c.id not in restrict:
                continue  # a parallel of a target expression of the lesson's scene, never a run of unrelated known patterns (#238)
            if state.substitutions.get(c.id, 0) >= self.cfg.substitutions_per_construction:
                continue
            st = self.learner.items.get(c.id)
            today = any(s not in ("intro", "hinted") for s in self.exposures.get(c.id, []))
            past_hints = st is not None and st.stage not in ("intro", "hinted") and st.last_outcome != "not_recalled"
            if not (today or past_hints):
                continue
            if not today and self._stable(c) and not self._may_review(c.id):
                continue  # a stable frame rests like any stable item, or the same one opens every lesson (#94)
            key = (not set(c.topics) & today_topics, state.b.construction_counts.get(c.id, 0), state.substitutions.get(c.id, 0), c.order)  # #180: the pattern with the fewest sentences first
            if (best is None or key < best[0]) and state.b.recombine_status(c, met_fills=True) == "novel":
                best = (key, c)
        return best[1] if best else None

    def do_connect(self, state: _BuildState, prefer: list[Item] | None = None) -> bool:
        """One connect() exercise; ``False`` if no unused pair is left. ``prefer`` scopes it
        to an arc's items (default: this lesson's introductions). An authored exchange
        anchored in that scope comes first, then a pair from the scope alone, then a wider
        pair; for an arc, the wider pair must still include one of its items."""
        just_touched = state.recent[-1] if state.recent else None
        preferred = prefer if prefer is not None else state.introduced
        rest = [it for it in state.introduced if it not in preferred] + [self.cur.by_id[i] for i in self.learner.items if i in self.cur.by_id and not self.reviewed_today(i)]
        scope = {it.id for it in preferred}
        candidates = self._connect_pair(state, list(preferred) + rest, just_touched, scope, exchange_only=True) if scope else None
        exchanged = self.dialogues_played or any(e.kind == "connect" and e.stage == "exchange" for e in state.sc.exercises)
        if candidates is None and prefer is None and not exchanged:
            # no partner exchange yet this lesson (#48): an authored one among items in play,
            # before a pair of today's items with no exchange between them (#151 left
            # lesson 4 of the course without one once its new items had no bridge)
            in_play = [it for it in rest if (self._may_review(it.id) or it.id in self.exposures) and not self.not_due_stable(state, it)]
            candidates = self._connect_pair(state, list(preferred) + in_play, just_touched, exchange_only=True)
        if candidates is None:
            candidates = self._connect_pair(state, list(preferred), just_touched)
        if candidates is None:
            anchor = scope if prefer is not None else None
            live = rest
            if anchor is None:
                # nothing ties the pair to today's material: items in play today (due, or
                # practised this lesson) or rested long enough to review early first, or the
                # same well-known exchange opens lesson after lesson whatever its interval (#94).
                # A stable item only when due, whatever it did earlier today (#151)
                live = [it for it in rest if (it.id in self.exposures or self._may_review(it.id)) and not self.not_due_stable(state, it)]
            candidates = self._connect_pair(state, list(preferred) + live, just_touched, anchor)
            if candidates is None and live is not rest:
                # still better than ending the lesson on a drill streak nothing else breaks
                candidates = self._connect_pair(state, list(preferred) + [it for it in rest if not self.not_due_stable(state, it)], just_touched, anchor)
            if candidates is None:
                return False
        ex = state.b.connect(state.sc, candidates)
        state.connect_pairs_used.add(frozenset(i.id for i in candidates))
        for item in candidates:
            state.connect_item_uses[item.id] = state.connect_item_uses.get(item.id, 0) + 1
        self._record([i.id for i in candidates], "situation", ex.item_ids)
        for item in candidates:
            state.touch(item)
        return True

    def play_heard_theme(self, state: _BuildState, theme, n: int) -> None:
        state.scenes.play_heard_theme(theme, n)
        state.since_dialogue = 0

    def theme_due(self, state: _BuildState) -> bool:
        return (
            state.scenes.theme_plays < len(state.theme_marks)
            and state.sc.total_duration >= state.theme_marks[state.scenes.theme_plays] * (state.budget - state.closing_reserve)
            and state.budget - state.closing_reserve - state.sc.total_duration >= 90
        )

    def play_refresh(self, state: _BuildState, due_only: bool) -> bool:
        """The next light-review sentence of a known construction (its time has come, or, in an idle
        lesson, any); a construction with no sentence left that hasn't been heard is dropped."""
        for entry in list(state.refresh_timeline):
            if due_only and entry[0] > state.sc.total_duration:
                break
            if entry[2].id in state.recent:
                continue
            state.refresh_timeline.remove(entry)
            ex = state.b._recombine(state.sc, entry[2], met_fills=True)
            if ex is None:
                continue
            self._record([entry[2].id], "recombine", ex.item_ids)
            state.touch(entry[2])
            state.refresh_done[entry[2].id] = state.refresh_done.get(entry[2].id, 0) + 1
            return True
        return False

    def start_arc(self, state: _BuildState, more: list[Item]) -> None:
        """A fresh arc of new material: its first item now, the rest queued (an arc's
        introductions are spaced out by the review fillers, and by the lesson's schedule)."""
        state.current_arc_id += 1
        state.arc_target[state.current_arc_id] = len(more)
        state.new_queue.extend(more[1:])
        self.do_intro(state, more[0])
        # the review fillers (rested items, then the second pass) space out the
        # arc's introductions and reactivations, or they would come back to back
        if state.early_tier == 0:
            state.early_tier = 1
            state.reviews.extend(self.load_early(state, rested_only=True))
        if state.passes < self.cfg.max_review_passes:
            state.passes += 1
            state.reviews.extend(self._second_pass(state.reviews_used, state.recent))
        # the closing block recalls every introduced item: reserve for the new ones too
        state.closing_reserve = min(state.budget * self.cfg.closing_share, self.closing_cost(state, len(state.introduced) + len(state.new_queue)))

    def known_now(self, state: _BuildState) -> set[str]:
        words = set(state.known_at_start)
        for item_id in self.taught(state):
            words.update(self._fixed_text_words(self.cur.by_id[item_id]))
        return words

    def mark_delivered_target(self, state: _BuildState) -> None:
        if self.cfg.new_target is None or state.delivered_at is not None:
            return
        if sum(self.component_by_item.get(i, 0.0) for i in self.taught(state)) >= self.cfg.new_target:
            state.delivered_at = state.sc.total_duration

    def new_material_done(self, state: _BuildState) -> bool:
        """No more new material comes today: the target taught and nothing queued, or (#294) nothing more can be selected and what is queued can
        no longer be afforded."""
        if state.delivered_at is not None:
            return not state.new_queue
        # #294: select_new charges an item when it selects it, mark_delivered_target counts what was taught; an item selected and then not introduced (the time ran
        # out, a reordering) leaves them apart until the build gives the charge back at its end. Once nothing more can be selected and what is queued can no longer
        # be afforded, the second half starts anyway: it is what keeps the lesson a scene lesson (H4, H12), whatever the arithmetic of the new-item unit says.
        return self.components_mode and self.components_total >= self.cfg.new_target and (not state.new_queue or self.remaining_time(state) < state.need_for_new)

    def rotation_on(self, state: _BuildState) -> bool:
        done = self.new_material_done(state)
        if done and state.delivered_at is None:
            state.guard_used = True  # the second half started through the guard, the target not counted as taught
        return done

    def scene_levels(self, state: _BuildState) -> list[tuple]:
        """The levels a listening exercise may take its scene from: the lesson's own, then those already played."""
        out: list[tuple] = []
        if state.theme_pick and (self.rotation_on(state) or state.scenes.theme_plays > 0):  # before the target the lesson's own scene only once it has been played (#273)
            out.append((state.theme_pick[0], state.theme_pick[1]))
        for t in self.cfg.themes:
            out += [(t, n) for n in range(min(self.learner.themes_done.get(t.id, 0), len(t.levels))) if (t, n) not in out]
        return [(t, n) for t, n in out if self.usual_level(t, n)]  # the trust check (#631): no listening task from a level it passes over

    def level_scene(self, state: _BuildState, theme, n: int) -> str:
        """What the narrator says to name the scene a listening task's line is taken from. The lesson's own scene is named too (#427, lesson 40:
        a catch task opened on small talk's closing «Gaman að spjalla við þig!» with nothing before it): a line taken out of its exchange needs
        its place, whichever scene it comes from."""
        return level_dialogue(theme, n, self.cur.known_lang).setting

    def heard_lately(self, state: _BuildState, answer: str) -> bool:
        """#339 (lesson 40): the tour's level heard again said «Hér stoppum við í tuttugu mínútur.», and 35 s later a pick-out asked «How long do
        we stop?»: the answer was remembered, not found. True when a line spoken in the last ``pick_out_heard_window_s`` seconds holds ``answer``."""
        words = [w.lower() for w in _WORD_RE.findall(answer)]
        if not words:
            return False
        back = 0.0
        for seg in reversed(state.sc.segments):
            if back > self.cfg.pick_out_heard_window_s:
                break
            back += seg.duration
            if seg.type in ("speak", "answer") and seg.text:
                said = [w.lower() for w in _WORD_RE.findall(seg.text)]
                if any(said[k : k + len(words)] == words for k in range(len(said) - len(words) + 1)):
                    return True
        return False

    def emit_listening_task(self, state: _BuildState, task, room: float | None = None) -> bool:
        if task is None:
            return False
        key = key_of(task)
        if key in state.used_listening_tasks:
            return False
        if task.kind == "pick_out" and (task.pattern in state.turns_heard_lately or self.heard_lately(state, task.answer)):
            # the turn's value heard least recently comes first (#417): when it was just said aloud, the turn sits this lesson out rather than
            # give a value it gave before, the one it gave last perhaps (a turn never gives one value twice in a row)
            state.turns_heard_lately.add(task.pattern)
            return False
        if task.kind == "pick_out" and state.picks_by_pattern[task.pattern] >= self.cfg.max_pick_outs_per_pattern:
            return False
        if task.kind == "catch_unknown" and task.answer.lower() in state.caught_words:
            return False
        if append_task(state.b, state.sc, task, self.remaining_time(state) if room is None else room) is None:
            if task.kind == "pick_out":
                # #589: the turn's first value does not fit the time left; its next one may be the value it gave last, so the turn sits the
                # lesson out, as it does when its value was just heard (a turn never gives one value twice in a row)
                state.turns_heard_lately.add(task.pattern)
            return False
        state.used_listening_tasks.add(key)
        if task.kind == "pick_out":
            state.picks_by_pattern[task.pattern] += 1
            state.pick_outs_heard.append(task.pattern)  # the turn (its wordings and probes): for the learner they are the same question again; the cap per lesson counts the same (#339 review)
            state.pick_out_answers_heard.extend([pick_out_answer_key(task.pattern, task.answer), task.source])
            state.scenes.numbers_heard.extend(number_words(task.line))
        else:
            state.caught_words.add(task.answer.lower())
            state.caught_now.append(task.answer.lower())
        return True

    def pick_out_tasks(self, state: _BuildState):
        """Lines of a scene's partner that hold information to find (#248 step 2): a line with two pieces first (the question names one), then a single
        piece in wording the learner hasn't drilled; the lesson's own scene before the others, which are named aloud. A drilled frame plus its answer is
        an echo and is not a pick-out."""
        known = self.known_now(state)
        cands = []
        # How tired a turn is: its line's number words (#451 step 3: each counts the times the lesson has said it so far, below, and one more when it
        # was in a pick-out line in the last ``number_rest_lessons``), and its rest (``rest_tired``, #775). Among the turns not heard in the last
        # ``pick_out_rested_lessons``, the least tired comes first; a turn heard that recently comes after all of them, whatever its numbers (review of
        # #515: ordered by its numbers alone, a turn with no number was asked six lessons running)
        # in this lesson: every time a number word was said so far, by any voice and in any exercise (the reviews' prices, the number choice, a
        # dialogue), not only as a pick-out's answer: the pick-outs are the part of the lesson that can choose, so they avoid what the rest has said
        tired_of = state.scenes.number_tired()
        said_now = [g.text for g in state.sc.segments if g.type in ("speak", "answer") and g.text and g.lang == self.cur.target_lang]
        # #451 step 3c (the owner: the same load, a second purpose): among lines equally tired, one whose 1–4 form shows the gender the lesson has said
        # least comes first, then any other line with a form of 1–4, then a line with none: a number heard for its information also practises the form
        genders_now = Counter(gd for text in said_now for gd in form_genders(text))

        def form_need(say: str) -> tuple[int, int]:
            genders = form_genders(say)
            return (0, min(genders_now[gd] for gd in genders)) if genders else (1, 0)
        for rank, (t, n) in enumerate(self.scene_levels(state)):
            level = t.levels[n]
            for k, turn in enumerate(level.turns):
                if turn.who != "partner":
                    continue
                for v, ln in enumerate([*turn.lines(), *turn.listen_lines()]):
                    for pi, probe in enumerate(ln.probes):
                        heard_in = self.learner.listening_log.get(f"theme:{t.id}:{n + 1}:{k}", 0)
                        # within the turn, the answer's value heard least recently, whatever line says it: its other values and its other piece
                        # come in turn (#339, lesson 37: «klukkan hálf þrjú» every time, so the answer was remembered, not heard; review of #417: two
                        # wordings of «tíu mínútur» are the same answer)
                        answer_in = self.learner.listening_log.get(pick_out_answer_key(f"theme:{t.id}:{n + 1}:{k}", probe["answer"]), 0)
                        line_in = self.learner.listening_log.get(f"theme:{t.id}:{n + 1}:{k}:{v}:{pi}", 0)  # then, for one value, the line heard least recently
                        tired = tired_of(ln.say)  # the whole line the learner hears, not only the answer
                        cands.append(((tired, (t.id, n, k), heard_in, answer_in, line_in, form_need(ln.say), 0 if len(ln.probes) > 1 else 1, 0 if rank == 0 and state.theme_pick else 1, self.rng.random()), t, n, k, v, pi, ln, probe))
        # Within a turn, #339's rule stands: never the value it gave last while it has another the learner can be asked (review: «hundrað» twice in a row);
        # among the others, the least tired, then the one heard least recently. A turn is as tired as the value it would give, and a value that cannot be
        # asked yet (a word the learner does not know) does not speak for it
        tasks = [
            (c, partner_pick_out(c[6], c[7], known, self.cur.known_lang, source=f"theme:{c[1].id}:{c[2] + 1}:{c[3]}:{c[4]}:{c[5]}", scene=self.level_scene(state, c[1], c[2]),
                                 speaker=c[1].levels[c[2]].partner_speaker))
            for c in cands
        ]
        values: dict[tuple, set[int]] = {}
        for c, task in tasks:
            if task is not None:
                values.setdefault(c[0][1], set()).add(c[0][3])
        last = {turn: max(vs) for turn, vs in values.items() if len(vs) > 1 and max(vs) > 0}

        def within(c) -> tuple:
            (tired, turn, _, answer_in, line_in, need, *_rest) = c[0]
            return (answer_in == last.get(turn), tired, answer_in, need, line_in)

        turn_tired: dict[tuple, int] = {}
        for c, task in sorted(tasks, key=lambda ct: (ct[0][0][1], within(ct[0]))):
            if task is not None:
                turn_tired.setdefault(c[0][1], (c[0][0], c[0][5]))  # the value the turn would give: how tired, and what form of 1–4 it says
        now = self.learner.next_lesson_number()

        def order(ct) -> tuple:
            key = ct[0][0]
            return pick_out_turn_order(key[2], turn_tired.get(key[1], (0, (1, 0))), within(ct[0]), tuple(key[6:]), now, self.cfg.pick_out_rested_lessons)

        for c, task in sorted(tasks, key=order):
            yield task

    def catch_unknown_tasks(self, state: _BuildState):
        """Lines of a scene's partner with one word the learner does not know, whose meaning is authored: the lesson's own scene first."""
        repair = self.cur.by_id.get(REPAIR_ITEM)
        if repair is None or not self.can_say_item(repair.id):
            return
        known = self.known_now(state)
        for t, n in self.scene_levels(state):
            lines = catchable_lines(t.levels[n])
            self.rng.shuffle(lines)
            for k, v, ln in lines:
                yield catch_unknown(
                    ln.say, ln.word_glosses, known, self.cur.known_lang, repair, repair_known=True,
                    source=f"theme:{t.id}:{n + 1}:{k}:{v}", scene=self.level_scene(state, t, n), speaker=t.levels[n].partner_speaker,
                    line_meaning=ln.meaning_ja if self.cur.known_lang.split("-")[0].lower() == "ja" else ln.meaning,
                )

    def listening_available(self, state: _BuildState) -> bool:
        """The rotation is on and something to hear is left (a scene to hear again, a pick-out or an unknown word to catch): then a
        substitution run and the refresh sentences wait for it. With nothing to hear they go on, as before, so the lesson does not end short."""
        if not self.rotation_on(state):
            return False
        if self.remaining_time(state) >= 90 and len(state.scenes.heard_plays) < self.cfg.heard_theme_plays and state.scenes.heard_candidates():
            return True
        def fresh(tasks) -> bool:
            return any(
                t is not None and key_of(t) not in state.used_listening_tasks
                and not (t.kind == "pick_out" and state.picks_by_pattern[t.pattern] >= self.cfg.max_pick_outs_per_pattern)
                and not (t.kind == "catch_unknown" and t.answer.lower() in state.caught_words)
                for t in tasks
            )

        return fresh(self.pick_out_tasks(state)) or fresh(self.catch_unknown_tasks(state))

    def last_scene_end(self, state: _BuildState) -> float:
        """The lesson time at which the last scene unit ended (a conversation, a pick-out, a catch task); 0 when there was none. Read from the segments, which are
        always current: an exercise's ``start`` and ``duration`` are only filled in by ``retime()`` when the lesson is done (#275 review)."""
        scene = {e.index for e in state.sc.exercises if e.kind in SCENE_UNIT_KINDS}
        t = end = 0.0
        for seg in state.sc.segments:
            t += seg.duration
            if seg.exercise in scene:
                end = t
        return end

    def last_kinds_same(self, state: _BuildState, k: int = 3) -> str | None:
        tail = [e.kind for e in state.sc.exercises if e.kind != "opening"][-k:]
        return tail[0] if len(tail) == k and len(set(tail)) == 1 else None

    def emit_second_half(self, state: _BuildState, kind: str) -> bool:
        if kind == "heard":
            if self.remaining_time(state) >= 90 and (ht := state.scenes.pick_heard_theme()) is not None:
                self.play_heard_theme(state, *ht)
                return True
            return False
        if kind == "pick_out":
            return any(self.emit_listening_task(state, task) for task in self.pick_out_tasks(state))
        if kind == "catch_unknown":
            return any(self.emit_listening_task(state, task) for task in self.catch_unknown_tasks(state))
        if (kind == "today" and not state.subject_choices and state.sc.total_duration >= self.cfg.subject_choice_at * state.budget and self.remaining_time(state) >= 60
                and (subjects := self.subject_candidates())):
            # #528 step 1 (the long run's second item): once a lesson, a sentence the learner says with «ég» said with two other subjects. Past
            # its scheduled time (``subject_choice_at``) it takes a today's-items turn, ahead of the number choice and the word said of him and
            # of her, when the main loop has not placed it (a new block, a model just before). Never earlier: review of #531, a today's turn
            # at 6:35 played it seven minutes before its time. The sentences take turns across lessons, and so do the pairs of subjects
            self.play_subject_choice(state, subjects)
            return True
        if (kind == "today" and not state.noun_choices and state.sc.total_duration >= self.cfg.noun_choice_at * state.budget and self.remaining_time(state) >= 60
                and (nouns := self.form_choice_pool())):
            # #528 step 2 (the long run): once a lesson, a noun the learner has in two forms said in the sentence of each, the case named, then
            # each asked (the owner, #528: «a coach who makes me choose the right case»). #548 step 1: past its scheduled time
            # (``noun_choice_at``) it takes a today's-items turn, ahead of the number choice, when the main loop has not placed it; never earlier
            self.play_noun_choice(state, nouns)
            return True
        if kind == "today" and not state.number_choices and self.remaining_time(state) >= 75:
            # #439 step 1b: once a lesson, today's-items turn first plays one number's known lines of different genders side by side, the form said
            # as the noun's choice; a drill in a drill's turn, so the listening the rotation brings is untouched
            if self.play_number_choice(state):
                return True
        if (kind == "today" and not state.said_of_choices and self.remaining_time(state) >= 60 and self.last_kinds_same(state) not in ("recall", "generative")
                and any(i.id not in state.recent and not self.saturated(state, i) and i.id not in state.b.plain for i in state.introduced) and (said_of := self.said_of_candidates())):
            # #439 step 2: once a lesson, a gendered word the learner knows said of him and of her, in a today's-items turn the number choice
            # did not take (it comes first: the owner asked for the forms of 1–4 first). Only where a drill of today's items would play: a turn
            # that has none passes to the listening (a simulated course lost 4 of its 80 listening tasks to it)
            ex = state.b.said_of_choice(state.sc, said_of[state.sc.lesson_number % len(said_of)])
            state.said_of_choices.append(ex.label)
            return True
        if (kind == "today" and not state.agreement_choices and self.remaining_time(state) >= 60 and self.last_kinds_same(state, 1) != "model"
                and (agreeing := self.agreement_choice_candidates(practised=True))):
            # lesson 95 («many colours, and the forms that follow the gender are hard to get used to»): once a lesson, the day a pattern whose
            # word follows its noun's gender is practised, one of its words in a noun of each gender side by side, then each asked
            construction, lines = agreeing[state.sc.lesson_number % len(agreeing)]
            ex = state.b.agreement_choice(state.sc, construction, lines)
            state.agreement_choices.append(ex.label)
            return True
        if kind == "today" and self.last_kinds_same(state) not in ("recall", "generative"):
            # #273: an item whose sentence was asked in the last minute goes last. A plain number has had its one recall and waits for the closing
            # (#439 step 1a, lesson 49 as reviewed: «sextán» asked again here as «It costs sixteen thousand krónur.» and «Are you sixteen years old?»)
            for it in sorted((i for i in state.introduced if i.id not in state.recent and not self.saturated(state, i) and i.id not in state.b.plain), key=lambda i: (self.sentence_lately(state, i), len(self.exposures.get(i.id, [])))):
                stage = self._harder_than_today(it)
                if stage == "dialogue":
                    stage = self.below_dialogue(it)
                if stage in ("intro", "cloze", "hinted"):
                    stage = "meaning"
                if stage == "recombine":
                    stage = self.recombine_or_instead(it)
                if self.do_recall(state, it, stage):
                    return True
        return False

    def generated_run(self, state: _BuildState) -> int:
        run = 0
        for ex in reversed(state.sc.exercises):
            if ex.kind != "generative":
                break
            run += 1
        return run

    def ear_alternative(self, state: _BuildState, remaining: float) -> bool:
        """Something to put between generated sentences (#238): a theme level to hear again or a listening dialogue."""
        heard_left = len(state.scenes.heard_plays) < self.cfg.heard_theme_plays and bool(state.scenes.heard_candidates())
        return remaining >= 90 and (heard_left or self.listening_dialogue() is not None)

    def play_number_choice(self, state: _BuildState) -> bool:
        """#439 step 1b: one number's known lines of different genders side by side; False when no number has them."""
        lines = pick_choice(choice_lines(self.number_choice_candidates()), state.sc.lesson_number)
        if not lines:
            return False
        ex = state.b.number_choice(state.sc, lines)
        state.number_choices.append(ex.label)
        return True

    def play_noun_choice(self, state: _BuildState, nouns: list) -> None:
        """#528 step 4: the choice whose form is newest to the learner first (``ItemState.introduced_lesson``: the form brought in the lesson
        before is set as a choice the day after), while one was introduced in the last three lessons; else they take turns by lesson. ``nouns``:
        ``form_choice_pool``'s entries, an authored contrast (#548) or a noun's forms in their frames (#539)."""
        def newest(entry) -> int:
            ids = entry[1].requires if entry[0] == "contrast" else [it.id for it, *_ in entry[1]]
            return max((st.introduced_lesson if (st := self.learner.items.get(i)) else 0) for i in ids)

        latest = max(newest(c) for c in nouns)
        if latest >= state.sc.lesson_number - 3:
            nouns = [c for c in nouns if newest(c) == latest]
        entry = nouns[state.sc.lesson_number % len(nouns)]
        ex = state.b.contrast_choice(state.sc, entry[1], entry[2]) if entry[0] == "contrast" else state.b.noun_choice(state.sc, entry[1])
        state.noun_choices.append(ex.label)

    def play_subject_choice(self, state: _BuildState, subjects: list) -> None:
        """#528 step 1: the sentences take turns across lessons, and so do the pairs of subjects."""
        turn = state.sc.lesson_number
        item, keys = subjects[turn % len(subjects)]
        start = turn % len(keys)
        pair = [keys[start], keys[(start + 1) % len(keys)]]
        ex = state.b.subject_choice(state.sc, item, pair)
        state.subject_choices.append(ex.label)
        state.subject_played.append((item, pair))

    def _step_scheduled(self, state: _BuildState) -> bool | str:
        """What comes at its set time, before any other step: the subject, noun and number choices, and the listening before the closing (#421)."""
        if (not state.subject_choices and state.sc.total_duration >= self.cfg.subject_choice_at * state.budget and state.remaining >= 60 and not self.in_new_block(state)
                and self.last_kinds_same(state, 1) != "model" and (subjects := self.subject_candidates())):
            self.play_subject_choice(state, subjects)  # scheduled, not left to spare time (``subject_choice_at``)
            return _AGAIN
        if (not state.noun_choices and state.sc.total_duration >= self.cfg.noun_choice_at * state.budget and state.remaining >= 60 and not self.in_new_block(state)
                and self.last_kinds_same(state, 1) != "model" and (nouns := self.form_choice_pool())):
            self.play_noun_choice(state, nouns)  # #548 step 1: scheduled, as the subject choice is (``noun_choice_at``)
            return _AGAIN
        if (not state.number_choices and state.sc.total_duration >= self.cfg.number_choice_by * state.budget and state.remaining >= 75 and not self.in_new_block(state)
                and self.last_kinds_same(state, 1) != "model" and self.play_number_choice(state)):
            return _AGAIN  # #548 step 1: no today's-items turn has played it by ``number_choice_by``
        if self.components_mode and state.delivered_at is not None and state.introduced and state.remaining <= 24 * ((len(state.introduced) - 1) // 3):
            # the listening the closing's run of recalls used to hold (#248: one after every third), now in the last stretch before it (#421,
            # lesson 38: inside the closing it felt nested); with nothing to hear, the lesson goes on as before
            if state.pre_closing_listening is None:
                state.pre_closing_listening = (len(state.introduced) - 1) // 3
            if state.pre_closing_listening > 0 and self.last_kinds_same(state, 1) not in LISTENING_TASK_KINDS:
                state.pre_closing_listening -= 1
                if any(self.emit_listening_task(state, t) for t in self.pick_out_tasks(state)) or any(self.emit_listening_task(state, t) for t in self.catch_unknown_tasks(state)):
                    return _AGAIN
        return False

    # 0. drill streak too high: break it with a dialogue, else a note, else a connect(),
    #    before anything that would be one more isolated recall (step 1 included).
    #    If none works, end the lesson rather than extend the streak.
    def _step_break_streak(self, state: _BuildState) -> bool | str:
        acted = False
        if state.drill_streak >= self.cfg.drill_streak_limit:
            dlg = None if self.in_new_block(state) else self.eligible_dialogue()
            if dlg is not None:
                self._play_dialogue(state.sc, dlg)
                state.since_dialogue = 0
                acted = True
            if not acted and state.remaining >= 40:
                # the aside ration may be spent already; a small separate allowance
                # (max_streak_relief_notes) keeps streak relief from becoming unlimited asides
                ration_left = self._note_budget_left()
                if ration_left or (state.streak_relief_notes_used < self.cfg.max_streak_relief_notes and self._total_notes_left()):
                    note = self._pick_note(None)
                    if note is not None:
                        self._play_note(state.sc, note)
                        acted = True
                        if not ration_left:
                            state.streak_relief_notes_used += 1
            if not acted and state.remaining >= 40 and not self.in_new_block(state):
                acted = self.do_connect(state)
            if not acted and state.remaining >= 90 and not self.in_new_block(state) and (ld := self.listening_dialogue()) is not None:
                self._play_listening(state.sc, *ld)
                state.since_dialogue = 0
                acted = True
            if not acted and state.new_queue and state.remaining >= state.need_for_new:
                self.do_intro(state, state.new_queue.popleft())  # the last relief: the next new item, before its time
                acted = True
            if (
                not acted
                and not state.new_queue
                and state.reviews_used
                and state.current_arc_id + 1 < self.cfg.max_arcs
                and state.remaining >= state.need_for_new
                and (more := self.select_new(self.arc_size(state), exclude=self.taught(state) | state.deferred))
            ):
                self.start_arc(state, more)  # or the next arc, before its time
                acted = True
            if not acted and state.reviews_used and (sub := self.pick_substitution(state)) is not None:
                self.do_substitution(state, sub)  # a generative exercise breaks the streak too: a known pattern, other words
                acted = True
            if not acted and self.play_refresh(state, due_only=False):
                acted = True  # a sentence of a known construction, with other fillers, breaks a streak too
            if not acted and self.try_extra(state):
                acted = True
            if not acted and state.remaining >= 40:
                # a sentence for one of today's short items breaks it as well (and is the practice it lacks)
                for it in sorted(state.introduced, key=lambda i: len(self.exposures.get(i.id, []))):
                    if it.id not in state.recent and len(state.sentence_used.get(it.id, ())) < self.cfg.max_sentence_uses and self.sentence_practice(state, it):
                        acted = True
                        break
            if not acted and state.remaining >= 40:
                return _END  # nothing breaks the streak: the lesson ends here
            # under 40 s before the closing, nothing above may start (each needs 40 s); the streak goes on rather than the lesson ending
            # short and today's last reactivations lost (#425: a conversation's closing line moved a 15-minute first lesson past the mark)
        return acted

    # 0b. an arc's own connected-use moment, once every item of the arc is ready for a
    #     situation: an authored exchange if one fits, else a mixed review of its items.
    #     Scoped to that arc's items; attempted once even if it finds nothing.
    def _step_arc_connect(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and state.remaining >= 40:
            ready_arc = next(
                (
                    aid
                    for aid in state.arc_items
                    if aid not in state.arc_connect_attempted
                    and len(state.arc_items[aid]) >= state.arc_target.get(aid, 0)
                    and all(self._ready_for_situation(state, it) for it in state.arc_items[aid])
                ),
                None,
            )
            if ready_arc is not None:
                if self.do_connect(state, prefer=state.arc_items[ready_arc]):
                    acted = True
                state.arc_connect_attempted.add(ready_arc)
        return acted

    # 0b'. no kind of exercise runs on for more than three once the target is delivered (#248): the rotation comes in between
    def _step_rotation_variety(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and self.rotation_on(state) and (run_kind := self.last_kinds_same(state)) not in (None, "intro", "note"):
            acted = state.rotation.play(partial(self.emit_second_half, state))
        return acted

    # 0b''. #273: a scene unit at least every ``scene_unit_interval`` seconds, before the target is delivered too: a pick-out or a catch task in a
    #       scene already played, or a scene heard again; it comes from the rotation the second half has, so the variety rule holds
    def _step_scene_unit(self, state: _BuildState) -> bool | str:
        acted = False
        if (
            not acted and state.introduced and state.remaining >= 90 and state.idx - state.last_intro >= 1
            and state.sc.total_duration - self.last_scene_end(state) >= self.cfg.scene_unit_interval
        ):
            at = state.sc.total_duration
            acted = state.rotation.play(lambda kind: kind != "today" and self.emit_second_half(state, kind))
            if acted:
                state.scene_units_placed.append(round(at, 1))
        return acted

    # 0c. a substitution run goes on in its frame before anything else is fitted in (#151)
    def _step_substitution_run(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and self.generated_run(state) < self.cfg.generated_run_max and not self.in_new_block(state) and not self.listening_available(state) and (sub := self.continue_substitution(state)) is not None:
            self.do_substitution(state, sub)
            acted = True
        return acted

    # 0d. an open item's practice whose time has come (#149)
    def _step_open_item(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and not self.in_new_block(state) and state.drill_streak < self.cfg.drill_streak_limit - 1:  # leave room for a non-recall exercise
            for entry in state.open_timeline:
                if entry[0] > state.sc.total_duration:
                    break
                if entry[2].id in state.recent:
                    continue
                state.open_timeline.remove(entry)
                self.do_recall(state, entry[2], entry[3])
                acted = True
                break
        return acted

    # 0h. the slow, split model of a word the learner reported hard to say (#337): owed in the next lesson, whether or not the item is practised in it
    def _step_hard_word_model(self, state: _BuildState) -> bool | str:
        acted = False
        if (
            not acted and not self.in_new_block(state) and len(state.slow_models) + len(state.hear_supports) < self.cfg.slow_models_per_lesson
            and state.sc.total_duration >= self.cfg.slow_model_from * (state.budget - state.closing_reserve) and state.remaining >= 60
            and not (state.sc.exercises and state.sc.exercises[-1].kind == "model")  # lesson 46 as generated: two slow models back to back
        ):
            for owed_id in state.owed_slow:
                if owed_id not in state.slow_done:
                    state.slow_done.add(owed_id)
                    owed = self.cur.by_id[owed_id]
                    stored = state.b.wholes_taught.get(owed_id) or self.learner.learned_wholes.get(owed_id)
                    if stored and not self.usual_line(stored.get("answer") or ""):
                        stored = None  # #631: a sentence taught before the trust check that it refuses: the part's sentence now
                    whole = (stored or self.part_whole(state.b, owed)) if owed.kind == "vocab" else None
                    if state.b.slow_word_exercise(state.sc, owed, whole) is not None:
                        state.slow_models.append(owed_id)
                        if owed_id in state.owed_hear and state.b.slow_model_plays_line(owed, whole):
                            # lesson 49: reported hard to say and to hear, «Hvernig verður veðrið á morgun?» was played slowly twice; the model
                            # already plays the line by ear, word by word and at natural speed, so it settles the listening support too
                            state.hear_settled.append(owed_id)
                        acted = True
                        break
            # #444: one reported hard to hear is listened to, in a sentence the learner has, in the same slot and under the same ration
            for owed_id in ([] if acted else state.owed_hear):
                if owed_id not in state.hear_supports and owed_id not in state.hear_settled:
                    item = self.cur.by_id[owed_id]
                    whole = self.part_whole(state.b, item) if state.b.hearing_line(item) is None else None
                    state.b.hear_support_exercise(state.sc, item, whole["answer"] if whole else None)
                    state.hear_supports.append(owed_id)
                    acted = True
                    break
        return acted

    # 0g. the lesson's theme exchange, when its time has come (#149 1b-ii)
    def _step_theme(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and state.theme_pick and not self.in_new_block(state) and state.drill_streak < self.cfg.drill_streak_limit and self.theme_due(state):
            acted = state.scenes.play_theme()
        return acted

    # 0f. a known construction's light review: a sentence with other fillers, now and then (#171)
    def _step_refresh(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and not self.in_new_block(state) and not self.listening_available(state) and state.drill_streak < self.cfg.drill_streak_limit - 1:
            acted = self.play_refresh(state, due_only=True)
        return acted

    # 0e. today's items come back at their times after the introduction, interleaved
    #     because each introduction has its own times (§9 "Repetition")
    def _step_todays_items(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and state.drill_streak < self.cfg.drill_streak_limit - 1:
            lately = self.asked_lately(state)
            for spaced_only in (True, False):  # #273: one not asked in the last minute first; else as before (a soft preference, nothing is starved)
                for entry in sorted(state.intro_timeline):
                    if entry[0] > state.sc.total_duration:
                        break
                    if entry[2].id in state.recent or (spaced_only and entry[2].id in lately):
                        continue
                    if self.play_timed(state, entry):
                        acted = True
                        break
                if acted:
                    break
        return acted

    # 1. a scheduled reactivation that is due (but never the item we just did)
    def _step_due_review(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted:
            lately = self.asked_lately(state)
            for spaced_only in (True, False):  # #273: not one asked in the last minute, if another is due
                for p in state.due:
                    if p.item.id in state.recent or (self.in_new_block(state) and not self.is_today(state, p.item.id)) or (spaced_only and p.item.id in lately):
                        continue
                    state.pending.remove(p)
                    heapq.heapify(state.pending)
                    self.do_recall(state, p.item, p.stage)
                    acted = True
                    break
                if acted:
                    break
        return acted

    # 2. introduce something new, on the lesson's schedule (cfg.intro_span)
    def _step_new_item(self, state: _BuildState) -> bool | str:
        acted = False
        if (
            not acted
            and state.new_queue
            and state.idx - state.last_intro >= state.intro_gap
            and state.remaining >= state.need_for_new
            and state.sc.total_duration >= (len(state.introduced) + len(self.embedded)) * state.intro_spacing
        ):
            self.do_intro(state, state.new_queue.popleft())
            acted = True
        return acted

    # 2b. the next arc of new items, on the lesson's schedule rather than only when idle
    def _step_next_arc(self, state: _BuildState) -> bool | str:
        acted = False
        if (
            not acted
            and not state.new_first
            and not state.new_queue
            and state.reviews_used
            and state.current_arc_id + 1 < self.cfg.max_arcs
            and state.remaining >= state.need_for_new
            and state.sc.total_duration >= (len(state.introduced) + len(self.embedded)) * state.intro_spacing
            and (more := self.select_new(self.arc_size(state), exclude=self.taught(state) | state.deferred))
        ):
            self.start_arc(state, more)
            acted = True
        return acted

    # 3. a dialogue, now and then, when the learner knows enough
    def _step_dialogue(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and not self.in_new_block(state) and state.since_dialogue >= self.cfg.dialogue_every:
            dlg = self.eligible_dialogue()
            if dlg is not None:
                self._play_dialogue(state.sc, dlg)
                state.since_dialogue = 0
                acted = True
        return acted

    # 4. review older material, interleaving topics
    def _step_older_review(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and state.reviews and not self.in_new_block(state):
            pick = None
            run_of_open = self.open_run(state) >= 3
            for cand in list(state.reviews):
                if cand.id in state.recent or (run_of_open and cand.id in state.open_today):
                    continue  # open practices never run on past three: another review comes between
                if state.gen_capped and cand.kind == "construction":
                    continue  # a construction's review is a generated sentence: something to hear comes between runs of them (#238)
                if cand.topics and cand.topics[0] in state.recent_topics and len(state.reviews) > 2:
                    continue
                pick = cand
                break
            if pick is None:
                pick = next((c for c in state.reviews if c.id not in state.recent and not (state.gen_capped and c.kind == "construction") and not (run_of_open and c.id in state.open_today)), None)
            if pick is not None:
                state.reviews.remove(pick)
                first_touch = state.passes == 1 or pick.id in state.early_ids
                stage = self.review_stage(pick) if first_touch else self._harder_than_today(pick)
                self.do_recall(state, pick, stage)
                if pick.id not in state.reviews_used:
                    state.reviews_used.append(pick.id)
                # a second, harder touch later in the lesson for weak or climbing items
                st = self.learner.items[pick.id]
                ladder = self.ladder(pick)
                if stage_index(ladder, stage) < len(ladder) - 1 and not self._stable(pick) and (st.failures > 0 or self.rng.random() < 0.5):
                    state.seq += 1
                    heapq.heappush(state.pending, _Pending(state.idx + self.rng.randint(5, 9), state.seq, pick, next_stage(ladder, stage)))
                acted = True
        return acted

    # 4b. the target is delivered and nothing scheduled is due (#248): the rotation, ahead of the not-due reviews, the second pass, a
    #     substitution outside the scene and every other way of filling the time. It passes on only when no exercise of the rotation can
    #     be added at all, so the lesson does not end short.
    def _step_rotation(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and self.rotation_on(state):
            acted = state.rotation.play(partial(self.emit_second_half, state))
        return acted

    # 5a. after a run of generated sentences (#238): something to hear
    def _step_after_generated(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted and state.gen_capped:
            # after a run of generated sentences (#238): a theme level heard again, or a listening dialogue
            if state.remaining >= 90 and (ht := state.scenes.pick_heard_theme()) is not None:
                self.play_heard_theme(state, *ht)
                acted = True
            elif state.remaining >= 90 and (ld := self.listening_dialogue()) is not None:
                self._play_listening(state.sc, *ld)
                state.since_dialogue = 0
                acted = True
        return acted

    # 5. nothing else fits here (typically the first lessons, with nothing to review):
    #    introduce early, else pull the next reactivation of a *different* item early,
    #    else take an extra new item, else accept a repeat, else stop. It always decides the turn.
    def _step_fill(self, state: _BuildState) -> bool | str:
        acted = False
        if not acted:
            candidate = next(
                (p for p in sorted(state.pending) if p.item.id not in state.recent and not (self.in_new_block(state) and not self.is_today(state, p.item.id))),
                None,
            )
            pulled = None  # today's item whose time has not come, taken early when nothing else fits
            if candidate is None:
                pulled = next((e for e in sorted(state.intro_timeline) if e[2].id not in state.recent and not self.sentence_lately(state, e[2])), None)  # #273: not one whose sentence was just asked
            if candidate is None and pulled is None and [e.kind for e in state.sc.exercises[-2:]] == ["intro", "intro"]:
                # never a third introduction in a row (lesson 1 has nothing else to offer):
                # recall the earlier of the two instead, only the very last item is off limits
                candidate = next((p for p in sorted(state.pending) if p.item.id != state.recent[-1]), None)
                pulled = next((e for e in sorted(state.intro_timeline) if e[2].id != state.recent[-1] and not self.sentence_lately(state, e[2])), None)
            # #429: an instruction in Icelandic is on top of the day's new material, never counted against its cap
            n_introduced = (sum(1 for i in state.introduced if self.component_by_item.get(i.id, 1.0) > 0) if self.components_mode
                            else sum(1 for i in state.introduced if not i.command))
            can_intro = state.idx - state.last_intro >= 1 and n_introduced < self.cfg.resolved_max_new_items()
            # a later arc was admitted whole (_may_start_arc): its queued items may fill a gap too,
            # though not as a third introduction in a row
            can_drain = can_intro or (
                state.current_arc_id > 0 and state.idx - state.last_intro >= 1 and [e.kind for e in state.sc.exercises[-2:]] != ["intro", "intro"]
            )
            if candidate is not None:
                state.pending.remove(candidate)
                heapq.heapify(state.pending)
                self.do_recall(state, candidate.item, candidate.stage)
            elif pulled is not None:
                self.play_timed(state, pulled)
            elif state.new_queue and can_drain and state.remaining >= state.need_for_new * 0.6:
                self.do_intro(state, state.new_queue.popleft())
            elif can_intro and not state.reviews_used and state.remaining >= state.need_for_new and (more := self.select_new(1, exclude=self.taught(state) | state.deferred)):
                # an extra item for a lesson with nothing to review (the first ones); a lesson
                # that ran out of reviews takes a fresh arc below instead
                self.do_intro(state, more[0])
                # a filler can come back with the construction it made teachable
                state.new_queue.extend(more[1:])
            elif state.pending and sorted(state.pending)[0].item.id != (state.recent[-1] if state.recent else None):
                p = heapq.heappop(state.pending)  # a repeat, but not of the very last exercise
                self.do_recall(state, p.item, p.stage)
            elif (
                repeat := next((e for e in sorted(state.intro_timeline) if (e[2].id != (state.recent[-1] if state.recent else None) or e[3] == "dialogue") and not self.sentence_lately(state, e[2])), None)
            ) is not None:
                # likewise a today's item whose time has not come (its dialogue rung is no repeat
                # of the last exercise, whatever that was)
                self.play_timed(state, repeat)
            elif self._note_budget_left() and state.remaining >= 40 and self._pick_note(None) is not None:
                self._play_note(state.sc, self._pick_note(None))  # nothing to practise now: an aside
            elif state.planned_left and state.sc.total_duration - state.last_intro_at >= (1.0 if self._extras_taken else self.cfg.idle_intro_slack) * state.intro_spacing and self.try_extra(state):
                pass  # idle for a while, and this lesson takes an extra anyway: it comes now, the next ones a spacing apart (#187)
            elif state.intro_spacing and state.sc.total_duration - state.last_intro_at >= state.intro_spacing and (more := self.fresh_arc(state)):
                self.start_arc(state, more)  # a spacing with no new item: the next arc comes before more swapped words (#187)
            elif state.reviews_used and (sub := self.pick_substitution(state)) is not None:
                # spare time: a known pattern with other words (#151), before a fresh arc or replayed reviews
                self.do_substitution(state, sub)
            elif more := self.fresh_arc(state):
                self.start_arc(state, more)
            elif state.passes < self.cfg.max_review_passes and state.reviews_used and state.early_tier >= 1:
                # the last resort, after the scene, more to hear and today's new lines (#238): material ran out before the time did, a
                # second pass over what was reviewed, most urgent first, each one step harder than earlier in this lesson
                state.passes += 1
                state.reviews = deque(self._second_pass(state.reviews_used, state.recent))
                return _AGAIN
            elif state.reviews_used and (state.early_tier == 0 or (state.early_tier == 1 and state.passes >= self.cfg.max_review_passes)):
                # likewise the last resort (#238): not-due items, the stalest first, never one the learner's own review asked today. First
                # those rested half their interval (before the second pass); last, once the second pass is used up too, any item not
                # practised today. After that, arcs are unlimited.
                state.early_tier += 1
                state.reviews = deque(self.load_early(state, rested_only=state.early_tier == 1))
                return _AGAIN
            elif state.remaining >= 90 and (ld := self.listening_dialogue()) is not None:
                # spare time is more to hear (#149 step 3), before today's items once more
                self._play_listening(state.sc, *ld)
                state.since_dialogue = 0
            elif state.remaining >= 90 and (ht := state.scenes.pick_heard_theme()) is not None:
                # then a theme level already played, heard again in its variants at natural speed, before today's items once more
                self.play_heard_theme(state, *ht)
            elif state.reviews_used and (extra := self.pick_consolidation(state)) is not None:
                # nothing else worth practising: today's new material once more (#151),
                # rather than a stable item again or ending far short
                state.consolidations[extra.id] = state.consolidations.get(extra.id, 0) + 1
                self.do_recall(state, extra, self._harder_than_today(extra))
            elif (early_open := next((e for e in state.open_timeline if e[2].id not in state.recent), None)) is not None and self.open_run(state) < 3:
                # nothing else is left: an open item's next practice comes early rather than
                # not at all (#149); the timed entries (0d) are the normal route
                state.open_timeline.remove(early_open)
                self.do_recall(state, early_open[2], early_open[3])
            elif self.play_refresh(state, due_only=False):
                pass  # nothing else is left: the light reviews of known constructions come early
            elif state.bare_cap > 0 and self.try_extra(state):
                pass  # nothing else is left: a planned extra or the cheap construction, never a close variant (#218 b1)
            elif state.reviews_used and self.generated_run(state) < self.cfg.generated_run_max and (sub := self.pick_substitution(state, scene_only=False)) is not None:
                self.do_substitution(state, sub)  # the very last resort (#238): a known pattern outside the scene, rather than bare words again or a short lesson
            elif (
                late := next((e for e in sorted(state.intro_timeline) if e[2].id != (state.recent[-1] if state.recent else None) or e[3] == "dialogue"), None)
            ) is not None and self.open_run(state) < 3:
                # #273: every other filler is spent; a today's entry whose sentence was asked within the last minute comes now rather than the lesson ending short
                self.play_timed(state, late, force=True)
            elif state.hard_cap_held and state.bare_cap > 0 and state.remaining < self.cfg.hard_cap_short_max and (state.capped_backlog or state.intro_timeline):
                return _END  # the hard cap freed this time: the two caps conflict, so the lesson ends a little short, not bare words again (#206)
            elif state.bare_cap > 0 and (state.capped_backlog or state.intro_timeline):
                # nothing else is left, and the lesson would end short: today's short items may be
                # said alone again, the dropped recalls first, rather than losing the time (§9 "daily dose")
                state.lapse_short = round(state.remaining)
                state.lapse_at = len(state.sc.exercises)
                state.bare_cap = 0
                state.intro_timeline.extend(state.capped_backlog)
                state.capped_backlog.clear()
                return _AGAIN
            elif (early_open := next((e for e in state.open_timeline if e[2].id not in state.recent), None)) is not None:
                state.open_timeline.remove(early_open)  # the last resort: open practices back to back rather than a short lesson
                self.do_recall(state, early_open[2], early_open[3])
            else:
                return _END  # only immediate repeats are left: end the lesson a little short
        return True

    def _build(self) -> Script:
        cfg = self.cfg
        self._reset_components()
        n = self.learner.next_lesson_number()
        state = _BuildState(bare_cap=cfg.max_bare_uses, sc=Script(n, f"Lesson {n}", self.cur.target_lang, self.cur.known_lang), b=self.builder)  # #281 finding 3: what the build loop's steps change and read back, in one place
        state.known_at_start = set(self._component_base()[0])
        if self.components_mode:  # the extras a first build took count from the start, so the rebuild keeps the first build's total (#187)
            for pid in cfg.planned_extras:
                if pid in self.cur.by_id:
                    self._charge(self.cur.by_id[pid])
        state.budget = cfg.minutes * 60.0
        state.b.opening(state.sc, n, first_lesson=(n == 1))

        self.day_topic = None  # #327: the topic the day's new material shares, set when it is first chosen without a theme level to take it from
        self.scene_turns = []
        self.scene_level = ""
        self._day_topic_chosen = False
        target = self.theme_target()
        wanted_at_start = self.theme_wants()
        first_arc = cfg.new_items_ceiling() if self.components_mode else cfg.resolved_new_items()  # in components, the target stops the arc
        state.new_queue = deque(self.select_new(first_arc, cheap=True))
        # #528 step 4: the form the noun choice could set next joins the lesson's first batch of new items, after them. It takes no item's
        # place (``select_new`` is as before: a first version that brought it forward there pushed a part's frame and the trip's item out)
        for wanted in self.noun_choice_wants():
            form = self.cur.by_id[wanted]
            queued = {i.id for i in state.new_queue}
            if wanted not in queued and all(self._prereq_met(form, p, lambda i: self.learner.knows(i) or i in queued) for p in form.prereqs):
                if wanted not in self.component_by_item:
                    self._charge(form)  # at the form weight: it is new material of the day, in the total and by item (review of #541)
                state.new_queue.append(form)
        if (command := self.next_command()) is not None:
            # #429 (the long run): one instruction in Icelandic a lesson, first, on top of the day's new material. Charged (at 0) so the caps that
            # read ``component_by_item`` see it as costing nothing, not as a missing item counted as 1 (review of #507)
            self._charge(command)
            state.new_queue.appendleft(command)
        open_ids = self.learner.open_items()
        open_ids = [i for i in open_ids if i in self.cur.by_id]
        # #666: an open instruction is asked by the written review (as ``open_not_fitted``: what it means), never practised to be said
        state.open_today = [i for i in open_ids if not self.cur.by_id[i].command][: cfg.max_open_items]
        state.reviews = deque(i for i in self.select_reviews() if i.id not in state.open_today)
        state.pending = []
        state.seq = 0
        state.intro_skipped = []

        state.deferred = set()

        state.idx = 0
        state.last_intro = -cfg.intro_gap
        state.last_intro_at = 0.0
        state.planned_left = list(cfg.planned_extras)
        self._extras_taken = []
        state.drill_streak = 0
        # time kept for the closing block: one recall per new item (~14 s) plus the announcement
        state.closing_reserve = min(state.budget * cfg.closing_share, self.closing_cost(state, len(state.new_queue)))
        # seconds between introductions: the expected number of new items over most of the lesson
        expected_new = max(1, len(state.new_queue) if self.components_mode else cfg.resolved_new_items() + cfg.resolved_extra_arc_items())
        state.intro_spacing = (state.budget - state.closing_reserve) * cfg.intro_span / expected_new
        # --order new-first: the introductions come first, back to back (today's own timed recalls may come between them), and known
        # material waits until the last one; no later arcs
        state.new_first = cfg.order == "new-first"
        if state.new_first:
            state.intro_spacing = 0.0
        state.intro_gap = 1 if state.new_first else cfg.intro_gap

        state.need_for_new = min(cfg.min_time_for_new_item, state.budget * 0.6)
        state.reviews_used = []
        state.passes = 1
        state.early_ids = set()
        state.early_tier = 0
        state.streak_relief_notes_used = 0
        # An arc is the batch of items one ``select_new()`` call picked: the initial one, or a
        # fresh arc started in step 5. Each arc gets one connect() attempt of its own (step
        # 0b) once all ``arc_target`` items are introduced and ready for a situation.
        state.current_arc_id = 0
        state.arc_items = {}
        state.arc_target = {0: len(state.new_queue)}
        state.arc_connect_attempted = set()
        # connect() history: pairs are never replayed, and item reuse is spread out
        state.connect_pairs_used = set()
        state.connect_item_uses = {}

        state.open_timeline = []
        state.refresh_timeline = []
        state.refresh_done = {}
        self.step2_parts = []  # #287: the parts whose first reactivation was made a recombine
        # #439 (lesson 45: 19 of 48 due reviews asked, the rest carried over, while today's new sentences came back four or five times and the
        # load was «light»): when the reviews due cannot fit beside today's new items, each new item gives up its second rung (1/10 of the lesson),
        # so its rungs still widen (1/30, 4/15, 1/2) and the time goes to the reviews; the slots are the pace rule's estimate (``_pace_rules``)
        due_now = len(state.reviews) + len(state.open_today)
        review_slots = max(0, int(cfg.minutes * 60 / 16) - len(state.new_queue) * 6)
        state.reviews_starved_skip = {cfg.starved_skip_rung} if cfg.starved_skip_rung is not None and due_now > review_slots else set()
        self.reviews_starved = bool(state.reviews_starved_skip)
        self.doses_given = state.doses

        state.introducing = []


        state.units_covered = []
        state.cheap_used = []

        caught_seed = [] if self.learner.caught_seeded else self.caught_seed(state.known_at_start)  # lessons before the log asked these words already: they count as caught (#339)
        state.caught_words = set(self.learner.caught_words) | set(caught_seed)
        state.caught_now = []
        state.catch_introduced = []
        state.catch_lines = set()
        state.catch_seen = Counter()

        state.hard_ids = set(self.hard_items())
        state.owed_slow = self.slow_owed_items()
        state.owed_hear = self.hear_owed_items()
        state.hear_supports = []
        state.number_choices = []
        state.subject_played = []
        state.subject_choices = []
        state.said_of_choices = []
        state.agreement_choices = []
        state.noun_choices = []
        state.hear_settled = []
        state.slow_done = set()
        state.slow_models = []



        state.b.ask_count = lambda text: self.sentence_asks(state.sc, text)
        state.b.ask_cap = cfg.construction_asks_per_filling




        state.models_done = 0
        state.rank = {i: n for n, i in enumerate(cfg.priority)}

        state.substitutions = {}
        state.consolidations = {}

        state.n_open = max(1, len(state.open_today))
        for k, item_id in enumerate(state.open_today):
            self.schedule_open(state, self.cur.by_id[item_id], k)
            state.reviews_used.append(item_id)
        state.open_timeline.sort(key=lambda t: t[:2])
        goal_ex = None  # the goal's exercise: its line names the exchange's lines the late play only lets the learner hear (#327)
        state.theme_pick = self.pick_theme(coming={i.id for i in state.new_queue} if n > 1 else frozenset())
        if state.theme_pick is not None:
            goal_ex = state.b.theme_goal(state.sc, state.theme_pick[0].levels[state.theme_pick[1]])  # #327: what the lesson builds to, said after the opening
            self.scene_turns = [t for t in state.theme_pick[0].levels[state.theme_pick[1]].turns if t.who == "you"]
            self.scene_level = f"{state.theme_pick[0].id}:{state.theme_pick[1] + 1}"
        state.scene_cons = self.scene_constructions(state.theme_pick)
        state.scene_pref = frozenset(
            (state.scene_cons or set()) | ({r for t in state.theme_pick[0].levels[state.theme_pick[1]].turns if t.who == "you" for r in t.items} if state.theme_pick else set())
        )  # the not-due fillers start with the scene's own items and patterns (#238)
        refresh_items = [
            c for c in self.cur.items
            if c.kind == "construction" and c.refresh and self.learner.knows(c.id) and not self.learner.is_open(c.id)
            and (state.scene_cons is None or c.id in state.scene_cons) and not self.reviewed_today(c.id)
        ]
        for j, c in enumerate(refresh_items):
            for k in range(c.refresh):
                # the constructions interleave across each stretch of the lesson, never stacked
                state.seq += 1
                state.refresh_timeline.append(((state.budget - state.closing_reserve) * (k + (j + 1) / (len(refresh_items) + 1)) / c.refresh, state.seq, c))
        state.refresh_timeline.sort()

        # #149 1b-ii: the lesson's theme exchange, played twice: early with the partner's lines translated, late
        # without the translation; the cue and the scene line play both times (#210) (about 15% and 85% of the lesson's time)
        state.theme_marks = (0.15, 0.85) if state.theme_pick else ()
        state.scenes = _Scenes(self, state, state.theme_pick, state.theme_marks)
        self.scene_picks = state.scenes.cut_out_picks

        # ---- #248: once the lesson has delivered what it set out to teach, the second half goes round a rotation (hear the scene,
        # pick out information x2, catch an unknown word, use one of today's expressions) instead of saying known sentences again
        state.rotation = SecondHalfRotation()
        state.used_listening_tasks = set()
        state.picks_by_pattern = Counter()
        state.pick_outs_heard = []
        state.pick_out_answers_heard = []


        state.turns_heard_lately = set()

        state.scene_units_placed = []

        steps = (
            self._step_break_streak, self._step_arc_connect, self._step_rotation_variety, self._step_scene_unit,
            self._step_substitution_run, self._step_open_item, self._step_hard_word_model, self._step_theme, self._step_refresh,
            self._step_todays_items, self._step_due_review, self._step_new_item, self._step_next_arc, self._step_dialogue,
            self._step_older_review, self._step_rotation, self._step_after_generated, self._step_fill,
        )  # in order: the first that returns something decides the turn (#281 step 5)

        while state.sc.total_duration < state.budget - state.closing_reserve:
            state.remaining = state.budget - state.closing_reserve - state.sc.total_duration
            if self._step_scheduled(state) == _AGAIN:
                continue
            state.gen_capped = state.theme_pick is not None and self.generated_run(state) >= cfg.generated_run_max and self.ear_alternative(state, state.remaining)
            state.due = [p for p in state.pending if p.due <= state.idx]
            state.due.sort()
            outcome = next((r for r in (step(state) for step in steps) if r), False)
            if outcome == _END:
                break
            if outcome == _AGAIN:
                continue
            state.idx += 1
            state.since_dialogue += 1
            if state.sc.exercises and state.sc.exercises[-1].kind not in ("note", "opening"):
                # an aside is about what was practised: a listening dialogue's missing items are only heard
                practised = [i for i in state.sc.exercises[-1].item_ids if self.learner.has_met(i) or i in self.exposures or i in state.b.in_lesson]
                milestone = self._maybe_note(state.sc, practised, state.budget - state.closing_reserve - state.sc.total_duration)
                if milestone is not None:
                    self.do_discriminate(state, milestone)
                elif state.budget - state.closing_reserve - state.sc.total_duration >= 90 and (forms_note := self.forms_note_due()) is not None:
                    self._play_note(state.sc, forms_note)
                    self.do_forms_practice(state, forms_note.teaches)
                elif self.form_model_due_now(state):
                    for c, f in self.form_models_due(state)[:1]:
                        self.do_form_model(state, c, f)
            state.drill_streak = self._trailing_drill_streak(state.sc)

        # at least one aside per lesson while unheard ones remain (a few seconds over target is fine)
        if not self._aside_played() and self._note_budget_left():
            note = self._pick_note(None)
            if note is not None:
                self._play_note(state.sc, note)

        while state.theme_pick and state.scenes.theme_plays < len(state.theme_marks) and state.budget - state.closing_reserve - state.sc.total_duration >= 60:
            state.scenes.play_theme()  # a lesson that ran out of other material, or never reached the mark: the exchange still comes

        # ---- closing block: end on success with today's new material -----
        closing_left: list[str] = []
        # #666: an instruction is never asked to be said, so the closing neither asks it nor counts it as material it left out
        closing_new = [i for i in state.introduced if not i.command]
        if closing_new:
            announce = state.b.final_block_announce(state.sc)
            # any reactivation that never came due is folded into the closing recall
            # #327: the lesson ends in its scene, in the exchange's order. An item made only of known words was no new material (lesson 51): its one
            # later recall is enough, and the closing goes back over what was new
            # a plain number made of known words is left out (lesson 51); a phrase made of them is a sentence the learner says, and keeps its
            # late recall without a hint (#518)
            order = [i for i in self.closing_order(closing_new, state.theme_pick) if i.id not in state.b.from_known or not plain_number(i, self.cur)]
            closed: set[str] = set()  # every item a closing recall made the learner say: its holder (#238), and the pattern or the filler in it, is not asked again
            closing_from = len(state.sc.exercises)
            # #273: a sentence asked in the last minute before the closing waits in it until that minute has passed (lesson 87's remark); not
            # a part, whose sentence asked lately counts for it (#280)
            lately = lambda i: self.sentence_lately(state, i)
            waiting = {i.id for i in order if i.kind != "vocab" and lately(i)}

            def closing_holder(item: Item):
                """A recall of the closing whose sentence says ``item`` («Hvenær?» in «Hvenær leggjum við af stað?», «Í miðbæinn, takk.» asked for its pattern):
                the learner has just said it, so it is not asked again, in that sentence or another (lesson 27: two sentences asked twice in one minute)."""
                if item.kind == "construction":
                    return None
                words = [w.lower() for w in _WORD_RE.findall(item.target)]
                for e in (e for e in state.sc.exercises[closing_from:] if e.kind in ("recall", "generative", "connect")):
                    said = [w.lower() for w in _WORD_RE.findall(e.label.split(": ", 1)[-1])]
                    if words and any(said[k : k + len(words)] == words for k in range(len(said) - len(words) + 1)) and not NEGATION & (set(said) - set(words)):
                        return e  # «Ég skil ekki.» says the opposite of «Ég skil.»: not its recall (as ``containing_items``)
                return None

            for item in self.closing_queue(order, waiting, lately):
                if item.id in closed:
                    continue
                if (holder := closing_holder(item)) is not None:
                    holder.item_ids.append(item.id)  # the one question counts for it (#280)
                    continue
                stage = self._harder_than_today(item)
                if stage == "dialogue":
                    stage = self.below_dialogue(item)
                if cfg.late_unhinted_recall and stage in ("intro", "cloze", "hinted"):
                    stage = "meaning"  # #136: the lesson's last word on a new item is unhinted
                if stage == "recombine":
                    stage = self.recombine_or_instead(item)  # no fresh sentence: a meaning recall
                if (stage in BARE_STAGES or stage == "recombine") and self.short_today(state, item) and self.said_in_sentence(state.sc, item) and self.ask_a_sentence(state, item, repeat=True):
                    closed.update(state.sc.exercises[-1].item_ids)
                    continue  # #179: said in a sentence today, so asked in one now, not as a bare part
                if self.over_hard_cap(state, item, closing=True):
                    continue  # #192: it was just said as often as a lesson allows; the closing recall would be one more identical drill
                if (stage in BARE_STAGES or stage == "recombine") and self.short_today(state, item) and self.said_in_sentence(state.sc, item) and self.holders_all_capped(state, item):
                    continue  # asked in a sentence today and every sentence that holds it is at the cap: no bare part in its place
                if item.kind == "vocab" and (stage in BARE_STAGES or stage == "recombine") and (self.ask_part(state, item) or self.part_sentence_capped(state.b, state.sc, state, item)):
                    shared = state.b.wholes_taught.get(item.id)
                    if shared:  # #280: parts taken out of one line share it: the closing asks it once for all of them
                        mates = [o.id for o in order if o.id != item.id and (state.b.wholes_taught.get(o.id) or {}).get("answer") == shared["answer"]]
                        closed.update(mates)
                        if state.sc.exercises and state.sc.exercises[-1].kind == "recall" and item.id in state.sc.exercises[-1].item_ids:
                            state.sc.exercises[-1].item_ids.extend(m for m in mates if m not in state.sc.exercises[-1].item_ids)  # the one question counts for them all
                    continue  # #270: the closing recall of a noun is its sentence too, or nothing once that has been said enough, never the bare word
                if item.kind == "vocab" and cue_is_answer(item):
                    continue  # #277: the closing recall of a part whose cue is its answer asks nothing
                ex = self.recall_ex(state, item, stage)
                if ex is None:
                    continue
                self._record([item.id], ex.stage or stage, ex.item_ids)
                closed.update(ex.item_ids)  # «Fer þessi strætó í miðbæinn?» for the new pattern says the new destination too: not asked a second time for it (lesson 27)
            if cfg.late_unhinted_recall:
                # the lever closes every new item unhinted (#136): one taught inside a sentence (`embedded`) is asked through that sentence. It
                # had leant on a fixed dialogue saying it late, which happened less once a script retires after one whole play (owner, 2026-11-19)
                for item_id in self.embedded:
                    item = self.cur.by_id.get(item_id)
                    if item is not None and item_id not in closed and not any(item_id in e.item_ids for e in state.sc.exercises[closing_from:]):
                        if self.ask_a_sentence(state, item, repeat=True):
                            closed.update(state.sc.exercises[-1].item_ids)
            asked = {i for e in state.sc.exercises[closing_from:] for i in e.item_ids}
            # today's new material as plan.json lists it: the items introduced and those taught inside a sentence (`embedded`, which keep no closing recall, #192)
            closing_left = [i for i in dict.fromkeys([i.id for i in closing_new] + list(self.embedded)) if i not in asked]
            if closing_left:
                state.b.final_block_some(state.sc, announce)
        if state.subject_played:
            # #528 step 3: the closing asks the day's form work once more: the subject whose verb changes, when one does
            item, pair = state.subject_played[0]
            own = item.subject_verbs["i"].lower()
            state.b.subject_again(state.sc, item, next((k for k in pair if item.subject_verbs[k].lower() != own), pair[0]))
        state.b.closing(state.sc, n)

        if goal_ex is not None and state.scenes.theme_plays and state.scenes.late_heard:
            state.goal_said = state.b.goal_heard(state.sc, goal_ex, [t for t in state.theme_pick[0].levels[state.theme_pick[1]].turns if t.who == "you"], set(state.scenes.late_heard))  # #327 (lesson 42: «Say you can't tomorrow …», whose line was heard in both plays)
        if goal_ex is not None and state.subject_played:
            state.b.goal_form_work(state.sc, goal_ex)  # #528 step 3: the goal names the day's form work, once it is known to have played
        listening_closed, conversations_closed = close_tasks(state.sc, self.prompts, state.b.timing, self.cur.known_lang)  # the way back between tasks (#387, #415)
        self.said_in_target(state.sc, state.b)
        switches = state.sc.separate_switches(state.b.timing.switch_gap, state.b.timing.switch_gap_same, state.b.timing.switch_gap_sentence)  # #301: the last pass over the finished script
        state.sc.retime()
        spare = self._spare_time(state.sc, state.introduced, state.theme_pick, state.early_ids, state.delivered_at)
        # #294: the lesson is built; what was charged and not taught is given back, so ``new_components`` (plan.json, the CLI's «X of a target Y»,
        # the replay's row) says what this lesson taught, as mark_delivered_target counts it
        given_back = self._give_back_untaught(self.taught(state))
        state.sc.meta = {
            "date": self.today.isoformat(),
            "config": {
                "minutes": cfg.minutes,
                "new_items": cfg.resolved_new_items(),
                "topics": cfg.topics,
                "priority_items": len(cfg.priority),  # a count only: the list may reflect a private profile
                "levers": {"late_unhinted_recall": cfg.late_unhinted_recall, "dialogue_full_play_limit": cfg.dialogue_full_play_limit},
                "order": cfg.order,
                "trusted": self.trust_on,
                "seed": cfg.seed,
                "level": self.timing.level,
            },
            "curriculum": self.cur.name,
            "new_items": list(dict.fromkeys([i.id for i in state.introduced] + list(self.embedded))),
            "embedded_items": list(self.embedded),
            "pattern_instances": list(self.pattern_instances),
            "intro_skipped": list(state.intro_skipped),
            "trust_deferred": sorted(state.deferred),  # patterns with no worked example the trust check allows: they wait for a later lesson
            "rotation_guard": state.guard_used and state.delivered_at is None,  # #294: the second half started because nothing more could be selected, the target not counted as taught
            "repeated_new_sentences": self._repeated_new_sentences(state.sc, state.introduced),  # #311: a new phrase asked as the same sentence in more than 3 exercises ({} expected)
            "closing_left": closing_left,
            "shared_recalls": state.shared_recalls,  # #439: today's items whose timed recall another recall's sentence stood for  # today's new items (`new_items`, the embedded ones included) the closing did not ask; the announcement then says «some of» (lesson 35)
            "listening_closed": listening_closed,  # pick-outs and catches followed by a drill, closed with «Back to speaking.» (lesson 34)
            "conversations_closed": conversations_closed,  # conversations followed by a drill, closed with «That's the end of the conversation.» (#415)
            "switch_pauses": switches,  # #301: pauses put where two speech segments touched; "touching_switches" is what still touches (0)
            "touching_switches": state.sc.touching_switches(),
            "units_covered": list(state.units_covered),  # #336: fillers of a linked phrase met inside it
            "number_choices": list(state.number_choices),  # #439 step 1b: the forms of 1–4 practised as a choice this lesson
            "subject_choices": list(state.subject_choices),  # #528 step 1: a sentence said with other subjects this lesson
            "said_of_choices": list(state.said_of_choices),  # #439 step 2: a gendered word said of him and of her this lesson
            "agreement_choices": list(state.agreement_choices),  # lesson 95: a pattern's word in its three nouns' genders, side by side
            "noun_choices": list(state.noun_choices),  # #528 step 2: a noun said in the frames of its forms this lesson
            "slow_models_reported": list(state.slow_models),  # #337: reported-hard items given the slow model of their hard word
            "hear_supports_reported": list(state.hear_supports) + list(state.hear_settled),  # #444: reported-hard-to-hear items given listening support
            "phrase_hard_words": {i.id: [w for w, _ in hard_words_of(i)] for i in state.introduced if i.kind == "phrase" and hard_words_of(i)},  # #337: authored hard words of today's new phrases (modelled at the introduction)
            "hard_words": [i.id for i in state.introduced if hard_sounds(i)],  # #212: today's new words that got the slow, split model
            "stranded_frames": list(self.stranded_placed),  # #270: frames brought forward for a known noun whose only frame was unmet
            "variant_items": [i.id for i in [*state.introduced, *(self.cur.by_id[e] for e in self.embedded)] if i.variant_of],  # a form comes with a purpose (#218 b1)
            "scene_units_placed": list(state.scene_units_placed),  # #273: the lesson times at which the interleave step began a scene unit
            "refresh_sentences": dict(state.refresh_done),
            # #149 1b-ii: the lesson's theme and level (1-based) and how often its exchange played; None: no theme was ready
            "theme": (
                {"id": state.theme_pick[0].id, "scenario": state.theme_pick[0].scenario, "level": state.theme_pick[1] + 1, "plays": state.scenes.theme_plays, "lines": state.scenes.theme_lines, "replay": state.scenes.theme_replay, "heard": state.scenes.theme_heard, "goal_heard": len(state.scenes.late_heard) if state.scenes.theme_plays else 0,
                 "goal": state.goal_said or self.builder.goal_text(state.theme_pick[0].levels[state.theme_pick[1]])}  # #327: the goal said after the opening, in the learner's language
                if state.theme_pick
                else None
            ),
            # #149 step 2: the theme new material was chosen for, and the items its next level lacked at the start
            # #327: how many of today's new items belong to the scene the lesson plays (a topic of the theme, or an item of the level); None: no theme
            "new_in_scene": self._new_in_scene(state.theme_pick, state.introduced, state.scenes.theme_asked),
            "day_topic": self.day_topic,
            "theme_target": {"id": target[0].id, "level": target[1] + 1, "wanted": wanted_at_start} if target else None,
            "cheap_constructions": list(self.cheap_placed) + list(state.cheap_used),  # #171 B: taken in a new-item place / beyond the limit
            "forms_modelled": sorted(self.builder.forms_modelled or ()),  # every construction:form modelled so far (#211)
            "forms_modelled_now": list(self.builder.models_now),
            "new_components": self.components_meta() if self.components_mode else None,  # the weighted total of new material, forms apart (#218 b3)
            **({"charge_given_back": given_back} if given_back else {}),  # #294: item → the cost charged at its selection and given back, never taught
            "forms_taught": [self.cur.note_by_id[n].teaches for n in self.notes_played if self.cur.note_by_id[n].teaches],
            "bare_cap_lapsed_short_s": state.lapse_short,  # how short the lesson would have ended then
            "bare_cap_lapsed_at": state.lapse_at,  # the first exercise after it: today's items said again to fill the time (#439's test counts what comes before)
            "bare_cap_lapsed": cfg.max_bare_uses > 0 and state.bare_cap == 0,  # nothing else was left: short items were said alone again
            # what the review may ask through (#239): what the learner has met and what this lesson taught
            "met_items": sorted({i for i in self.cur.by_id if self.learner.has_met(i)} | set(self.exposures) | self.taught(state)),
            "learned_wholes": {i: dict(whole) for i, whole in self.learner.learned_wholes.items()},  # #262: a snapshot for later review, including when the script is loaded without the learner
            "wholes_taught": dict(self.builder.wholes_taught),  # part → the pattern whose sentence it came in with: usable as a whole for that part only (#262)
            "reviewed_items": state.reviews_used,
            "open_items": state.open_today,
            "caught_seed": caught_seed,  # #339: set once, for a learner file made before the log
            "caught_words": list(dict.fromkeys(state.caught_now)),  # #339: the words asked about in this lesson (second half and introductions); the learner state keeps them
            "pick_outs_heard": list(dict.fromkeys(state.pick_outs_heard)),  # #339: the pick-outs heard (a listening log)
            "pick_out_answers_heard": list(dict.fromkeys(state.pick_out_answers_heard)),  # #339: the same, as the answer's value and its line
            "exchange_lines": list(dict.fromkeys(state.scenes.exchange_lines)),  # #451 step 3d: the number lines the exchanges' partners said
            "numbers_heard": list(dict.fromkeys(state.scenes.numbers_heard)),  # #451 step 3: the number words of the pick-out lines heard, and of the exchanges' partner lines (step 3d)
            "catch_introductions": list(state.catch_introduced),  # #339: new words introduced through the catch
            "catch_candidates": dict(state.catch_seen),  # #339: the new vocab items the catch was considered for, by outcome
            "pick_out_pool": len({t.line for t in self.pick_out_tasks(state) if t is not None}),  # #339: the distinct lines a pick-out can be made from now
            "caught_before": sum(1 for w in state.caught_now if w in self.learner.caught_words),  # #339: expected 0
            "pick_outs_recent": sum(1 for k in state.pick_outs_heard if self.learner.listening_log.get(k, -99) >= self.learner.next_lesson_number() - 3),  # #339: heard in one of the last 3 lessons
            "hard_connections": self._hard_report(state.sc, state.hard_log, state.hard_at),  # #326
            "open_not_fitted": [i for i in open_ids if i not in state.open_today],
            "reviewed_early": [i for i in state.reviews_used if i in state.early_ids],
            **spare,
            # H9, lesson 54: the due items this lesson could ask (in the course, not an instruction (#666), not asked by the learner's review
            # today): what the pace's rules read. ``due_by_date`` keeps every item due by its date, the figure before
            "due_at_start": self.learner.due_count(self.today, self.cur.lesson_review_ids),
            "due_by_date": sum(1 for i in self.learner.items if self.learner.review_priority(i, self.today) >= 1.0),
            # each item once: the queue can hold an item twice, and the pace's rule counts this list (lesson 53: 20 items, listed 31 times)
            "due_not_fitted": list(dict.fromkeys(i.id for i in state.reviews if i.id not in self.exposures and self.learner.review_priority(i.id, self.today) >= 1.0)),
            "dialogues": list(self.dialogues_played),
            "dialogues_whole": dict(self.dialogues_whole_played),
            "dialogues_listened": list(self.dialogues_listened),
            "listening_tried": list(self.listening_tried),
            "listening_untaught": list(self.listening_untaught),
            "bonus_review": self._bonus_review(),
            "listening_asked": list(self.listening_asked),  # #179: asked because the line can be said
            "notes": list(self.notes_played),
            "exposures": self.exposures,
            "support_exposures": self.support,
            "ladders": {i: self.ladder(self.cur.by_id[i]) for i in self.exposures if i in self.cur.by_id},
            "not_introduced": [i.id for i in state.new_queue],
            # partner interaction in the target language vs recombination practice
            "partner_exchanges": len(self.dialogues_played) + sum(1 for e in state.sc.exercises if e.kind == "connect" and e.stage == "exchange"),
            "recombinations": sum(1 for e in state.sc.exercises if e.kind == "connect" and e.stage != "exchange"),
            "heard_themes": [k for k in state.scenes.heard_plays if k not in state.scenes.second_played],  # levels heard again as spare time (#218 b1)
            "second_theme": state.scenes.second_played[0] if state.scenes.second_played else None,  # #327: the lesson's second new level («theme:level»), played once
            "second_theme_heard": state.scenes.second_heard,  # its wordings said with their meaning, saved as the lesson's own level's are (#196)
            "voiced_replies": list(self.voiced_lines),  # #416: known set replies said in the model voice in an exchange played again
            "heard_utterances": sorted(self.builder.heard),
            "think_time_boosted": sorted(self.builder.boosted),
            "bridges": [e.item_ids[1] for e in state.sc.exercises if e.kind == "connect" and e.stage == "exchange"],
        }
        return state.sc
    def _play_dialogue(self, sc: Script, dlg: Dialogue) -> None:
        """Dialogues grow by one turn per encounter. A turn's cue (the intent) plays every time; its partner
        lines are translated only the first time that turn is heard (#210)."""
        times = self.learner.dialogues_done.get(dlg.id, 0)
        max_turns = min(len(dlg.turns), self.cfg.dialogue_first_turns + times)
        if all(self.can_say_turn(t) for t in dlg.turns):
            max_turns = len(dlg.turns)  # the owner, 2026-11-19: every line known, the script is played whole, not grown over four lessons
        full = max_turns >= len(dlg.turns)
        # a turn's meaning is given the first time that turn is heard (#210): the turns past those heard at the encounters before
        heard_before = min(len(dlg.turns), self.cfg.dialogue_first_turns + times - 1) if times else 0
        new_turns = frozenset(range(heard_before, max_turns))
        # #416 (lesson 40): a dialogue played before voices the set replies the learner plainly knows, as a theme played again does; a voiced
        # line earns no practice
        voiced = self.voiced_replies([self.dialogue_turn_reply(t) for t in dlg.turns[:max_turns]], set()) if times > 0 else set()
        self.voiced_lines.extend(f"{dlg.id}:{k + 1}" for k in sorted(voiced))
        ex = self.builder.dialogue(sc, dlg, replay=(times > 0 and full), max_turns=max_turns, translate=new_turns, heard_turns=voiced, voiced_turns=voiced)
        primary = [t.expect for k, t in enumerate(dlg.turns[:max_turns]) if t.expect and k not in voiced]
        self._record(primary, "dialogue", ex.item_ids)
        self.dialogues_played.append(dlg.id)
        if full:
            self.dialogues_whole_played[dlg.id] = self._dialogue_whole_plays(dlg) + 1

    def _play_listening(self, sc: Script, dlg: Dialogue, missing: set[str]) -> None:
        """The whole dialogue as listening (#149 step 3). A line the learner can say in full is asked as usual (#179).
        Any other line is heard with its meaning, not asked for: a listening scene never asks for a line that wasn't
        taught (#240; §9 #183 as revised by the concept). A line they could say part of is heard too, so no «Try it.»
        and no bonus question comes from a listening scene. With none missing it is an ordinary dialogue."""
        heard, partly = self.classify_turns(dlg)
        heard = heard | partly
        asked = [
            t.expect for t in dlg.turns
            if t.expect and t.expect not in heard
            and not (self.learner.knows(t.expect) and all(self.learner.knows(f) for f in t.expect_fill.values()))
        ]
        if asked:
            self.listening_asked.append({"dialogue": dlg.id, "items": asked})
        # the daily read's guard: a line asked here must be one the learner was taught (can say, or is repairing)
        self.listening_untaught += [
            t.expect for t in dlg.turns
            if t.expect and t.expect not in heard and not self.can_say_turn(t)
            and not all(self.learner.has_met(i) for i in [t.expect, *t.expect_fill.values()])
        ]
        if not missing and not heard:
            self._play_dialogue(sc, dlg)
            return
        ex = self.builder.dialogue(sc, dlg, translate=True, listening=heard)
        self._record([t.expect for t in dlg.turns if t.expect and t.expect not in heard], "dialogue", ex.item_ids)
        self.dialogues_listened.append(dlg.id)


def apply_to_learner(sc: Script, learner: LearnerState, today: date, presume_success: bool = True) -> None:
    """Update the learner model from a built script's metadata."""
    # Store only parts actually taught, not a worked example's queued parts. A new teaching replaces the old line.
    learner.learned_wholes.update({
        i: {k: whole[k] for k in ("through", "answer", "meaning", "fills") if k in whole}  # #643: the fills, so its meaning is read in the lesson's language
        for i, whole in (sc.meta.get("wholes_taught") or {}).items()
    })
    learner.record_lesson(
        sc.lesson_number,
        sc.meta.get("exposures", {}),
        today,
        presume_success=presume_success,
        ladders=sc.meta.get("ladders", {}),
    )
    for item_id in sc.meta.get("open_items", []):
        if item_id in learner.items:
            learner.items[item_id].open_practiced = sc.lesson_number
    for item_id in sc.meta.get("slow_models_reported", []):
        if item_id in learner.items:
            learner.items[item_id].slow_owed = ""  # #337: the model was played; a recall never clears it
    for item_id in sc.meta.get("hear_supports_reported", []):
        if item_id in learner.items:
            learner.items[item_id].hear_owed = ""  # #444: the listening support was played
    for item_id in sc.meta.get("embedded_items", []):
        learner.embedded[item_id] = sc.lesson_number
    if sc.meta.get("forms_modelled") is not None:
        learner.forms_modelled = (learner.forms_modelled or set()) | set(sc.meta["forms_modelled"])
    theme = sc.meta.get("theme")
    for key in sc.meta.get("heard_themes", []):
        learner.levels_last[key] = sc.lesson_number  # #483: a level heard again rests
    if second := sc.meta.get("second_theme"):
        theme_id, level = second.rsplit(":", 1)  # #327: the lesson's second new level counts as played, as its own theme's does
        learner.themes_done[theme_id] = max(learner.themes_done.get(theme_id, 0), int(level))
        learner.themes_last[theme_id] = sc.lesson_number
        learner.levels_last[second] = sc.lesson_number
        if heard := sc.meta.get("second_theme_heard"):
            learner.themes_heard[second] = sorted(set(learner.themes_heard.get(second, [])) | set(heard))  # a later replay says only these (#196)
    if theme and theme.get("plays"):
        learner.themes_done[theme["id"]] = max(learner.themes_done.get(theme["id"], 0), theme["level"])
        learner.themes_last[theme["id"]] = sc.lesson_number
        learner.levels_last[f"{theme['id']}:{theme['level']}"] = sc.lesson_number
        if theme.get("heard"):
            key = f"{theme['id']}:{theme['level']}"
            learner.themes_heard[key] = sorted(set(learner.themes_heard.get(key, [])) | set(theme["heard"]))
    for entry in sc.meta.get("listening_tried", []):
        for item_id in entry.get("unknown", []):
            if item_id not in learner.items:
                learner.tried[item_id] = sc.lesson_number
    for d in sc.meta.get("dialogues", []):
        learner.dialogues_done[d] = learner.dialogues_done.get(d, 0) + 1
    learner.dialogues_whole.update(sc.meta.get("dialogues_whole", {}))
    if not learner.caught_seeded:
        learner.caught_words = sorted(set(learner.caught_words) | set(sc.meta.get("caught_seed", [])))
        learner.caught_seeded = True
    learner.caught_words = sorted(set(learner.caught_words) | set(sc.meta.get("caught_words", [])))  # #339: a word asked about is not a catch word again
    for key in [*sc.meta.get("pick_outs_heard", []), *sc.meta.get("pick_out_answers_heard", []), *(f"number:{w}" for w in sc.meta.get("numbers_heard", [])), *(f"exchange:{ln}" for ln in sc.meta.get("exchange_lines", []))]:
        learner.listening_log[key] = sc.lesson_number  # #339: the pick-outs rotate across lessons; a log of what was heard, not practice
    for n in sc.meta.get("notes", []):
        learner.notes_heard[n] = learner.notes_heard.get(n, 0) + 1
        learner.notes_last_heard[n] = sc.lesson_number
    learner.heard_utterances.update(sc.meta.get("heard_utterances", []))
    for item_id in sc.meta.get("think_time_boosted", []):
        if item_id in learner.items:
            learner.items[item_id].extra_think_time = False  # used up; a later failure sets it again
    for b in sc.meta.get("bridges", []):
        learner.bridges_heard[b] = learner.bridges_heard.get(b, 0) + 1
    learner.lessons.append(
        {
            "number": sc.lesson_number,
            "date": today.isoformat(),
            "new_items": sc.meta.get("new_items", []),
            "reviewed_items": sc.meta.get("reviewed_items", []),
            "dialogues": sc.meta.get("dialogues", []),
            "dialogues_listened": sc.meta.get("dialogues_listened", []),
            "duration_s": round(sc.total_duration, 1),
            "due_at_start": sc.meta.get("due_at_start", 0),
            "due_not_fitted": len(sc.meta.get("due_not_fitted", [])),
            "pace": sc.meta.get("config", {}).get("new_items"),
        }
    )
