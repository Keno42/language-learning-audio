"""Build concrete prompt → pause → answer segments for an item at a stage.

The Builder is the only place that knows the *shape* of an exercise. The
planner decides *what* to practise and *when*; the renderer decides how it
sounds. Keep those three concerns apart.
"""

from __future__ import annotations

import itertools
import random
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

from . import whole_meaning
from .content import SUBJECTS, Curriculum, Dialogue, Item, Note, NOTE_TARGET_RE, TransformExample, said_of_words, split_note_span
from .learner import LearnerState
from .lines import familiarity
from .numbers import NUMBER_TAGS, number_in, plain_number, value_of
from .prompts import Prompts
from .sounds import hard_sounds, hard_words_of
from .script import Exercise, Script, Segment
from .stages import is_generative
from . import wholes
from .text import WORD, norm_utterance
from .timing import Timing


@dataclass
class Generated:
    """A sentence the learner has never heard verbatim (construction + fills)."""

    construction: Item
    fills: dict[str, Item]
    target: str
    meaning: str
    form: str | None = None  # "negative" / "question" (#171); None is the plain sentence

    @property
    def key(self) -> str:
        return _combo_key(self.construction, self.fills, self.form)

    @property
    def item_ids(self) -> list[str]:
        return [self.construction.id] + [f.id for f in self.fills.values()]


def _combo_key(construction: Item, fills: dict[str, Item], form: str | None = None) -> str:
    return construction.id + (f"~{form}" if form else "") + ":" + ",".join(f"{k}={v.id}" for k, v in sorted(fills.items()))


def _other_voice(speaker: str) -> str:
    """The native voice that isn't ``speaker`` (native_a is female, native_b male)."""
    return "native_b" if speaker == "native_a" else "native_a"


VOICE_OF = {"f": "native_a", "m": "native_b"}  # every profile voices native_a female, native_b male
# #429: the voice an instruction in the target language is said in. #563 (lessons 61 and 62: «the conversation's male voice and the
# instructions' voice are the same, so the switch is hard to hear»): a speaker of its own, ``command``, which a profile voices apart from the
# scenes (the owner, 2026-11-20: OpenAI's realtime voice), and which falls back to native_b's voice where it does not (``renderer.STANDS_IN``)
COMMAND_VOICE = "command"
# #429 step 26: the role of a form-work block's opening said as a taught instruction («Ein tala, ólíkar myndir: …»), so
# ``transitions.unmarked_turns`` can tell the block's own opening from any other instruction said first («Endurtaktu.»)
FORM_OPENING = "form_opening"
AFTER_AND = "og á eftir"  # #429 step 39: a contrast's second word, «Orðið breytist á eftir «elska» og á eftir «fyrir».», of words the learner has
GENDER_OF = {v: g for g, v in VOICE_OF.items()}


# where one sentence of a note's prose ends and the next begins (#259): after «. » «? » «! » «: » with a capital letter next, or after «。» «！» «？»
_SENTENCE_BREAK = re.compile(r"(?<=[.?!:])\s+(?=[A-ZÁÐÉÍÓÚÝÞÆÖ])|(?<=[。！？])")
_SENTENCE_END = re.compile(r"[.?!。！？][\"'”’)\]]*\s*$")
_FUNCTION_WORDS = frozenset({"á", "í", "með", "að", "og", "af", "um", "til", "frá", "við", "er", "en", "of", "ég", "þú"})
_FILL_WORD_RE = WORD


def _fills_repeat_a_word(fills: dict[str, Item]) -> bool:
    """Whether two fills of one sentence share a word (casefolded exact tokens of their targets; function words don't count).
    Inflected repeats («mjólk» / «mjólkur») are not caught."""
    seen: set[str] = set()
    for it in fills.values():
        words = {w for w in _FILL_WORD_RE.findall(it.target.casefold()) if w not in _FUNCTION_WORDS}
        if words & seen:
            return True
        seen |= words
    return False


_norm_utterance = norm_utterance  # the one definition lives in text.py (#281); the old name stays for the modules and tests that import it


def cue_is_answer(item: Item) -> bool:
    """A question that has no question in it (#277): the spoken cue of ``item`` (its spoken meaning, without the «as in …» tail) is its answer, as a name or «krónur» is."""
    answers = {_norm_utterance(a) for a in (item.target, item.target_m) if a}
    return _norm_utterance(item.spoken_meaning) in answers


BRIDGE_GLOSS_ENCOUNTERS = 2  # a partner_cue is glossed on the learner's first N hearings of that bridge
PROMPT_GLOSS_HEARINGS = 2  # a prompt_by line not yet known is glossed on its first N hearings in a lesson
FORM_SHARE = 0.25  # the most a negative or question form takes of a lesson's generated sentences (#171)
FORM_HARD_CAP = 0.35  # a form is not chosen at all if it would pass this share of the lesson's generated sentences
FORM_ALL_HARD_CAP = 0.5  # …nor any form that would leave the forms together above this share
FORM_CAP_FROM = 6  # …counted from this many generated sentences (before that a share is meaningless)
CONSTRUCTION_CEILING = 10  # generated sentences one construction may have in a lesson (#180; §9 "about ten uses", extended to patterns)
# #451 step 3b (the owner, on its review: one frame, one budget): a sentence whose one filler is a number and its pattern are one frame, asked in a lesson about
# as often as one new sentence's ladder (lesson 52 asked each of its new sentences 8–9 times). The pattern's generated sentences stop there; the
# sentence's own rungs and the pattern's introduction are not held to it
FRAME_BUDGET = 9
COMMAND_SUPPORT_LESSONS = 2  # #429 (owner, 2026-11-14): an instruction in Icelandic has its English in the lesson that teaches it and the next
NOUN_CASES = ("nom", "acc", "dat", "gen")  # #528 step 2: the cases a noun choice sets side by side, in the order it says them
FORM_EXTRA_NEW = 2  # sentences in a form taught this lesson, beyond the practice right after its note
SITUATION_FULL_MAX = 2  # a situation (authored, or a scene check's line) is narrated in full at most this often in a lesson (G12)
PART_BUILD_UP_WORDS = 3  # lesson 44: a part of this many words or more, introduced in its sentence, is built up from its end
SITUATION_RECENT = 3  # and is avoided while it is one of the last this many narrated (#273: the same situation twice a minute apart)


def meaning_text(known_lang: str, meaning: str) -> str:
    """Meaning text ready to drop into a template (``Builder._m``): a capital and closing punctuation, or for ja/zh/ko the
    bare text the phrasing templates wrap in 「」."""
    meaning = meaning.strip()
    if known_lang.split("-")[0] in ("ja", "zh", "ko"):
        return meaning.rstrip("。")
    meaning = meaning[:1].upper() + meaning[1:]
    if meaning[-1:] in ".?!…":
        return meaning
    return meaning + "."


def speak_as(prompts: Prompts, gender: str | None, prompt: str) -> str:
    """``prompt`` with «As a man:» / «As a woman:» in front when the answer's words follow the speaker's gender (``gender`` "m" / "f"), else as it is.
    The lesson and the written review say it the same way: a question whose answer has a woman's and a man's form names the one it expects."""
    return prompts.get(f"speak_as_{gender}", prompt=prompt) if gender else prompt


def answer_gender(answer: str, *items: Item) -> str | None:
    """Which speaker's form ``answer`` is, from the items it was made of: "m" when it holds an item's ``target_m``, "f" when it holds the ``target`` of an
    item that has one, None when no item's words follow the speaker's gender."""
    said = f" {_norm_utterance(answer)} "
    gendered = [it for it in items if it is not None and it.target_m]
    if any(f" {_norm_utterance(it.target_m)} " in said for it in gendered):
        return "m"
    if any(f" {_norm_utterance(it.target)} " in said for it in gendered):
        return "f"
    return None


def meaning_prompt(prompts: Prompts, known_lang: str, target_lang: str, meaning: str, context: str = "") -> str:
    """The cue that asks for ``meaning`` in the target language: «Say: …, as in: <context>» when the item has a context
    (a counting form, a bare number), else «How do you say: …». The lesson and the review questions share it."""
    if context:
        return prompts.get("meaning_in_context", meaning=meaning_text(known_lang, meaning).rstrip(".。"), context=context)
    return prompts.get("meaning", meaning=meaning_text(known_lang, meaning), language=prompts.language_name(target_lang))


WORKED_EXAMPLE_SEARCH = 2000  # fillings tried for a pattern's worked example the trust check allows


class NoAllowedSentence(Exception):
    """The trust check allows no sentence of this pattern with the fillers the learner has: nothing is said, the planner asks something else."""


# #429 step 4: the exercises whose cue may open with a frame said in Icelandic («Say:», «How do you say:»; step 5: a cloze's «Complete the sentence
# to say:», a new item's «Something new.»); not a note, whose prose stays as written
CUE_FRAME_KINDS = frozenset({"recall", "generative", "intro", "model", "embed", "connect"})
# #429: a cue's lead with a phrase of its own (``Builder.lead_line``): «Use it in a sentence.» (step 14), «Your turn.» (step 22), «Put it
# together yourself.» (step 23), the speaker's form, «As a man:» / «As a woman:» (step 25), and «Now something you haven't heard yet.» (step 40),
# each the most frequent English cue lead left on the replay when it was chosen
LEAD_COMMANDS = ("recombine_vocab_again_lead", "recombine_turn_lead", "recombine_build_lead", "speak_as_m_lead", "speak_as_f_lead",
                 "recombine_new_lead")
# #429 step 25: the speaker's form that can open another lead («As a woman: Put it together yourself.»), each said as a phrase of its own once taught
SPEAKER_LEADS = ("speak_as_m_lead", "speak_as_f_lead")


def cue_frames(prompts: Prompts, known_lang: str, target_lang: str) -> list[tuple[str, "re.Pattern"]]:
    """#429 step 4: the frames of a cue that asks the learner to say something, each with its instruction's phrasing key: «How do you say: …»
    (``how_say_frame``) and «Say: …», «In Icelandic, say: …» (``say_frame``), in the learner's language; step 5: a cloze's «Complete the
    sentence to say: …» (``cloze_frame``) and a new item's «Something new. …» (``new_frame``). A match has ``lead`` (the cue's words before
    the frame: «Now something you haven't heard yet.») and ``rest`` (what to say: «I'm looking for the bank.»), so the frame can be said by
    the taught phrase between them («Segðu:», «Hvernig segir maður:», «Kláraðu setninguna:», «Eitthvað nýtt.»)."""
    lang = re.escape(prompts.language_name(target_lang))
    if known_lang.split("-")[0] == "ja":
        return [
            ("how_say_frame", re.compile(r"^(?P<lead>.*?)(?P<rest>「[^」]+」)は、何と言いますか？$", re.S)),
            ("cloze_frame", re.compile(r"^(?P<lead>.*?)(?P<rest>「[^」]+」)と言うように、文を完成させてください。$", re.S)),
            ("new_frame", re.compile(r"^(?P<lead>)新しい表現です。(?P<rest>.+)$", re.S)),
            ("say_frame", re.compile(rf"^(?P<lead>.*?)(?:{lang}で)?(?P<rest>「[^」]+」)と言ってください。(?P<tail>.*)$", re.S)),
        ]
    return [
        ("how_say_frame", re.compile(r"^(?P<lead>)How do you say: (?P<rest>.+)$", re.S)),
        ("cloze_frame", re.compile(r"^(?P<lead>.*?)Complete the sentence to say: (?P<rest>.+)$", re.S)),
        ("new_frame", re.compile(r"^(?P<lead>)Something new\. (?P<rest>.+)$", re.S)),
        ("say_frame", re.compile(rf"^(?P<lead>.*?)(?:In {lang}, say|Say): (?P<rest>.+)$", re.S)),
    ]


def meaning_prompts(prompts: Prompts, known_lang: str, target_lang: str, meaning: str, context: str = "") -> list[str]:
    """Every wording ``meaning_prompt`` can give for this item (the prompts file lists several templates per key)."""
    if context:
        key, fmt = "meaning_in_context", {"meaning": meaning_text(known_lang, meaning).rstrip(".。"), "context": context}
    else:
        key, fmt = "meaning", {"meaning": meaning_text(known_lang, meaning), "language": prompts.language_name(target_lang)}
    val = prompts.data[key]
    return [t.format(**fmt) for t in (val if isinstance(val, list) else [val])]


@dataclass
class Builder:
    cur: Curriculum
    prompts: Prompts
    timing: Timing
    learner: LearnerState
    rng: random.Random = field(default_factory=lambda: random.Random(0))
    translate_partner: bool = True  # narrate the meaning of partner lines in dialogues
    # #415: a conversation ends with «That's the end of the conversation.», built in so the lesson's time counts it; the planner
    # drops it where a listening task, another conversation, an aside or the closing follows (``transitions.close_tasks``)
    close_conversations: bool = False
    used_combos: set[str] = field(default_factory=set)
    used_examples: set[str] = field(default_factory=set)
    heard: set[str] = field(default_factory=set)  # normalised target-language lines presented this lesson
    echo_asked: int = 1  # a line is repeated after the model only for its first asking this lesson (#192)
    said_cap: int = 0  # >0: a sentence said this often in the lesson is not asked again as a part's sentence (#192)
    joint_parts: dict = field(default_factory=dict)  # part id → the other new parts of the same line taken out of it in the same exercise (#280)
    modeled_wholes: dict = field(default_factory=dict)  # part id → {through, answer, meaning, gender}: the sentence a pattern's worked example modelled with it (#262)
    wholes_taught: dict = field(default_factory=dict)  # part id → {through, answer, meaning}: the sentence it was introduced in (#239), taught whole today, as taught
    purposes_said: set = field(default_factory=set)  # #648: instructions whose ``<key>_purpose`` was said this lesson (once a lesson, while supported)
    form_reasons_said: set = field(default_factory=set)  # constructions whose ``form_reason`` was said this lesson (#270: once a lesson per frame)
    _cue_frame_rx: list | None = None  # #429 step 4: ``cue_frames`` for the learner's language, built on first use
    novelty_announced: set = field(default_factory=set)  # (construction, form) already announced as «something you haven't heard yet» this lesson (#197)
    said: Counter = field(default_factory=Counter)  # how often each sentence was said this lesson: model answers, echoes, the intro once, partner lines (#192)
    _frames: dict | None = None  # #451 step 3b: pattern id -> its number frame (the pattern and its number phrases), built once
    produced: Counter = field(default_factory=Counter)  # how often the learner was asked for each line this lesson: the echo only while it teaches
    recent_answers: list[str] = field(default_factory=list)  # the last two answers said (normalised): a generated sentence is not the one just asked (#190)
    in_lesson: set[str] = field(default_factory=set)  # items introduced this lesson: usable as parts
    plain: set[str] = field(default_factory=set)  # #439 step 1a: items introduced plainly (a plain number): heard, repeated once, said once, no slow model
    # lesson 51 (the owner: «fimm þúsund krónur / tíu… が新出フレーズ扱いになるのは違和感がある»): a plain number made only of words the learner has
    # is not introduced as new: it is asked once as a use of what they know, the model after it (``_intro_from_known``)
    from_known: set[str] = field(default_factory=set)
    ask_count: Callable[[str], int] | None = None  # how often a sentence was asked this lesson (#336): a pattern with every combination used asks the filling asked fewest times
    ask_cap: int = 0  # #336: a pattern's sentence asked this many times a lesson (any path) is not asked again by a sibling recall; 0: no cap
    # #281 finding 2: whether a learner's line was said before is the planner's decision (``Planner.reply_familiarity``); None: ``lines.familiarity``
    familiarity: Callable[[list[str], str, bool], tuple[list[str], bool]] | None = None
    # the trust check (the owner, 2026-11-28; ``Planner.usual_line``): whether a sentence has no pair of neighbouring words that no Icelandic text has;
    # None: every sentence is made
    usual: Callable[[str], bool] | None = None
    _situation_uses: dict[str, int] = field(default_factory=dict)  # situation cues narrated this lesson, per item
    _situation_texts: dict[str, int] = field(default_factory=dict)  # times each situation was narrated in full (``_narrated``)
    _recent_situations: list = field(default_factory=list)  # the situations narrated, newest last (``situation_rank``)
    _examples_said: list = field(default_factory=list)  # a transform's pairs shown or asked this lesson («item:source»), oldest first (``_pick_example``)
    _last_instruction: str | None = None  # the transform instruction asked last: «Same change:» refers back to it only (``_transform_prompt``)
    _last_instruction_ex: int | None = None  # the exercise it was asked in: «Same change:» only right after it (lesson 43)
    voiced_guide_said: bool = False  # #438: the lesson has said once that short replies are played; later plays don't repeat it
    _mixed_review_said: bool = False  # «Quick review» is announced once a lesson
    _gender_uses: dict[str, int] = field(default_factory=dict)  # speaker-gendered recalls this lesson, per item
    boosted: set[str] = field(default_factory=set)  # items whose answer pauses got the after-failure time
    _last_partner_cue: int | None = None  # index of the latest partner-line cue exercise (no repeated "Reply.")
    _prompt_glosses: dict[str, int] = field(default_factory=dict)  # partner-line cues glossed this lesson, per prompting item
    notes_taught: set[str] = field(default_factory=set)  # notes played this lesson (the learner state updates after it)
    construction_counts: dict[str, int] = field(default_factory=dict)  # generated sentences this lesson, by construction (#180)
    form_counts: dict[str, int] = field(default_factory=dict)  # generated sentences this lesson, by form ("plain", "negative", "question")
    form_extra: dict[str, int] = field(default_factory=dict)  # …of a form taught this lesson, outside its practice right after the note
    forms_modelled: set[str] | None = None  # "construction:form" keys modelled in an earlier lesson or this one (#211); seeded from the learner
    models_now: list[str] = field(default_factory=list)  # …the ones modelled this lesson

    def __post_init__(self) -> None:
        if self.forms_modelled is None:
            saved = self.learner.forms_modelled
            self.forms_modelled = set(saved) if saved is not None else self._seed_forms_modelled()

    def _seed_forms_modelled(self) -> set[str]:
        """A learner file from before #211: a construction whose form sentence was already said or heard counts as modelled, so
        the gate does not lock the forms the learner has met since lessons 14-15."""
        heard = self.learner.heard_utterances
        out: set[str] = set()
        if not heard:
            return out
        for c in self.cur.items:
            if c.kind != "construction" or not c.forms:
                continue
            options = {slot: self.cur.items_with_tag(tag, c) for slot, tag in c.slots.items()}
            if not all(options.values()):
                continue
            combos = self._product(options, list(options))
            for form in c.forms:
                if any(_norm_utterance(self.cur.resolve_slots(c, fills, g, form)[0]) in heard for fills in combos for g in "fm"):
                    out.add(f"{c.id}:{form}")
        return out

    def form_modelled(self, construction: Item, form: str) -> bool:
        """Whether a generated sentence may take ``form`` for ``construction`` (#211): the learner knows the construction and has been
        shown the form, in an earlier lesson or this one."""
        return self.learner.knows(construction.id) and f"{construction.id}:{form}" in (self.forms_modelled or ())

    # ------------------------------------------------------------------ utils

    @property
    def tl(self) -> str:
        return self.cur.target_lang

    @property
    def kl(self) -> str:
        return self.cur.known_lang

    def _m(self, meaning: str) -> str:
        """Meaning text ready to drop into a template: starts with a capital (every template
        puts it at the start of a sentence or after "Say:") and ends with punctuation."""
        return meaning_text(self.kl, meaning)

    def situation_rank(self, text: str) -> int | None:
        """The one rule for narrating a situation in full, an item's authored one or a scene check's line (§9 "Repetition"). None: no room, narrated
        ``SITUATION_FULL_MAX`` times this lesson already (G12: the same English situation came back 7–10 times; a scene line shared by many sentences,
        14 times in a simulated lesson, review of #361); the cue is then the meaning, short, or the partner's line. 1: room, but one of the last
        ``SITUATION_RECENT`` narrated (#273), so a cue that has another way takes it. 0: free. The cap is a limit and recency a preference: an
        authored situation recalled at the situation stage has no other way and is narrated again (#273 avoided it with another variant only; a
        new item's recalls right after its introduction need it), while a scene line has the sentence's meaning (``scene_line``)."""
        if self._situation_texts.get(text, 0) >= SITUATION_FULL_MAX:
            return None
        return 1 if text in self._recent_situations[-SITUATION_RECENT:] else 0

    def _narrated(self, text: str, recent: bool = True) -> None:
        """A situation narrated in full: counted for ``situation_rank``. Every path that narrates one calls it. ``recent=False``: a transform's
        instruction, under the cap only; it is no situation a cue could pick instead, so it does not push a situation out of the last
        ``SITUATION_RECENT`` (#273)."""
        self._situation_texts[text] = self._situation_texts.get(text, 0) + 1
        if recent:
            self._recent_situations.append(text)

    def _next_situation(self, item: Item) -> str | None:
        """The next variant by rotation with the best ``situation_rank`` (a free one before a recent one); the rotation's own when none has room
        (callers check ``situation_room`` first)."""
        base = (self.learner.items[item.id].exposures if item.id in self.learner.items else 0) + self._situation_uses.get(item.id, 0)
        variants = list(item.situations) or ([item.situation] if item.situation else [])
        if not variants:
            return None
        ranked = [(r, k) for k in range(len(variants)) if (r := self.situation_rank(variants[(base + k) % len(variants)])) is not None]
        return variants[(base + min(ranked)[1]) % len(variants)] if ranked else item.situation_for(base)

    def situation_room(self, item: Item) -> bool:
        """Whether some authored situation of ``item`` has room this lesson (``situation_rank``)."""
        variants = list(item.situations) or ([item.situation] if item.situation else [])
        return any(self.situation_rank(t) is not None for t in variants)

    def _cue(self, item: Item, meaning: str | None = None) -> str | None:
        """A connect() turn's cue: the situation while it may still be narrated in full, else
        the meaning, short. ``meaning`` is the filled sentence's, for a construction (#178): its own
        ``spoken_meaning`` is the unfilled template."""
        if self.situation_room(item):
            return self._situation(item)
        return self._meaning_prompt(meaning or item.spoken_meaning)

    def prompt_item(self, item: Item) -> tuple[Item, bool] | None:
        """G12: the item whose line the partner says as ``item``'s cue, and whether the line goes
        bare. Bare (no English at all) only when the learner knows it and it isn't open (#149:
        a line they reported not being able to say is no cue). Introduced earlier this lesson,
        met but not yet known, or open: the line, then once what it means, the way a partner
        bridge does. None (the line was never met): narrate the authored situation."""
        if not item.prompt_by or item.kind == "construction" or item.target_m:
            return None
        prompt = self.cur.by_id.get(item.prompt_by)
        if prompt is None:
            return None
        if self.learner.knows(prompt.id) and not self.learner.is_open(prompt.id):
            return prompt, True
        if self._available(prompt.id) or self.learner.has_met(prompt.id):
            return prompt, False
        return None

    def _partner_cue_recall(self, sc: Script, item: Item, prompt: Item, bare: bool) -> Exercise:
        """A situation recall whose cue is the partner's line, in Icelandic. «Reply.» frames it
        unless the exercise just before was one too; unless ``bare``, the line's meaning follows
        on its first ``PROMPT_GLOSS_HEARINGS`` hearings in the lesson (the way a bridge does); then an example answer («For example: All good, thanks.»).
        The partner speaks in the male voice, the model answer in the female one."""
        follows_cue = bool(sc.exercises) and sc.exercises[-1].index == self._last_partner_cue
        ex = sc.new_exercise("recall", "situation", [item.id], f"situation: {item.target}")
        if not follows_cue:
            self._narr(sc, ex, self.prompts.get("reply"))
        self._speak(sc, ex, prompt.target, speaker="native_b", role="prompt")
        if not bare and self._prompt_glosses.get(prompt.id, 0) < PROMPT_GLOSS_HEARINGS:
            self._prompt_glosses[prompt.id] = self._prompt_glosses.get(prompt.id, 0) + 1
            self._beat(sc, ex)
            self._narr(sc, ex, self.prompts.get("dialogue_partner_said", meaning=self._m(prompt.spoken_meaning)))
        # lesson 29: after «Reply.» and a line heard often enough to go unglossed, nothing said what to answer. An example answer, worded as one (another
        # reply is not wrong); the written review keeps the partner's line as its cue (``Script.review_questions`` skips the role)
        self._beat(sc, ex)
        self._narr(sc, ex, self.prompts.get("reply_example", meaning=self._m(item.spoken_meaning)), role="example")
        self._answer_pause(sc, ex, item.target, item, generative=True)
        self._answer(sc, ex, item.target, speaker="native_a")
        self._gap(sc, ex)
        self._last_partner_cue = ex.index
        return ex

    def _situation(self, item: Item) -> str | None:
        """The situation cue to narrate now, rotated by past exposures plus the cues already
        narrated this lesson (exposures only update after the lesson). Every narration of an
        item's own cue advances it, connect() included, so the next one is a different variant
        whenever the item has one."""
        cue = self._next_situation(item)
        self._situation_uses[item.id] = self._situation_uses.get(item.id, 0) + 1
        if cue:
            self._narrated(cue)
        return cue

    # ---- the speaker's gender (Item.target_m) -----------------------------

    def speaker_gender(self, item: Item | None, voice: str | None = None, gendered: bool | None = None) -> str | None:
        """For an item whose words follow the speaker's gender, which form this recall asks
        for: the one ``voice`` implies when an exchange fixes it, else alternating with the
        item's exposures so both get practised. None when the words don't change.
        ``gendered`` overrides whether they do (a construction depends on its fills, a
        transform on its example); by default, whether the item has a ``target_m``."""
        if gendered is None:
            gendered = bool(item and item.target_m)
        if item is None or not gendered:
            return None
        if voice is not None:
            return GENDER_OF[voice]
        base = self.learner.items[item.id].exposures if item.id in self.learner.items else 0
        offset = self._gender_uses.get(item.id, 0)
        self._gender_uses[item.id] = offset + 1
        return "fm"[(base + offset) % 2]

    @staticmethod
    def _gendered(item: Item, gender: str | None) -> str:
        return item.target_m if gender == "m" and item.target_m else item.target

    def _fills_gendered(self, construction: Item, fills: dict[str, Item], form: str | None = None) -> bool:
        """Whether a filled construction's words follow the speaker's gender: a fill has a
        man's form («glöð» / «glaður»); «einmana» is the same for both. Not in a template whose subject is the person
        spoken to: «Ertu þreytt?» follows the woman asked, whom the meaning names (``Curriculum.speaker_agrees``)."""
        return self.cur.speaker_agrees(construction, form) and any(f.target_m for f in fills.values())

    def _filled(self, construction: Item, fills: dict[str, Item], voice: str | None = None, form: str | None = None) -> tuple[str | None, str]:
        """(speaker gender or None, target) for ``construction`` filled with ``fills``: when a
        fill has a man's form, pick which form this exercise asks for (``speaker_gender``)."""
        gender = self.speaker_gender(construction, voice, gendered=self._fills_gendered(construction, fills, form))
        return gender, self.cur.resolve_slots(construction, fills, gender, form)[0]

    def forms_taught(self) -> set[str]:
        """The forms of constructions («negative», «question») whose teaching note the learner has
        heard, in an earlier lesson or this one (#171): only those are used in generated sentences."""
        return {
            n.teaches for n in self.cur.notes
            if n.teaches and (self.learner.notes_heard.get(n.id, 0) > 0 or n.id in self.notes_taught)
        }

    def _as(self, gender: str | None, prompt: str) -> str:
        """``prompt`` with "As a man:" / "As a woman:" in front when the words depend on it."""
        return speak_as(self.prompts, gender, prompt)

    def _meaning_prompt(self, meaning: str, context: str = "") -> str:
        return meaning_prompt(self.prompts, self.kl, self.tl, meaning, context)

    def _successes(self, item: Item) -> int:
        st = self.learner.items.get(item.id)
        return st.successes if st else 0

    def _narr(self, sc: Script, ex: Exercise, text: str, role: str | None = None) -> None:
        if role is None and ex.kind in CUE_FRAME_KINDS and self._framed_cue(sc, ex, text):
            return
        sc.add(Segment("narrate", "instructor", text, self.kl, 1.0, self.timing.speech_estimate(text, self.kl), role, ex.index))

    def _framed_cue(self, sc: Script, ex: Exercise, text: str) -> bool:
        """#429 step 4 (lesson 59: «Say: …» 40 times and «How do you say: …» 18 times, the English lines left): a cue that asks the learner to
        say something («Now something you haven't heard yet. Say: I'm looking for the bank.») said with its frame in Icelandic once taught: the
        lead in the learner's language, the frame («Segðu:», with «Say:» after it while ``command_support`` holds), then what to say, which
        stays in the learner's language. Said as the cue is built, so the lesson's time counts it. False (the cue as it was) when no frame
        (``cue_frames``) matches, it is not taught, or the exercise asks for the frame's own phrase (the cue would say the answer)."""
        if self._cue_frame_rx is None:
            self._cue_frame_rx = cue_frames(self.prompts, self.kl, self.tl)
        for key, rx in self._cue_frame_rx:
            m = rx.match(text)
            if not m:
                continue
            item = self.command_item(key)
            if item is None or item.id in ex.item_ids:
                return False
            lead = m.group("lead").strip()
            rest = (m.group("rest") + (m.groupdict().get("tail") or "")).strip()
            if lead:
                self.lead_line(sc, ex, lead)
            self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
            if self.command_support(item):
                support = self.prompts.get(key)
                sc.add(Segment("narrate", "instructor", support, self.kl, 1.0, self.timing.speech_estimate(support, self.kl), "command_support", ex.index))
            hint = self._hint_tail(ex, rest)
            if hint is not None:
                rest = rest[: -len(self.prompts.get("hint_frame"))].strip()
            sc.add(Segment("narrate", "instructor", rest, self.kl, 1.0, self.timing.speech_estimate(rest, self.kl), None, ex.index))
            if hint is not None:
                self._speak(sc, ex, hint.target, speaker=COMMAND_VOICE, role="command")
                if self.command_support(hint):
                    support = self.prompts.get("hint_frame")
                    sc.add(Segment("narrate", "instructor", support, self.kl, 1.0, self.timing.speech_estimate(support, self.kl), "command_support", ex.index))
            return True
        return False

    def lead_line(self, sc: Script, ex: Exercise, lead: str, alone: bool = False) -> None:
        """A cue's lead before what to say: in the target language once taught when it is a lead with its own phrase (``LEAD_COMMANDS``: «Use it
        in a sentence.» as «Notaðu það í setningu.», #429 step 14), with the learner's own after it while ``command_support`` holds; else as
        written. ``alone``: no frame follows in the target language (a scene's cue does), so a beat keeps the phrase apart, as ``_instruct``.
        A lead that opens on the speaker's form («As a woman: Put it together yourself.») says that form's phrase, once taught, and then the rest
        as a lead of its own (#429 step 25: «Sem kona:» names the form the answer takes, the other lead what to do)."""
        for head_key in SPEAKER_LEADS:
            head = self.prompts.get(head_key)
            head_item = self.command_item(head_key)
            if lead.startswith(head + " ") and head_item is not None and head_item.id not in ex.item_ids:
                self.lead_line(sc, ex, head)
                self.lead_line(sc, ex, lead[len(head):].strip(), alone=alone)
                return
        key = next((k for k in LEAD_COMMANDS if self.prompts.get(k) == lead), None)
        item = self.command_item(key) if key else None
        if item is None or item.id in ex.item_ids:
            sc.add(Segment("narrate", "instructor", lead, self.kl, 1.0, self.timing.speech_estimate(lead, self.kl), None, ex.index))
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        if self.command_support(item):
            sc.add(Segment("narrate", "instructor", lead, self.kl, 1.0, self.timing.speech_estimate(lead, self.kl), "command_support", ex.index))
        elif alone:
            self._beat(sc, ex)

    def _hint_tail(self, ex: Exercise, rest: str) -> Item | None:
        """#429 step 12: the phrase that says a hinted cue's last words, «The first word is:», as a line of its own before the first word («Fyrsta
        orðið:»), once taught; None when the cue does not end on them or the exercise asks for that phrase (the hint would be its first word)."""
        if not rest.endswith(self.prompts.get("hint_frame")):
            return None
        item = self.command_item("hint_frame")
        return None if item is None or item.id in ex.item_ids else item

    def command_item(self, key: str) -> Item | None:
        """#429: the phrase that says the instruction ``key`` in the target language, once the learner has it (met before, or taught in this
        lesson); None while they do not, and the instruction is said in their language."""
        return next((i for i in self.cur.items if i.command == key and (self._had(i.id) or (i.made_of and all(self._had(p) for p in i.made_of)))), None)

    def command_sentences(self, item: Item) -> list[str]:
        """The lines an instruction is said as: each of its sentences a clip of its own (``made_of``), else the phrase. Lesson 76: «Hvað kostar
        þetta? Hlustaðu og segðu það.» said as one request to the instructions' voice came out acted, while its sentence «Hlustaðu og segðu
        það.», taught alone, did not; said as its sentences, that one is the clip the learner was taught, and the question is one short line, as
        every other instruction is."""
        parts = [self.cur.by_id.get(ref) for ref in item.made_of]
        return [p.target for p in parts] if parts and None not in parts else [item.target]

    def _had(self, item_id: str) -> bool:
        return self.learner.has_met(item_id) or item_id in self.in_lesson

    def command_support(self, item: Item) -> bool:
        """#429: whether the instruction in the learner's language follows the target-language one: in the lesson that teaches it and the next
        (``COMMAND_SUPPORT_LESSONS``), and again after a failure (``is_open``). The owner, after lesson 56 («the instructions in both languages
        never end»): no complaint is understanding, and a complaint can only come in a lesson's feedback, so the English goes from the third
        lesson. Before, it waited for two recalls in the written review, which «Endurtaktu.» had not had four lessons after it was taught."""
        st = self.learner.items.get(item.id)
        if item.made_of and (st is None or not st.introduced_lesson):
            # #429, lesson 75: said from its sentences, it has the English while one of its taught instructions does; a line the learner has
            # (the question «Hvað kostar þetta?») needs none
            parts = [p for p in (self.cur.by_id.get(ref) for ref in item.made_of) if p is not None and p.command]
            return any(self.command_support(p) for p in parts)
        if st is None or not st.introduced_lesson or self.learner.is_open(item.id):
            return True  # taught in this lesson, or failing
        return self.learner.next_lesson_number() - st.introduced_lesson < COMMAND_SUPPORT_LESSONS

    def _instruct(self, sc: Script, ex: Exercise, key: str, frame: bool = False, role: str | None = None) -> None:
        """An instruction (``key``, a phrasing key): in the target language once taught («Endurtaktu.»), with the learner's own after it while
        ``command_support`` holds («Endurtaktu.» «Repeat.»); alone, a beat keeps it apart from the line it introduces. Before it is taught,
        the learner's own, as always. ``frame``: the instruction is a framing line («Listen again.», ``_frame``), so a beat follows it in
        either language. ``role``: the line keeps it on both segments once taught (an aside's end, which ``transitions.unmarked_turns`` reads
        by its role), as ``command_segments`` does for a way back; else ``command`` and ``command_support``."""
        item = self.command_item(key)
        if item is None:
            if frame:
                self._frame(sc, ex, self.prompts.get(key))
            else:
                self._narr(sc, ex, self.prompts.get(key))
            return
        for sentence in self.command_sentences(item):
            self._speak(sc, ex, sentence, speaker=COMMAND_VOICE, role=role or "command")
        if self.command_support(item):
            self._narr(sc, ex, self.prompts.get(key), role=role or "command_support")
            self._purpose(sc, ex, key)
            if frame:
                self._beat(sc, ex)
        else:
            self._beat(sc, ex)

    def _purpose(self, sc: Script, ex: Exercise, key: str, role: str | None = "command_support") -> bool:
        """#648: an instruction whose words do not say what it is for («Byrjum á endanum.», 'let's begin at the end': the sentence is built up
        from its last words) says it (``<key>_purpose``) once a lesson: at its introduction, and after its English while that follows it
        (``command_support``). True when it was said."""
        purpose = f"{key}_purpose"
        if purpose not in self.prompts.data or key in self.purposes_said:
            return False
        self.purposes_said.add(key)
        self._narr(sc, ex, self.prompts.get(purpose), role=role)
        return True

    def _lead_instruct(self, sc: Script, ex: Exercise, whole_key: str, key: str, frame: bool = False, gender: str | None = None) -> bool:
        """#429 step 2 (lesson 56: «"Repeat" was learned in Icelandic, but some instructions still say it only in English»): a line that ends
        on an instruction («A sentence from a pattern you know. Listen, then repeat.», «Let's begin at the end. Repeat each part.»)
        says its lead in the learner's language (``<whole_key>_lead``) and the instruction ``key`` as a line of its own, through
        ``_instruct``, once that is taught («Hlustaðu.», «Endurtaktu.»). Before, the whole line as it was. ``frame``: the line is a framing
        line (``_frame``), so a beat follows it in either form. True when it was split: «Listen, then repeat.» is then «Hlustaðu.» alone, and
        the caller says «Endurtaktu.» where the repetition comes, if nothing else in the exercise does. #429 step 8: a lead that is taught itself
        («Byrjum á endanum.», ``build_up_lead``) is said through ``_instruct`` too."""
        if self.command_item(key) is None:
            text = self._as(gender, self.prompts.get(whole_key))
            if frame:
                self._frame(sc, ex, text)
            else:
                self._narr(sc, ex, text)
            return False
        lead = f"{whole_key}_lead"
        if self.command_item(lead) is not None:  # #429 step 8: the lead itself taught («Byrjum á endanum.», step 37 «Í annarri setningu.»)
            if gender:  # the speaker's form the sentence takes stays said, as its own lead («Sem kona:», step 25)
                self.lead_line(sc, ex, self.prompts.get(f"speak_as_{gender}_lead"), alone=True)
            self._instruct(sc, ex, lead)
        else:
            self._narr(sc, ex, self._as(gender, self.prompts.get(lead)))
        self._instruct(sc, ex, key, frame=frame)
        return True

    def _intro_command(self, sc: Script, item: Item) -> Exercise:
        """#429: an instruction taught as material. «From now on, this instruction is in Icelandic:» «Endurtaktu.» «It means: Repeat.», said after
        the model, what it is for where its words do not say it (#648: ``<command>_purpose``), and a first retrieval from its meaning, which the
        next day's review asks too."""
        ex = sc.new_exercise("intro", "intro", [item.id], f"new instruction: {item.target}")
        self.said[_norm_utterance(item.target)] += 1
        self._frame(sc, ex, self.prompts.get("command_intro"))
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE)
        self._beat(sc, ex)
        self._narr(sc, ex, self.prompts.get("command_means", meaning=self._m(self.command_words(item.command))))
        self._beat(sc, ex)
        if self._purpose(sc, ex, item.command, role=None):
            self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE)
        self._repeat_pause(sc, ex, item.target)
        self._narr(sc, ex, self._meaning_prompt(item.spoken_meaning))
        self._answer_pause(sc, ex, item.target, item, generative=False)
        self._answer(sc, ex, item.target, speaker=COMMAND_VOICE)
        self._gap(sc, ex)
        return ex

    def command_words(self, key: str) -> str:
        """What the instruction ``key`` says in the learner's language, for «It means: …»: its line without the colon that leads on («It means: The
        answer.», not «The answer:.») and without the slot a lesson fills (#429 step 28: «The verb is «{form}».» is taught as «The verb is»).
        ``<key>_words``, where the line says what to do rather than what the instruction says (ja ``embed_known``), is its meaning instead (#786)."""
        if f"{key}_words" in self.prompts.data:
            return self.prompts.get(f"{key}_words")
        line = self.prompts.get(key)
        words = line.split("«{", 1)[0].rstrip(" :：、")
        return words or NOTE_TARGET_RE.sub("", line).strip(" :：、。")

    def command_segments(self, key: str, ex_index: int, role: str | None = None) -> list[Segment] | None:
        """#429: the segments of the instruction ``key`` said in the target language, for a line written after the lesson was built (the way
        in, «Listen.», and the ways back, ``transitions.close_tasks``); None while it is not taught. ``role``: the line keeps its role on both
        segments (a way back, which ``transitions.unmarked_turns`` wants as the exercise's last spoken line), else ``command`` and
        ``command_support``."""
        item = self.command_item(key)
        if item is None:
            return None
        out = [Segment("speak", COMMAND_VOICE, t, self.tl, 1.0, self.timing.speech_estimate(t, self.tl), role or "command", ex_index)
               for t in self.command_sentences(item)]
        if self.command_support(item):
            text = self.prompts.get(key)
            out.append(Segment("narrate", "instructor", text, self.kl, 1.0, self.timing.speech_estimate(text, self.kl), role or "command_support", ex_index))
        return out

    def _frame(self, sc: Script, ex: Exercise, text: str) -> None:
        """A framing line that introduces an example or a scene, then a beat before the target-language line (#241, lesson
        20: «sometimes no pause between the instructor's line and the example»). A cue for the learner's own action
        («Repeat.», «Slowly.», «The first word is:») joins its line at once and is not a framing line."""
        self._narr(sc, ex, text, role="frame")
        self._beat(sc, ex)

    def _speak(
        self,
        sc: Script,
        ex: Exercise,
        text: str,
        speaker: str = "native_a",
        rate: float = 1.0,
        role: str | None = None,
        lang: str | None = None,
        speech_text: str | None = None,
    ) -> None:
        """``lang`` overrides the target language (a third-language example in a note);
        ``speech_text`` is what the TTS provider receives when it differs from ``text``."""
        lang = lang or self.tl
        sc.add(Segment("speak", speaker, text, lang, rate, self.timing.speech_estimate(speech_text or text, lang, rate), role, ex.index, speech_text))
        if lang == self.tl and role not in ("partial", "hint"):  # a cloze fragment or first-word hint isn't the utterance
            self.heard.add(_norm_utterance(text))
            if ex.kind == "dialogue" and role is None:
                self.said[_norm_utterance(text)] += 1

    def _answer(self, sc: Script, ex: Exercise, text: str, speaker: str = "native_a", rate: float = 1.0) -> None:
        sc.add(Segment("answer", speaker, text, self.tl, rate, self.timing.speech_estimate(text, self.tl, rate), None, ex.index))
        self.heard.add(_norm_utterance(text))
        self.recent_answers = (self.recent_answers + [_norm_utterance(text)])[-2:]
        if ex.kind != "intro":
            self.said[_norm_utterance(text)] += 1

    def is_new_utterance(self, text: str) -> bool:
        """True only if the learner has never been presented this target-language line: not
        this lesson, not in an earlier one, and not as the target of an item already met
        («Eigðu góðan dag.» is both an authored phrase and a generated sentence)."""
        n = _norm_utterance(text)
        if n in self.heard or n in self.learner.heard_utterances:
            return False
        return not any(n in (_norm_utterance(it.target), _norm_utterance(it.target_m)) for it in self.cur.items if self.learner.has_met(it.id))

    def _pause(self, sc: Script, ex: Exercise, seconds: float, role: str, floor: float | None = None) -> None:
        """``floor``: what fitting the audio to length may shrink this pause to, at most."""
        sc.add(Segment("pause", None, None, None, 1.0, seconds, role, ex.index, floor=floor))

    def _beat(self, sc: Script, ex: Exercise) -> None:
        self._pause(sc, ex, self.timing.beat, "beat")

    def _speak_spaced(self, sc: Script, ex: Exercise, text: str, speaker: str, spaced: bool, gap: float | None = None) -> None:
        """A partner line, and when ``spaced`` (the learner just asked for it slower, #261) said word by word at natural speed with a short gap between the words:
        gaps, not stretched sounds. The final punctuation stays on the last word; the transcript shows the line once (``Script.transcript``).
        ``gap``: the pause between the words, the timing's ``word_gap`` by default."""
        gap = self.timing.word_gap if gap is None else gap
        words = text.split()
        if not spaced or len(words) < 2:
            self._speak(sc, ex, text, speaker=speaker)
            return
        for n, word in enumerate(words):
            if n:
                self._pause(sc, ex, gap, "word_gap", floor=gap)
            self._speak(sc, ex, word, speaker=speaker, role="spaced")

    def _slow_line(self, sc: Script, ex: Exercise, text: str, speaker: str = "native_a") -> None:
        """#302: a line of two or more words is modelled «slowly» the way #261's reply is: word by word at natural speed with a gap between the words, never
        stretched sounds. A single word is just said (the callers keep the stretched rate for nothing)."""
        self._speak_spaced(sc, ex, text, speaker, True, gap=self.timing.intro_word_gap)

    def _gap(self, sc: Script, ex: Exercise) -> None:
        self._pause(sc, ex, self.timing.between_exercises, "beat")

    def _beat_after_partner(self, sc: Script, ex: Exercise) -> None:
        """A partner's line is always followed by a beat before the next narration (#272), as a learner's line is; none doubled."""
        last = sc.segments[-1] if sc.segments else None
        if not (last is not None and last.type == "pause" and last.role == "beat"):
            self._beat(sc, ex)

    def reply_familiarity(self, ids: list[str], text: str, literal: bool) -> tuple[list[str], bool]:
        """A learner's line's items and whether it was said before (#272): the planner's decision (``Planner.reply_familiarity``, #281 finding 2),
        which a planner sets here; a builder on its own makes it by the same rule (``lines.familiarity``)."""
        if self.familiarity is not None:
            return self.familiarity(ids, text, literal)
        return familiarity(self.cur, self.learner, ids, text, literal)

    def _reply_pause(self, sc: Script, ex: Exercise, expected: str, item: Item | None, ids: list[str], known: bool) -> None:
        """The pause for a conversation turn's reply (#272). A line the learner has said before is answered from the situation, not from a novel
        combination: no thinking bonus, and the items' own successes and difficulty set the familiarity. A first-time or open line keeps the
        pause it had. The floor stays the recall floor either way."""
        if not known:
            self._answer_pause(sc, ex, expected, item, generative=True)
        elif item is not None:
            self._answer_pause(sc, ex, expected, item, generative=False)
        else:
            items = [self.cur.by_id[i] for i in ids if i in self.cur.by_id]
            secs = self.timing.answer_pause(
                expected, self.tl,
                difficulty=max((i.difficulty for i in items), default=2),
                successes=min((self._successes(i) for i in items), default=0),
                generative=False,
            )
            self._pause(sc, ex, secs, "answer", floor=self.timing.answer_floor())

    def _answer_pause(
        self, sc: Script, ex: Exercise, answer: str, item: Item | None, generative: bool, supported: bool = False
    ) -> None:
        """``supported``: the prompt just gave part of the answer (hint, cloze fragment)."""
        st = self.learner.items.get(item.id) if item else None
        after_failure = bool(st and st.extra_think_time)
        if after_failure and item:
            self.boosted.add(item.id)
        secs = self.timing.answer_pause(
            answer,
            self.tl,
            difficulty=item.difficulty if item else 3,
            successes=self._successes(item) if item else 0,
            generative=generative,
            supported=supported,
            after_failure=after_failure,
        )
        # the after-failure second is part of the floor too, so fitting the audio can't take it back
        floor = self.timing.answer_floor(supported) + (self.timing.failure_think_time if after_failure else 0.0)
        self._pause(sc, ex, secs, "answer", floor=floor)

    def _repeat_pause(self, sc: Script, ex: Exercise, text: str, extra: float = 0.0) -> None:
        self._pause(sc, ex, self.timing.repeat_pause(text, self.tl) + extra, "repeat", floor=self.timing.min_pause + extra)

    def _repeat_pause_spaced(self, sc: Script, ex: Exercise, text: str) -> None:
        """#302 review: after a model said word by word the learner repeats it at that pace, so the pause adds the gaps, (words − 1) × the gap."""
        self._repeat_pause(sc, ex, text, extra=max(0, len(text.split()) - 1) * self.timing.intro_word_gap)

    # ------------------------------------------------------------ bookends

    def opening(self, sc: Script, n: int, first_lesson: bool) -> Exercise:
        ex = sc.new_exercise("opening", None, [], "opening")
        self._narr(sc, ex, self.prompts.get("lesson_open", n=n))
        if first_lesson or n % 5 == 1:
            self._narr(sc, ex, self.prompts.get("lesson_intro"))
        self._gap(sc, ex)
        return ex

    def goal_text(self, level) -> str:
        """A theme level's goal in the learner's language (``goal_ja`` for a Japanese learner, else ``goal``): what ``theme_goal`` says and plan.json keeps."""
        return level.goal_ja if self.cur.known_lang == "ja" and level.goal_ja else level.goal

    def theme_goal(self, sc: Script, level) -> Exercise:
        """#327: the lesson's goal, said once right after the opening: what the exchange the lesson builds to does, from the played level's
        ``goal`` in the learner's language («This is what we learn today. Ask where a place is, and understand the way.»). The learner hears at the start what
        they will be able to do by the end; the exchange, the new lines and the closing are what make it true."""
        ex = sc.new_exercise("opening", None, [], "lesson goal")
        self._say_goal(sc, ex, self.prompts.get("lesson_goal", goal=self.goal_text(level)))
        self._gap(sc, ex)
        return ex

    def _say_goal(self, sc: Script, ex: Exercise, text: str, lead_key: str = "lesson_goal_lead", body_key: str | None = None) -> None:
        """The goal sentence by sentence, a beat between them, as a note's prose is (#259; lesson 48: a goal of several sentences in one breath was
        hard to follow). The lead, «This is what we learn today.», is a sentence of its own (``_SENTENCE_BREAK``); the Japanese goal breaks at «。».
        #429 step 18: the lead is said as «Þetta lærum við í dag.» once the learner met it in an earlier lesson (the goal comes before the day's new
        instruction is taught; #429 step 31: a sentence, not a heading), the goal itself in their language, as a cue's frame is. ``lead_key``: the
        lead said so, «This is what we learn today.» or the form work's «This is what we practise today.»
        («Þetta æfum við í dag.», #429 steps 20 and 34). ``body_key``: what follows the lead, said so once met, as the lead is («A sentence you know, about
        someone else.» as «Setning sem þú kannt, um einhvern annan.», #429 step 24)."""
        body = self.prompts.get(body_key) if body_key else ""
        body_item = self.command_item(body_key) if body_key else None
        said_body = bool(body_item is not None and self.learner.has_met(body_item.id) and text.endswith(body) and text[:-len(body)].strip())
        if said_body:
            text = text[:-len(body)].strip()
        lead = self.prompts.get(lead_key)
        item = self.command_item(lead_key)
        if item is not None and self.learner.has_met(item.id) and text.startswith(lead) and (said_body or text[len(lead):].strip()):
            self._instruct(sc, ex, lead_key)
            if self.command_support(item):
                self._beat(sc, ex)
            text = text[len(lead):].strip()
        for k, sentence in enumerate(s.strip() for s in _SENTENCE_BREAK.split(text) if s.strip()):
            if k:
                self._beat(sc, ex)
            self._narr(sc, ex, sentence)
        if said_body:
            if text:
                self._beat(sc, ex)
            self._instruct(sc, ex, body_key)

    def goal_heard(self, sc: Script, ex: Exercise, you: list, heard: set[int]) -> str:
        """#327: the goal said after the opening names the whole exchange, but the learner's turns ``heard`` (indices into ``you``) are only heard in its
        last play (an item of theirs is not taught yet: lesson 42, «Say you can't tomorrow …», whose «Ég get ekki á morgun.» waits for «á morgun» to be
        learned). Once the lesson is built and the plays are known, the goal is said again from the turns' authored aims: the lines the learner says, then
        the ones to listen to («This is what we learn today. Say you'll come this evening and say see you this evening. Listen for how to say you can't
        tomorrow.»). Returns the goal as said, without its lead, for ``plan.json`` ``theme.goal``."""
        ja = self.cur.known_lang.split("-")[0].lower() == "ja"
        aim = lambda t: (t.aim_ja if ja and t.aim_ja else t.aim) or (t.cue_ja if ja and t.cue_ja else t.cue).rstrip(".。")  # the curriculum's turns all have aims (``load_themes``)
        said = [aim(t) for k, t in enumerate(you) if k not in heard]
        listen = [aim(t) for k, t in enumerate(you) if k in heard]
        heard_text = "」「".join(listen) if ja else self._join_aims(listen)
        if said:
            said_text = "。".join(said) if ja else self._join_aims(said)
            goal = self.prompts.get("lesson_goal_parts", said=said_text if ja else said_text[:1].upper() + said_text[1:], listen=heard_text)
        else:
            goal = self.prompts.get("lesson_goal_listen_only", listen=heard_text)
        # the goal said again in place: its sentences and beats replace the ones ``theme_goal`` said, before the exercise's closing gap
        own = [k for k, g in enumerate(sc.segments) if g.exercise == ex.index]
        start = len(sc.segments)
        self._say_goal(sc, ex, self.prompts.get("lesson_goal", goal=goal))
        said = sc.segments[start:]
        del sc.segments[start:]
        sc.segments[own[0]:own[-1]] = said
        return goal

    @staticmethod
    def _join_aims(aims: list[str]) -> str:
        """«A», «A and B», «A, B and C» (an aim may hold a comma of its own: «say sorry, you're late»)."""
        return aims[0] if len(aims) == 1 else f"{', '.join(aims[:-1])} and {aims[-1]}"

    def final_block_announce(self, sc: Script) -> Exercise:
        """The closing's announcement: «Finally, we go over the new material.», said as «Að lokum förum við yfir nýja efnið.» once taught (#429 step 18)."""
        ex = sc.new_exercise("closing", None, [], "final review")
        self._instruct(sc, ex, "final_block")
        if sc.segments[-1].type == "pause":  # the phrase alone ends on a beat, and the gap follows it anyway
            sc.segments.pop()
        self._gap(sc, ex)
        return ex

    def final_block_some(self, sc: Script, ex: Exercise) -> None:
        """The announcement says «some of the new material» once the closing is built and leaves some of today's new items out (lesson 35:
        all of it announced, then three of six). Its line in the learner's language says it; «Að lokum förum við yfir nýja efnið.» claims no «all»
        and stays, alone when no English follows it."""
        seg = next((s for s in sc.segments if s.exercise == ex.index and s.type == "narrate"), None)
        if seg is None:
            return
        seg.text = self.prompts.get("final_block_some")
        seg.duration = self.timing.speech_estimate(seg.text, self.kl)

    def closing(self, sc: Script, n: int) -> Exercise:
        ex = sc.new_exercise("closing", None, [], "closing")
        self._narr(sc, ex, self.prompts.get("lesson_close", n=n))
        return ex

    # ---------------------------------------------------------------- intro

    def embed(self, sc: Script, item: Item, source: Item) -> Exercise | None:
        """Introduce a vocab part inside an easy sentence instead of on its own (#149, lesson 13
        feedback: parts of phrases the learner can already say kept coming back as single
        words), as taken out of what they know: «You know this.» ``source`` («Þú kannt þetta.» once taught, #429 step 33), «This word is in
        it:» the part, «In another sentence. Listen, then repeat.» («Í annarri setningu.» «Hlustaðu.» once taught, #429 step 37), the sentence, what it means,
        the sentence again and a pause to repeat it. Nothing is recorded for the part: the next
        review asks the sentence, and what the learner says decides whether it counts as learned
        (``LearnerState.report``). None when no known pattern takes the part in a sentence other than ``source``
        itself: the caller introduces it the usual way. «Another sentence» is never the one just said (lesson 34: «Á þetta
        hótel, takk.» is a sentence of «{dest}, takk.», and the pattern with «á þetta hótel» made it again)."""
        own = {_norm_utterance(t) for t in (source.target, source.target_m) if t} - self.heard
        self.heard |= own
        try:
            gen = self.generate_with(item, avoid_heard=True)
        finally:
            self.heard -= own
        if gen is None:
            return None
        self.used_combos.add(gen.key)
        gender, target = self._filled(gen.construction, gen.fills)
        voice = VOICE_OF[gender or "f"]
        ex = sc.new_exercise("embed", "embed", [item.id], f"embed: {target}")
        self._instruct(sc, ex, "embed_known", frame=True)  # #429 step 33: «Þú kannt þetta.» once taught
        self._speak(sc, ex, source.target, speaker=voice)
        self._beat(sc, ex)
        self._instruct(sc, ex, "embed_part", frame=True)  # #429 step 8: «Þetta orð er í setningunni:» once taught
        self._speak(sc, ex, item.target, speaker=voice)
        self._beat(sc, ex)
        self._lead_instruct(sc, ex, "embed_sentence", "listen", frame=True, gender=gender)
        self._speak(sc, ex, target, speaker=voice, role="embed_sentence")
        self._beat(sc, ex)
        sc.add(Segment("narrate", "instructor", self.prompts.get("embed_meaning", meaning=self._m(gen.meaning)), self.kl, 1.0,
                       self.timing.speech_estimate(gen.meaning, self.kl), "embed_meaning", ex.index))
        self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, target, speaker=voice)
        self._repeat_pause(sc, ex, target)
        self.heard.add(_norm_utterance(target))
        self._gap(sc, ex)
        return ex

    def pattern_instance(self, sc: Script, item: Item, pattern: Item, fills: dict[str, Item], form: str | None = None) -> Exercise:
        """A fixed phrase that is an instance of a pattern the learner knows, with fillers they know (#192), presented
        once as a sentence of that pattern, not introduced on its own: «A sentence from a pattern you know. Listen, then
        repeat.», the sentence, what it means, the sentence again and a pause to repeat it. No ladder and no closing
        recall. It writes the same ``embed_sentence`` / ``embed_meaning`` segments as ``embed``, so the next-day question
        asks the phrase in its own form, and what the learner says decides whether it counts as learned
        (``LearnerState.report``). Nothing is recorded for the phrase here; the caller credits the pattern and its fillers. A phrase that is a ``form``
        of the pattern (#280) is framed as that form («You know this one. As a question:»)."""
        gender, made = self._filled(pattern, fills, form=form)
        target = item.target if made.strip().casefold() == item.target.strip().casefold() else made
        voice = VOICE_OF[gender or "f"]
        ex = sc.new_exercise("embed", "embed", [item.id], f"pattern: {target}")
        if form:
            # the plain sentence first, so «this one» points at something: «You know this one: Þetta er hættulegt. As a question:» (#280 review)
            self._frame(sc, ex, self._as(gender, self.prompts.get("instance_form_known")))
            self._speak(sc, ex, self._filled(pattern, fills)[1], speaker=voice)
            self._beat(sc, ex)
        self._lead_instruct(sc, ex, f"instance_form_{form}" if form else "instance_sentence", "listen", frame=True, gender=gender)
        self._speak(sc, ex, target, speaker=voice, role="embed_sentence")
        self._beat(sc, ex)
        sc.add(Segment("narrate", "instructor", self.prompts.get("embed_meaning", meaning=self._m(item.spoken_meaning)), self.kl, 1.0,
                       self.timing.speech_estimate(item.spoken_meaning, self.kl), "embed_meaning", ex.index))
        self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, target, speaker=voice)
        self._repeat_pause(sc, ex, target)
        self.heard.add(_norm_utterance(target))
        self._gap(sc, ex)
        return ex

    def intro_catchable(self, item: Item) -> bool:
        """Whether a catch (#339) may take the place of ``intro`` for ``item``: the plain «A new word» introduction and, by the owner's decision
        (2026-10-15), the one inside the word's whole («Ég elska súpu. (súpu)»); not a construction or a transform, nor a form of a word already met,
        which is introduced as that form."""
        if item.kind in ("construction", "transform"):
            return False
        base = self.cur.by_id.get(item.variant_of) if item.variant_of else None
        return not (base is not None and not item.target_m and (self.learner.has_met(base.id) or base.id in self.in_lesson))

    def intro_whole(self, item: Item) -> dict | None:
        """The sentence ``intro`` would teach ``item`` in, as ``wholes_taught`` keeps it (``{through, answer, meaning}``): its home sentence (``whole_home``),
        else the phrase of this lesson that holds it, else a modelled whole. A catch that takes the place of that introduction (#339) keeps it, so the
        word's later practice and its next-day question still ask the sentence, not the bare word (review of #350: «Hvað kostar salat?»). None for a plain
        introduction."""
        if (home := self.whole_home(item)) is not None:
            construction, fills = home
            return {"through": construction.id, "answer": self._filled(construction, fills)[1], "meaning": self.cur.resolve_slots(construction, fills)[1],
                    "fills": whole_meaning.record(construction, fills)}
        if (phrase := self.phrase_home(item)) is not None:
            return {k: v for k, v in self.whole_of(phrase).items() if k in ("through", "answer", "meaning")}
        if item.id in self.modeled_wholes and item.id not in self.wholes_taught:
            return {k: self.modeled_wholes[item.id][k] for k in ("through", "answer", "meaning")}
        return None

    def intro(self, sc: Script, item: Item, worked_fills: dict[str, Item] | None = None) -> Exercise:
        """``worked_fills`` (constructions only): the fill the worked example must use for a slot, a part that is new today and is taken out of the example next (#262)."""
        if item.kind == "construction":
            return self._intro_construction(sc, item, worked_fills)
        if item.kind == "transform":
            return self._intro_transform(sc, item)
        if item.command:
            return self._intro_command(sc, item)
        if item.id in self.from_known:
            return self._intro_from_known(sc, item)
        base = self.cur.by_id.get(item.variant_of) if item.variant_of else None
        if base is not None and not item.target_m and (self.learner.has_met(base.id) or base.id in self.in_lesson):
            if item.noun:
                # #270: a known noun's other form is taught in the frame that asks it, named against the form the learner has and why it changes
                # (lesson 36 on the lesson-30 replay: «bankanum» was said and asked alone, «To the bank.», 8 minutes before «Ég er að leita að bankanum.»)
                if item.id in self.modeled_wholes and item.id not in self.wholes_taught:
                    return self._intro_out_of(sc, item, self.modeled_wholes[item.id])
                if (home := self.whole_home(item)) is not None:
                    return self._intro_in_whole(sc, item, *home)
            return self._intro_variant(sc, item, base)
        if self._from_worked_example(item):
            # #262: the pattern of this lesson whose worked example was made of the part came first (``Planner.frame_first``): the part is taken out of
            # that sentence, not put into a second frame with the same form
            return self._intro_out_of(sc, item, self.modeled_wholes[item.id])
        if (home := self.whole_home(item)) is not None:
            return self._intro_in_whole(sc, item, *home)
        if (phrase := self.phrase_home(item)) is not None:
            return self._intro_in_phrase(sc, item, phrase)
        if item.id in self.modeled_wholes and item.id not in self.wholes_taught:
            return self._intro_out_of(sc, item, self.modeled_wholes[item.id])
        ex = sc.new_exercise("intro", "intro", [item.id], f"new: {item.target}")
        self.said[_norm_utterance(item.target)] += 1  # the introduction counts once, however often it models the line
        self._narr(sc, ex, self.prompts.get("intro_new", meaning=self._m(item.spoken_meaning)))
        self._beat(sc, ex)
        self._speak(sc, ex, item.target)
        self._beat(sc, ex)
        if item.literal:
            self._narr(sc, ex, self.prompts.get("literal_intro", literal=item.literal))  # #627: its own words, once, before it is repeated
            self._beat(sc, ex)
        plain = item.id in self.plain
        chunks = item.backward_chunks() if item.is_hard() and not plain else []
        if len(chunks) > 1:
            self._lead_instruct(sc, ex, "build_up", "repeat")
            for chunk in chunks:
                # slow, with a beat after the learner's repetition to separate the chunks
                self._slow_line(sc, ex, chunk)
                self._repeat_pause_spaced(sc, ex, chunk)
                self._beat(sc, ex)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, item.target)
            self._repeat_pause(sc, ex, item.target)
        elif item.is_hard():
            # a long single word: never a guessed split and never a stretched sound (#302): once more at natural speed
            self._instruct(sc, ex, "repeat")
            self._speak(sc, ex, item.target)
            self._repeat_pause(sc, ex, item.target)
        else:
            self._instruct(sc, ex, "repeat")
            self._speak(sc, ex, item.target)
            self._repeat_pause(sc, ex, item.target)
            if item.difficulty >= 2 and item.word_count >= 2 and not plain:
                self._instruct(sc, ex, "slowly")
                self._slow_line(sc, ex, item.target)
                self._repeat_pause_spaced(sc, ex, item.target)
                self._instruct(sc, ex, "natural")
                self._speak(sc, ex, item.target)
                self._repeat_pause(sc, ex, item.target)
        if (not item.is_hard() or item.syllables) and not plain:
            self._slow_model_after_hard(sc, ex, item)
        if item.kind == "phrase" or item.word_syllables:
            self.phrase_word_models(sc, ex, item)  # #337: the hard words a phrase (or a vocab item of two words or more) names itself, after its word-by-word model
        if item.target_m:
            # the words follow the speaker's gender: a man's form too, in the man's voice
            self._narr(sc, ex, self.prompts.get("man_says"))
            self._speak(sc, ex, item.target_m, speaker=VOICE_OF["m"])
            self._repeat_pause(sc, ex, item.target_m)
        if item.form_base:
            self._word_form(sc, ex, item)  # #439 step 3: before the first retrieval, the word whose form is not its basic one
        # end the introduction with a first real retrieval
        gender = self.speaker_gender(item)
        target = self._gendered(item, gender)
        self._narr(sc, ex, self._as(gender, self._meaning_prompt(item.spoken_meaning)))
        self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def _known_words(self) -> set[str]:
        """The words of the items the learner has met or that were introduced in this lesson."""
        words: set[str] = set()
        for it in self.cur.items:
            if self.learner.has_met(it.id) or it.id in self.in_lesson:
                words.update(w.lower() for t in re.split(r"\{[^}]*\}", it.target) for w in WORD.findall(t))
        return words

    def _from_worked_example(self, item: Item) -> bool:
        """Whether a pattern introduced in this lesson modelled ``item`` in its worked example (#262), and the part is not taught yet."""
        m = self.modeled_wholes.get(item.id)
        through = self.cur.by_id.get(m["through"]) if m else None
        return through is not None and through.kind == "construction" and through.id in self.in_lesson and item.id not in self.wholes_taught

    def whole_home(self, item: Item) -> tuple[Item, dict[str, Item]] | None:
        """The target expression a new part is introduced inside (#239, #262; concept 1, §9 "Parts against utterances"): a construction whose slot takes the
        part, filled with the part («Takk fyrir hjálpina.» for «hjálpina», «Ég ætla að fá köku.» for «köku», «Þetta er hraun.» for «hraun»). The other
        slots are filled from what the learner has (the authored fills when they are available), at most one word of the frame is one they have never
        met, and the sentence is one they have not heard whole. A construction whose authored example or situation names the part comes first, then one
        the learner knows, then the easiest. A pattern that is not introduced yet may be the frame: the sentence is taught whole and the pattern comes
        later as the pattern of a sentence the learner knows. None when the part has no such home: a phrase that holds it is tried next (the planner),
        else it is introduced as before. A form of a known noun («bankanum» of «bankinn», #270) has a home like any part: the frame that asks the form;
        a near form that is no noun («tvær» for «tveir») has none and keeps ``_intro_variant``."""
        if item.kind != "vocab" or (item.variant_of and not item.noun) or item.target_m:
            return None
        known = self._known_words()
        options = []
        for c in self.cur.items:
            if c.kind != "construction" or not c.slots:
                continue
            fills = wholes.fill_slots(self.cur, c, item, self._available)
            if fills is None:
                continue
            frame = {w.lower() for t in re.split(r"\{[^}]*\}", c.target) for w in WORD.findall(t)}
            if not self._usual_fills(c, fills):
                continue  # the trust check: a home whose sentence has a pair of words no Icelandic text has is not one
            if len(frame - known) <= 1 and self.is_new_utterance(self._filled(c, fills)[1]):
                named = item.id in {**c.example, **c.situation_fill}.values()
                options.append(((0 if named else 1, 0 if self._available(c.id) else 1, c.difficulty, c.order), c, fills))
        return min(options, key=lambda o: o[0])[1:] if options else None

    def phrase_home(self, item: Item) -> Item | None:
        """The phrase taught earlier in this lesson that holds a new part's words, the shortest (#262): the part is taken out of it, not given alone."""
        if item.kind != "vocab" or (item.variant_of and not item.noun) or item.target_m:
            return None
        words = wholes.words(item.target)
        found = []
        for ph in self.cur.items:
            if ph.kind != "phrase" or ph.target_m or ph.id not in self.in_lesson or ph.id == item.id:
                continue
            ww = wholes.words(ph.target)
            if wholes.holds(ww, words, longer=True):
                found.append((len(ww), ph.order, ph))
        return min(found, key=lambda t: t[:2])[2] if found else None

    def whole_of(self, line: Item) -> dict:
        """``{through, answer, meaning, gender}`` for a line a part is taken out of (``_intro_out_of``), as the learner hears it."""
        gender = self.speaker_gender(line)
        return {"through": line.id, "answer": self._gendered(line, gender), "meaning": line.spoken_meaning, "gender": gender}

    def _intro_in_phrase(self, sc: Script, item: Item, phrase: Item) -> Exercise:
        """A new part taken out of a phrase introduced a moment ago in this lesson (#262: «matinn» after «Takk fyrir matinn.»)."""
        return self._intro_out_of(sc, item, self.whole_of(phrase))

    def _intro_out_of(self, sc: Script, item: Item, whole: dict) -> Exercise:
        """A new part taken out of a sentence the learner has just heard in this lesson: «You know this.» the sentence, «This word is in the sentence:» the part, the part
        repeated, and a retrieval of the sentence from its meaning, so the next day's question asks the sentence. ``whole`` is ``{through, answer, meaning,
        gender}``: a phrase taught earlier, the worked example of a pattern that was given with this part, or a line the learner knows that no known pattern
        can rebuild with the part (#262)."""
        target, gender = whole["answer"], whole.get("gender")
        voice = VOICE_OF[gender or "f"]
        parts = [item, *self.joint_parts.get(item.id, [])]  # #280: the other new parts of the same line, taken out in the same exercise
        for part in parts:
            self.wholes_taught[part.id] = {k: whole[k] for k in ("through", "answer", "meaning", "fills") if k in whole}
        ex = sc.new_exercise("intro", "intro", [item.id], f"new: {target} ({item.target})")
        ex.item_ids.extend(p.id for p in parts[1:])
        self.said[_norm_utterance(item.target)] += 1
        self._instruct(sc, ex, "embed_known", frame=True)  # #429 step 33: «Þú kannt þetta.» once taught
        self._speak(sc, ex, target, speaker=voice)
        self._beat(sc, ex)
        for n, part in enumerate(parts):
            if n == 0:
                self._instruct(sc, ex, "embed_part", frame=True)  # #429 step 8: «Þetta orð er í setningunni:» once taught
            else:
                self._frame(sc, ex, self.prompts.get("embed_part_also"))
            self._speak(sc, ex, part.target, speaker=voice)
            self._beat(sc, ex)
            self._instruct(sc, ex, "repeat")
            self._speak(sc, ex, part.target, speaker=voice)
            self._repeat_pause(sc, ex, part.target)
            if part.id not in self.plain:
                self._slow_model(sc, ex, part, voice)
            if part.word_syllables:
                self.phrase_word_models(sc, ex, part, voice)  # #439 step 4: the hard words a part of two words or more names («fyrramálið»)
            self._form_contrast(sc, ex, part, voice, self.cur.by_id.get(whole["through"]))  # #270: in every path that introduces a form
        self._narr(sc, ex, self._as(gender, self._meaning_prompt(whole["meaning"])))
        self._answer_pause(sc, ex, target, self.cur.by_id[whole["through"]], generative=False)
        self._answer(sc, ex, target, speaker=voice)
        self._gap(sc, ex)
        return ex

    def _slow_model(self, sc: Script, ex: Exercise, item: Item, voice: str | None = None) -> None:
        """A hard-to-say word (``sounds.hard_sounds``) is heard slowed once at its introduction (#212, H13): cut into its authored syllables, each said slowly and repeated,
        then at natural speed; without authored syllables the whole word slowly. The speed is the pronunciation rate, not stretched sounds in the word's middle."""
        if not hard_sounds(item):
            return
        if item.syllables:
            self._lead_instruct(sc, ex, "split_slowly", "repeat")
            for piece in item.syllables:
                self._speak(sc, ex, piece, speaker=voice or "native_a", rate=self.timing.slow_rate)
                self._repeat_pause(sc, ex, piece)  # one pause between pieces is enough
        else:
            if len(item.target.split()) > 1:
                self._instruct(sc, ex, "slowly")
            else:
                self._instruct(sc, ex, "repeat")
            self._slow_line(sc, ex, item.target, speaker=voice or "native_a")
            self._repeat_pause_spaced(sc, ex, item.target)
            if len(item.target.split()) < 2:
                return  # a single word with no authored split is said once more, not stretched (#302)
        self._instruct(sc, ex, "natural")
        self._speak(sc, ex, item.target, speaker=voice or "native_a")
        self._repeat_pause(sc, ex, item.target)

    def _word_model(self, sc: Script, ex: Exercise, word: str, syllables: list[str] | None, voice: str | None = None, split_cue: str | None = None) -> None:
        """#337: one hard word of a phrase, said once: cut into its authored syllables, each said slowly and repeated, then at natural speed; without authored
        syllables the word once more at natural speed (never stretched, #302). ``split_cue``, a phrasing key, replaces «Slowly, in parts.» before the pieces."""
        if syllables:
            self._lead_instruct(sc, ex, split_cue or "split_slowly", "repeat")
            for piece in syllables:
                self._speak(sc, ex, piece, speaker=voice or "native_a", rate=self.timing.slow_rate)
                self._repeat_pause(sc, ex, piece)
            self._instruct(sc, ex, "natural")
        else:
            self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, word, speaker=voice or "native_a")
        self._repeat_pause(sc, ex, word)

    def phrase_word_models(self, sc: Script, ex: Exercise, item: Item, voice: str | None = None, reported: bool = False) -> int:
        """The slow, split model of a phrase's hard words (#337): at its introduction (the words it names itself), and, with ``reported``, in the practice of a phrase
        the learner reported hard. Returns how many words were modelled."""
        words = hard_words_of(item, reported=reported)
        for word, syllables in words:
            self._beat(sc, ex)
            self._word_model(sc, ex, word, syllables, voice)
        return len(words)

    def hearing_line(self, item: Item) -> tuple[str, str, str | None] | None:
        """``(sentence, meaning, gender)`` of the sentence the learner reported hard, when it names no hard word of its own (lesson 27: «Við erum fjögur.», «Ég
        nenni ekki að sofa.» were hard to *hear*): a phrase or a word of two or more words is itself; a pattern is its worked example, its meaning filled the same
        way (#423: the cue gives the meaning of the very sentence modelled). ``gender``: the form the model's voice says, for «As a woman:». None for a single
        word, which keeps its word model."""
        if item.kind == "construction" and item.slots:
            # the sentence it was introduced with, in words the learner has, in the form the model's voice says (native_a): resolved for that voice, so
            # asking whether there is a model moves no gender turn and «Ég er glaður.» is never said in the woman's voice (review of #351)
            fills = self.worked_example_fills(item)
            if fills is None:
                return None  # no sentence of it the trust check allows
            gender, sentence = self._filled(item, fills, voice="native_a")
            return sentence, self.cur.resolve_slots(item, fills, gender)[1], gender
        if item.kind in ("phrase", "vocab") and item.word_count >= 2:
            return item.target, item.spoken_meaning, self.speaker_gender(item, "native_a")
        return None

    def hearing_sentence(self, item: Item) -> str | None:
        """The sentence of ``hearing_line``, or None."""
        line = self.hearing_line(item)
        return line[0] if line else None

    def slow_model_possible(self, item: Item) -> bool:
        """Whether ``slow_word_exercise`` has something to play for ``item``."""
        return bool(hard_words_of(item) or self.hearing_sentence(item) or hard_words_of(item, reported=True))

    def slow_model_plays_line(self, item: Item, whole: dict | None = None) -> bool:
        """Whether ``slow_word_exercise`` plays what ``hear_support_exercise`` would: the line heard at natural speed, word by word and at natural speed
        again (a sentence tried again, or a part in its sentence). A model of hard words in pieces does not: it gives the word, not the line by ear."""
        if whole is not None and item.kind == "vocab" and item.word_count >= 2 and not hard_words_of(item):
            return True
        return not hard_words_of(item) and self.hearing_line(item) is not None

    def slow_word_exercise(self, sc: Script, item: Item, whole: dict | None = None) -> Exercise | None:
        """An item the learner reported hard (#337): before its next practice, said slowly once. The words it names hard itself (authored syllables) are cut into
        pieces; else a sentence is tried again from its meaning («Let's try to say this sentence in Icelandic again: There are four of us.», an answer pause, the
        model; #423), then repeated word by word and at natural speed (a hard-to-hear «Við erum» is not one word a spelling rule can pick: lesson 27 picked
        «fjögur»); else a single word is said slowly by itself, split when authored and else once more at natural speed (#457: a request is never dropped).
        A word or phrase with hard words is tried from its meaning first too (lesson 44): «Do you remember how to say this? An umbrella.», an answer pause,
        the model, then the word models, the first split announced «Let's break down the pronunciation. Repeat each part.».
        A part of two words or more with the sentence it is asked in (``whole``, the planner's ``part_whole``) is tried as that sentence (lesson 46 as
        generated: «Let's try to say this sentence … Across the street.» asked «hinum megin við götuna» alone), then «These words are in the sentence:» the part,
        built up from its end when it has ``PART_BUILD_UP_WORDS`` words or more, else word by word, and at natural speed.
        None when nothing qualifies."""
        if whole is not None and item.kind == "vocab" and item.word_count >= 2 and not hard_words_of(item):
            return self._slow_part_in_whole(sc, item, whole)
        words = hard_words_of(item)
        line = None if words else self.hearing_line(item)
        sentence = line[0] if line else None
        if not words and sentence is None:
            words = hard_words_of(item, reported=True)
        if not words and sentence is None:
            return None
        ex = sc.new_exercise("model", "slow", [item.id], f"slow: {sentence or item.target}")
        if sentence is not None:
            _, meaning, gender = line
            cue = self.prompts.get("slow_hear_intro", meaning=self._m(meaning), language=self.prompts.language_name(self.tl))
            self._narr(sc, ex, self._as(gender, cue))
            self._answer_pause(sc, ex, sentence, item, generative=False)
            self._answer(sc, ex, sentence, speaker="native_a")
            self._beat(sc, ex)
            self._instruct(sc, ex, "slowly")
            self._slow_line(sc, ex, sentence)
            self._repeat_pause_spaced(sc, ex, sentence)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, sentence, speaker="native_a")
            self._repeat_pause(sc, ex, sentence)
            self._gap(sc, ex)
            return ex
        # lesson 44: «This word is hard to say.» and the pieces at once asked nothing; the owner's flow tries the item from its meaning first, as the
        # sentence above does: «Do you remember how to say this? An umbrella.», an answer pause, the model as the answer, then «Let's break down the
        # pronunciation.» and the pieces
        cue = self.prompts.get("slow_word_recall", meaning=self._m(item.spoken_meaning))
        self._narr(sc, ex, self._as(self.speaker_gender(item, "native_a"), cue))
        self._answer_pause(sc, ex, item.target, item, generative=False)
        self._answer(sc, ex, item.target, speaker="native_a")
        for n, (word, syllables) in enumerate(words):
            self._beat(sc, ex)
            # the first split is announced as the breakdown, in place of «Slowly, in parts.»; a word with no authored split is said once more (#302)
            self._word_model(sc, ex, word, syllables, split_cue=None if n else "slow_word_break_down")
        self._gap(sc, ex)
        return ex

    def _slow_part_in_whole(self, sc: Script, item: Item, whole: dict) -> Exercise:
        """``slow_word_exercise`` for a part with its sentence: the sentence tried again from its meaning, then the part built up from its end."""
        sentence = whole["answer"]
        gender = answer_gender(sentence, item)
        voice = VOICE_OF[gender or "f"]
        ex = sc.new_exercise("model", "slow", [item.id], f"slow: {sentence} ({item.target})")
        if whole.get("meaning"):  # the sentence as it was taught: «Let's try to say this sentence … again: It's across the street.»
            self._narr(sc, ex, self._as(gender, self.prompts.get("slow_hear_intro", meaning=self._m(whole["meaning"]), language=self.prompts.language_name(self.tl))))
        else:  # a sentence the learner has that holds it (``review_wholes.whole_for``): its own cue, the speaker's form named
            self._narr(sc, ex, whole["prompt"])
        self._answer_pause(sc, ex, sentence, item, generative=False)
        self._answer(sc, ex, sentence, speaker=voice)
        self._beat(sc, ex)
        self._instruct(sc, ex, "embed_part_words", frame=True)  # #429 step 8: «Þessi orð eru í setningunni:» once taught
        self._speak(sc, ex, item.target, speaker=voice)
        self._beat(sc, ex)
        if item.word_count >= PART_BUILD_UP_WORDS:
            self._lead_instruct(sc, ex, "build_up", "repeat")
            for chunk in item.backward_chunks():
                self._slow_line(sc, ex, chunk, speaker=voice)
                self._repeat_pause_spaced(sc, ex, chunk)
                self._beat(sc, ex)
        else:
            self._instruct(sc, ex, "slowly")
            self._slow_line(sc, ex, item.target, speaker=voice)
            self._repeat_pause_spaced(sc, ex, item.target)
        self._instruct(sc, ex, "natural")
        self._speak(sc, ex, sentence, speaker=voice)
        self._repeat_pause(sc, ex, sentence)
        self._gap(sc, ex)
        return ex

    def hear_support_exercise(self, sc: Script, item: Item, sentence: str | None) -> Exercise:
        """An item the learner reported hard to *hear* (#444): listening, not a pronunciation model. A line of two or more words (``hearing_line``) is heard,
        its meaning given, then heard word by word and again at natural speed. A single word is heard alone with its meaning, then found in ``sentence`` (a
        sentence the learner has that holds it): the learner says the word they heard, and the sentence is played once more. Without a sentence the word is
        heard once more. The learner speaks only the word they picked out."""
        line = self.hearing_line(item)
        ex = sc.new_exercise("model", "hear", [item.id], f"hear: {line[0] if line else item.target}")
        if line is not None:
            text, meaning, _ = line
            self._frame(sc, ex, self.prompts.get("hear_support_sentence"))
            self._speak(sc, ex, text, speaker="native_a")
            self._narr(sc, ex, self._m(meaning))
            self._beat(sc, ex)
            self._instruct(sc, ex, "slowly")
            self._slow_line(sc, ex, text)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, text, speaker="native_a")
            self._gap(sc, ex)
            return ex
        self._frame(sc, ex, self.prompts.get("hear_support_word"))
        self._speak(sc, ex, item.target, speaker="native_a")
        self._narr(sc, ex, self._m(item.spoken_meaning))
        self._beat(sc, ex)
        if sentence:
            self._frame(sc, ex, self.prompts.get("hear_support_find"))
            self._speak(sc, ex, sentence, speaker="native_a")
            self._answer_pause(sc, ex, item.target, item, generative=False)
            self._answer(sc, ex, item.target, speaker="native_a")
            self._beat(sc, ex)
            self._frame(sc, ex, self.prompts.get("hear_support_again"))
            self._speak(sc, ex, sentence, speaker="native_a")
        else:
            self._frame(sc, ex, self.prompts.get("once_more"))
            self._speak(sc, ex, item.target, speaker="native_a")
        self._gap(sc, ex)
        return ex

    def number_choice(self, sc: Script, lines: list) -> Exercise:
        """#439 step 1b (the owner after lesson 49: the forms of 1–4 lack practice to use them right): one number in sentences the learner knows, a
        noun of another gender in each («Tvo miða, takk.», «Ég á tvö börn.»). Each is heard with the word that decides its form («With «miða»:
        «tvo».», no grammatical term, #571), then each is asked again from its meaning, in another order, so the form is said as the choice its noun makes. ``lines``:
        ``numbers.ChoiceLine``."""
        ids = list(dict.fromkeys(i for line in lines for i in line.item_ids))
        ex = sc.new_exercise("model", "choice", ids, "choice: " + " / ".join(line.sentence for line in lines))
        self._instruct(sc, ex, "number_choice_intro", frame=True, role=FORM_OPENING)  # #429 step 26: «Ein tala, ólíkar myndir: …» once taught
        for line in lines:
            self._speak(sc, ex, line.sentence, speaker=VOICE_OF[line.voice or "f"])
            self._beat(sc, ex)
            # #571 (the owner's rule, 2026-11-16: no grammatical term): the reason is the word the number counts, «With «miða», «þrír» becomes
            # «þrjá».», as the noun choice and the contrasts say it (#552); a form that is not the nominative names the one it comes from
            if line.case != "nom":
                reason = self.prompts.get("number_choice_change", word=line.word.lower(), form=line.form.lower(), nominative=line.nominative)
                self._change_line(sc, ex, line.word.lower(), line.nominative, line.form.lower(), reason)
            else:
                reason = self.prompts.get("number_choice_form", word=line.word.lower(), form=line.form.lower())
                self._with_line(sc, ex, line.word.lower(), reason, form=line.form.lower())
            if not (sc.segments and sc.segments[-1].type == "pause"):
                self._beat(sc, ex)  # a breath before the next line; in English the lone «.» after «{form}» already gave one (``_speak_note_text``)
            self.heard.add(_norm_utterance(line.sentence))
        self._instruct(sc, ex, "number_choice_say")  # #429 step 6: «Segðu hverja setningu.» once taught
        order = lines[1:] + lines[:1]
        for n, line in enumerate(order):
            item = self.cur.by_id[line.item_ids[0]]
            self._narr(sc, ex, self._as(line.voice, self._meaning_prompt(line.meaning)))
            self._answer_pause(sc, ex, line.sentence, item, generative=False)
            self._answer(sc, ex, line.sentence, speaker=VOICE_OF[line.voice or "f"])
            if n < len(order) - 1:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def noun_choice(self, sc: Script, lines: list[tuple]) -> Exercise:
        """#528 step 2, the noun by its frame (the owner, 2026-11-12: «I want to feel a coach who makes me choose the right case»): one noun the
        learner has in two forms or more, each in the sentence it was taught in («Hvar er bankinn?», «Ég er að leita að bankanum.»). Each sentence is
        heard, then which form the noun takes there and its case («Here it is «bankanum», in the dative.»), with why when its frame says it
        (``form_reason``, once a lesson per frame); then each is asked again from its meaning, in another order, so the form is said as the choice
        its frame makes. ``lines``: ``(item, case, sentence, prompt, frame)``, as ``Planner.noun_choice_candidates`` gives them; ``prompt`` asks the
        sentence from its meaning, as the written review asks it (``review_wholes.whole_for``)."""
        ids = list(dict.fromkeys(i for it, *_, frame in lines for i in (it.id, *([frame.id] if frame is not None else []))))
        ex = sc.new_exercise("model", "noun_choice", ids, "noun choice: " + " / ".join(sentence for _, _, sentence, _, _ in lines))
        self._frame(sc, ex, self.prompts.get("noun_choice_intro"))
        for it, case, sentence, _, frame in lines:
            self._speak(sc, ex, sentence)
            self._beat(sc, ex)
            self._here_line(sc, ex, it.target)
            if not (sc.segments and sc.segments[-1].type == "pause"):
                self._beat(sc, ex)
            if frame is not None and frame.form_reason and frame.id not in self.form_reasons_said:
                self.form_reasons_said.add(frame.id)
                self._speak_note_text(sc, ex, frame.form_reason)
                if not (sc.segments and sc.segments[-1].type == "pause"):
                    self._beat(sc, ex)
            self.heard.add(_norm_utterance(sentence))
        self._instruct(sc, ex, "number_choice_say")  # #429 step 6: «Segðu hverja setningu.» once taught
        order = lines[1:] + lines[:1]
        for n, (it, _, sentence, prompt, _) in enumerate(order):
            self._narr(sc, ex, prompt)
            self._answer_pause(sc, ex, sentence, it, generative=False)
            self._answer(sc, ex, sentence)
            if n < len(order) - 1:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def contrast_choice(self, sc: Script, contrast, likes: list) -> Exercise:
        """#548 (lesson 58: «why the dative in «Fluginu er seinkað.»?»; the owner, 2026-11-16: «going there and being there change the form», no
        grammatical term, linked to what the learner knows): what changes the form (``Contrast.lead``), each sentence, and after it the sentence
        it is like when the learner knows it («Like «Ég er að leita að flugvellinum.».», «Eins og» and the sentence once taught: ``_like_line``); then each line asked by its meaning («Where are you
        going?» «Á flugvöllinn.»), in another order, so the form is chosen by what the question means. A form-work block, as the noun choice."""
        ex = sc.new_exercise("model", "noun_choice", list(contrast.requires), "contrast: " + " / ".join(ln.target for ln in contrast.lines))
        # lesson 62 («the explanation of the forms seemed to start abruptly»): the block opens with a line of its own, as the number, noun and
        # subject choices do («One number, different forms: …»), before what changes the form («After «þarf», the word changes.»)
        self._instruct(sc, ex, "contrast_intro", frame=True, role=FORM_OPENING)  # #429 step 26: «Eitt nafnorð, tvær myndir.» once taught
        self._after_line(sc, ex, contrast)
        self._beat(sc, ex)
        for ln, like in zip(contrast.lines, likes):
            self._speak(sc, ex, ln.target)
            self._beat(sc, ex)
            if like:
                self._like_line(sc, ex, like)
                if not (sc.segments and sc.segments[-1].type == "pause"):
                    self._beat(sc, ex)
            self.heard.add(_norm_utterance(ln.target))
        self._instruct(sc, ex, "contrast_answer")  # #429 step 17: «Svaraðu núna.» once taught
        order = contrast.lines[1:] + contrast.lines[:1]
        for n, ln in enumerate(order):
            self._narr(sc, ex, ln.ask)
            self._answer_pause(sc, ex, ln.answer, None, generative=False)
            self._answer(sc, ex, ln.answer)
            if n < len(order) - 1:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def subject_choice(self, sc: Script, item: Item, keys: list[str]) -> Exercise:
        """#528 step 1 (the owner, 2026-11-12: new material as numbers, colours and words is a memory game; «I want to feel a coach who makes me
        choose the right verb form»; four sentences in five of the course say «ég»). A sentence the learner says with «ég», said with two other
        subjects (``keys``): the «ég» sentence first, then each subject's with the verb's form named, the same form said so when it does not
        change («Hún fer»: «The verb stays «fer».»), then each asked from its meaning, in the other order. One voice throughout."""
        ex = sc.new_exercise("model", "subjects", [item.id], "subjects: " + " / ".join(item.subjects[k] for k in keys))
        self._instruct(sc, ex, "subjects_intro", frame=True, role=FORM_OPENING)  # #429 step 27: «Ein sögn, aðrir gerendur: …» once taught
        self._speak(sc, ex, item.subjects_base)
        self._beat(sc, ex)
        own = item.subject_verbs["i"]
        for k in keys:
            self._with_line(sc, ex, SUBJECTS[k], self.prompts.get(f"subject_{k}"))
            self._beat(sc, ex)
            self._speak(sc, ex, item.subjects[k])
            self._beat(sc, ex)
            same = item.subject_verbs[k].lower() == own.lower()
            self._verb_line(sc, ex, item.subject_verbs[k], same)
            if not (sc.segments and sc.segments[-1].type == "pause"):
                self._beat(sc, ex)
            self.heard.add(_norm_utterance(item.subjects[k]))
        self._instruct(sc, ex, "number_choice_say")  # #429 step 6: «Segðu hverja setningu.» once taught
        for n, k in enumerate(reversed(keys)):
            self._narr(sc, ex, self._meaning_prompt(item.subjects_meaning[k]))
            self._answer_pause(sc, ex, item.subjects[k], item, generative=False)
            self._answer(sc, ex, item.subjects[k])
            if n == 0:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def _verb_line(self, sc: Script, ex: Exercise, form: str, same: bool) -> None:
        """The verb's form a subject choice names: «The verb is «förum».», said «Sögnin er:» and the form once taught (#429 step 27), with the
        English line after it while ``command_support`` holds; the same form kept («The verb stays «fer».») is said in the learner's language."""
        line = self.prompts.get("subject_verb_same" if same else "subject_verb", form=form)
        item = None if same else self.command_item("subject_verb")
        if item is None:
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        if self.command_support(item):
            self._speak_note_text(sc, ex, line)
        else:
            self._speak(sc, ex, form)

    def _here_line(self, sc: Script, ex: Exercise, form: str) -> None:
        """The form a noun choice names after its sentence, «Here it is «bókum».», said «Hér er það» and the form once taught (#429 step 30), a
        sentence, not a heading (lesson 85's remark), with the English line after it while ``command_support`` holds."""
        line = self.prompts.get("noun_choice_form", form=form)
        item = self.command_item("noun_choice_form")
        if item is None:
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        if self.command_support(item):
            self._speak_note_text(sc, ex, line)
        else:
            self._speak(sc, ex, form)

    def _after_line(self, sc: Script, ex: Exercise, contrast) -> None:
        """A contrast's lead. One that names the words the form changes after («After «leita að», the word changes.», ``Contrast.after``) is said
        «Orðið breytist á eftir» and the words once taught (#429 step 39: the most frequent fixed English line left after step 38; the learner has
        «breytist» from step 29), a second word after «og á eftir», with the authored lead after it while ``command_support`` holds. Any other lead,
        and this one before it is taught, is said as authored, in the learner's language."""
        item = self.command_item("contrast_after") if contrast.after else None
        if item is None:
            self._speak_note_text(sc, ex, contrast.lead)
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        for n, word in enumerate(contrast.after):
            if n:
                self._speak(sc, ex, AFTER_AND, speaker=COMMAND_VOICE, role="command")
            self._speak(sc, ex, word)
        if self.command_support(item):
            self._beat(sc, ex)
            self._speak_note_text(sc, ex, contrast.lead)

    def _like_line(self, sc: Script, ex: Exercise, like: str) -> None:
        """The known sentence a contrast's line is like, «Like «Ég er að leita að flugvellinum.».», said «Eins og» and the sentence once taught
        (#429 step 35: the most frequent English line left after step 34), with the English line after it while ``command_support`` holds."""
        line = self.prompts.get("contrast_like", like=like)
        item = self.command_item("contrast_like")
        if item is None:
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        if self.command_support(item):
            self._speak_note_text(sc, ex, line)
        else:
            self._speak(sc, ex, like)

    def _with_line(self, sc: Script, ex: Exercise, word: str, line: str, form: str | None = None) -> None:
        """The word a form choice turns on, before the sentence or the form it decides: «With «hún», she:», «With «miða»: «tvo».», said «Með
        orðinu:» and the word, then the form where the line names one, once taught (#429 step 28), with the English line after it while
        ``command_support`` holds. A form that changes from the one it comes from («With «miða», «þrír» becomes «þrjá».») has a line of its
        own (``_change_line``)."""
        item = self.command_item("with_word")
        if item is None:
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, item.target, speaker=COMMAND_VOICE, role="command")
        if self.command_support(item):
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, word)
        if form is not None:
            self._beat(sc, ex)
            self._speak(sc, ex, form)

    def _change_line(self, sc: Script, ex: Exercise, word: str, nominative: str, form: str, line: str) -> None:
        """A number's form that changes with the word it counts, «With «miða», «þrír» becomes «þrjá».», said «Með orðinu:» «miða», then «þrír
        breytist í þrjá» once both instructions are taught (#429 step 29): the change said as a sentence, not a heading (lesson 85's remark on
        «Að lokum förum við yfir nýja efnið.»). The English line follows while either is in ``command_support``; before both are taught, the English
        line alone."""
        lead, becomes = self.command_item("with_word"), self.command_item("form_becomes")
        if lead is None or becomes is None:
            self._speak_note_text(sc, ex, line)
            return
        self._speak(sc, ex, lead.target, speaker=COMMAND_VOICE, role="command")
        self._speak(sc, ex, word)
        self._beat(sc, ex)
        self._speak(sc, ex, nominative)
        self._speak(sc, ex, becomes.target, speaker=COMMAND_VOICE, role="command")
        self._speak(sc, ex, form)
        if self.command_support(lead) or self.command_support(becomes):
            self._beat(sc, ex)
            self._speak_note_text(sc, ex, line)

    def goal_form_work(self, sc: Script, ex: Exercise) -> None:
        """#528 step 3 (the owner, 2026-11-12: «a coach who applies the right load»; the intent is said, not only practised): the lesson's goal names
        the form work of the day after the scene's («This is what we practise today. A sentence you know, about someone else.»; its lead «Þetta æfum
        við í dag.» once met, #429 steps 20 and 34, the rest «Setning sem þú kannt, um einhvern annan.», step 24). Said in place once the lesson is built and a subject choice has played, as ``goal_heard`` says the goal again:
        before the goal exercise's closing gap."""
        last = max(k for k, g in enumerate(sc.segments) if g.exercise == ex.index)
        start = len(sc.segments)
        self._beat(sc, ex)
        self._say_goal(sc, ex, self.prompts.get("lesson_goal_subjects"), lead_key="lesson_goal_form_lead",
                       body_key="form_work_subjects")
        said = sc.segments[start:]
        del sc.segments[start:]
        sc.segments[last:last] = said

    def subject_again(self, sc: Script, item: Item, key: str) -> Exercise:
        """#528 step 3: the closing asks the day's form work once more, as it asks the day's new lines: one of the sentences the subject choice
        set, from its meaning, after «Today's form work again.» («Æfing dagsins aftur.» once taught, #429 step 20). A recall of the closing block, which holds nothing but the day's material (#435); it names no item, so the
        sentence's «ég» item is not counted as asked or reviewed by it."""
        ex = sc.new_exercise("recall", "subjects_again", [], "subjects: " + item.subjects[key])
        self._instruct(sc, ex, "closing_form_work", frame=True)
        self._narr(sc, ex, self._meaning_prompt(item.subjects_meaning[key]))
        self._answer_pause(sc, ex, item.subjects[key], item, generative=False)
        self._answer(sc, ex, item.subjects[key])
        self._gap(sc, ex)
        return ex

    def agreement_choice(self, sc: Script, construction: Item, lines: list[tuple[str, str, str, str, list[str]]]) -> Exercise:
        """Lesson 95's remark («many colours, and the forms that follow the gender are hard to get used to»): one word of a pattern that follows
        its noun's gender, in a sentence with a noun of each gender («Þetta er blár bíll.», «Þetta er blá bók.», «Þetta er blátt hús.»). Each is
        heard with the word that decides its form («With «bók»: «blá».», no grammatical term, #571), then each is asked again from its meaning,
        in another order, so the form is said as the choice its noun makes, as the number choice does. ``lines``:
        ``Planner.agreement_choice_candidates``'s ``(sentence, meaning, noun, form, item ids)``."""
        ids = list(dict.fromkeys(i for *_, line_ids in lines for i in line_ids))
        ex = sc.new_exercise("model", "agreement", ids, "agreement: " + " / ".join(line[0] for line in lines))
        self._frame(sc, ex, self.prompts.get("agreement_intro"))
        for sentence, _, noun, form, _ in lines:
            self._speak(sc, ex, sentence)
            self._beat(sc, ex)
            self._with_line(sc, ex, noun, self.prompts.get("agreement_form", word=noun, form=form), form=form)
            if not (sc.segments and sc.segments[-1].type == "pause"):
                self._beat(sc, ex)
            self.heard.add(_norm_utterance(sentence))
        self._instruct(sc, ex, "number_choice_say")  # #429 step 6: «Segðu hverja setningu.» once taught
        order = lines[1:] + lines[:1]
        for n, (sentence, meaning, *_) in enumerate(order):
            self._narr(sc, ex, self._meaning_prompt(meaning))
            self._answer_pause(sc, ex, sentence, construction, generative=False)
            self._answer(sc, ex, sentence)
            if n < len(order) - 1:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def said_of_choice(self, sc: Script, item: Item) -> Exercise:
        """#439 step 2 (the owner after lessons 44/45: «Ég er …», «Ég er ekki …», «Ertu …» teach no gender): a gendered line the learner knows, its
        word said of him and of her («Hann er svangur.», «Hún er svöng.»), each with whom it is said of («Said of a man: «svangur».»), then each asked
        again from its meaning, in the other order. The learner had the two forms only as the speaker's own («As a man: …»); here the form follows the
        person talked about. Both lines in one voice, so the speaker's gender is not what changes."""
        his, hers = said_of_words(item)
        lines = [("m", his), ("f", hers)]
        ex = sc.new_exercise("model", "said_of", [item.id], "said of: " + " / ".join(item.said_of[g] for g, _ in lines))
        self._frame(sc, ex, self.prompts.get("said_of_intro"))
        for g, form in lines:
            self._speak(sc, ex, item.said_of[g])
            self._beat(sc, ex)
            self._speak_note_text(sc, ex, self.prompts.get(f"said_of_{g}", form=form))
            if not (sc.segments and sc.segments[-1].type == "pause"):
                self._beat(sc, ex)
            self.heard.add(_norm_utterance(item.said_of[g]))
        self._instruct(sc, ex, "number_choice_say")  # #429 step 6: «Segðu hverja setningu.» once taught
        for n, (g, _) in enumerate(reversed(lines)):
            self._narr(sc, ex, self._meaning_prompt(item.said_of_meaning[g]))
            self._answer_pause(sc, ex, item.said_of[g], item, generative=False)
            self._answer(sc, ex, item.said_of[g])
            if n == 0:
                self._beat(sc, ex)
        self._gap(sc, ex)
        return ex

    def _slow_model_after_hard(self, sc: Script, ex: Exercise, item: Item) -> None:
        """The generic introduction's slow model for a hard-to-say word (#212): a word that already got a slow whole-word repetition (``is_hard``) only gets the split."""
        if item.is_hard() and not item.syllables:
            return
        if item.is_hard():
            # slow whole word was given already: only the syllable split and the natural speed after it
            self._lead_instruct(sc, ex, "split_slowly", "repeat")
            for piece in item.syllables:
                self._speak(sc, ex, piece, rate=self.timing.slow_rate)
                self._repeat_pause(sc, ex, piece)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, item.target)
            self._repeat_pause(sc, ex, item.target)
            return
        self._slow_model(sc, ex, item)

    def basic_form_of(self, item: Item) -> tuple[str, str] | None:
        """The word a noun form is named against (#270 step 3), as ``(word, kind)``: ``"basic"`` for the authored ``noun_base`` («kaka» for «köku») or a met
        nominative («bíll» for «bíl»), which is the basic word; ``"known"`` for another met form of the same noun («hótelið» for «hótelinu»), which the learner
        knows but is not the basic word «hótel». None when there is none, or it is the form itself."""
        if not item.noun:
            return None
        if item.noun_base:
            return (item.noun_base, "basic") if _norm_utterance(item.noun_base) != _norm_utterance(item.target) else None
        forms = (self.cur.nouns.get(item.noun) or {}).get("forms", {})
        ranked = sorted((f for f in forms if forms[f] != item.id), key=lambda f: ({"nom": 0, "acc": 1, "nom_def": 2}.get(f, 3), f))
        for f in ranked:
            if self.learner.has_met(forms[f]) or forms[f] in self.in_lesson:  # a form taught earlier in this lesson is one they have too (review of #368)
                word = self.cur.by_id[forms[f]].target
                if _norm_utterance(word) != _norm_utterance(item.target):
                    return word, ("basic" if f == "nom" else "known")
        return None

    def _form_contrast(self, sc: Script, ex: Exercise, item: Item, voice: str, frame: Item | None = None) -> None:
        """A noun in a form its frame asks is named once against its basic word (#270: «köku» ← «kaka» after «Ég ætla að fá»), or against the form of the same
        noun the learner has met («bíl» ← «bíll»; «hótelinu» ← «hótelið», said as «You know it as:», not as the basic word). Then, once a lesson per
        frame, why the form changes there, when the frame says it (``form_reason``: «This form comes after «leita að».»): the words that decide,
        not the translation."""
        if item.form_base:
            self._word_form(sc, ex, item)  # #439 step 3: a chunk whose noun has no item of its own («á mánudaginn»)
            return
        if (found := self.basic_form_of(item)) is not None:
            word, kind = found
            self._frame(sc, ex, self.prompts.get("form_of_base" if kind == "basic" else "form_known_as"))
            self._speak(sc, ex, word, speaker=voice)
            self._beat(sc, ex)
            if frame is not None and frame.form_reason and frame.id not in self.form_reasons_said:
                self.form_reasons_said.add(frame.id)
                self._speak_note_text(sc, ex, frame.form_reason)
                self._beat(sc, ex)

    def _word_form(self, sc: Script, ex: Exercise, item: Item) -> None:
        """#439 step 3 (lesson 52: «nafninu» and «bókun», new in the hotel's lines, came with no word on their form and failed the next day; lesson 54:
        «what case is ~daginn?»): a new phrase or chunk whose noun is in a form other than its basic word, the noun having no item of its own, names
        the form against the basic word («nafninu» is a form of «nafn».), then says which form it is and what decides it (``form_reason``), once a
        lesson for the same reason: three days taught in one lesson share theirs."""
        words = WORD.findall(item.target)
        word = item.form_word or (words[0] if words else item.target)
        self._speak_note_text(sc, ex, self.prompts.get("form_word_of", word=word, base=item.form_base))
        self._beat(sc, ex)
        if item.form_reason and item.form_reason not in self.form_reasons_said:
            self.form_reasons_said.add(item.form_reason)
            self._speak_note_text(sc, ex, item.form_reason)
            self._beat(sc, ex)

    def _intro_from_known(self, sc: Script, item: Item) -> Exercise:
        """Lesson 51: «fimm þúsund krónur» and «tíu þúsund krónur», every word known, were announced «Something new.» and «A new expression.». A plain
        number made only of words the learner has is asked as a use of them: «From words you know.», its sentence asked from its meaning (the
        expression that needs it, as a part is taught: «Það kostar tíu þúsund krónur.»), the answer after. Not named new, no repetition before."""
        home = self.whole_home(item)
        if home is not None:
            construction, fills = home
            gender, target = self._filled(construction, fills)
            meaning = self.cur.resolve_slots(construction, fills)[1]
            self.wholes_taught[item.id] = {"through": construction.id, "answer": target, "meaning": meaning, "fills": whole_meaning.record(construction, fills)}
        else:
            gender, target, meaning = None, item.target, item.spoken_meaning
        ex = sc.new_exercise("intro", "intro", [item.id], f"from known words: {target}")
        self.said[_norm_utterance(target)] += 1
        self._instruct(sc, ex, "from_known", frame=True)  # #429 step 9: «Úr orðum sem þú kannt.» once taught
        self._narr(sc, ex, self._as(gender, self._meaning_prompt(meaning)))
        self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def _intro_in_whole(self, sc: Script, item: Item, construction: Item, fills: dict[str, Item]) -> Exercise:
        """A new part inside the expression that holds it (#239): «A new expression: Thanks for the help.», the sentence said and repeated, «This word is
        in it:» the part (a part of ``PART_BUILD_UP_WORDS`` words or more: «These words are in the sentence:» and built up from its end, lesson 44), and a first
        retrieval of the whole from its meaning. The part is said alone afterwards, never first; the next-day question
        asks the sentence (``Script.review_questions`` reads the intro's cue and answer)."""
        gender, target = self._filled(construction, fills)
        meaning = self.cur.resolve_slots(construction, fills)[1]
        voice = VOICE_OF[gender or "f"]
        self.wholes_taught[item.id] = {"through": construction.id, "answer": target, "meaning": meaning, "fills": whole_meaning.record(construction, fills)}
        ex = sc.new_exercise("intro", "intro", [item.id], f"new: {target} ({item.target})")
        self.said[_norm_utterance(target)] += 1  # the introduction counts once, however often it models the line
        self._intro_scene(sc, ex, construction, fills)
        self._narr(sc, ex, self.prompts.get("intro_whole", meaning=self._m(meaning)))
        self._beat(sc, ex)
        self._speak(sc, ex, target, speaker=voice)
        self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, target, speaker=voice)
        self._repeat_pause(sc, ex, target)
        plain = item.id in self.plain  # #439 step 1a: a plain number is heard in its sentence and said, with no slow model
        build_up = item.word_count >= PART_BUILD_UP_WORDS and not plain
        if construction.difficulty >= 2 and len(target.split()) > 1 and not build_up and not plain:
            self._instruct(sc, ex, "slowly")
            self._slow_line(sc, ex, target, speaker=voice)
            self._repeat_pause_spaced(sc, ex, target)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, target, speaker=voice)
            self._repeat_pause(sc, ex, target)
        self._instruct(sc, ex, "embed_part_words" if item.word_count > 1 else "embed_part", frame=True)  # #429 step 8, as above
        self._speak(sc, ex, item.target, speaker=voice)
        self._beat(sc, ex)
        if build_up:
            # lesson 44: «hinum megin við götuna» was said word by word inside its sentence and never built up, as a plain introduction builds a
            # long line from its end: the part of three words or more is built up here, in place of the sentence's word-by-word model
            self._lead_instruct(sc, ex, "build_up", "repeat")
            for chunk in item.backward_chunks():
                self._slow_line(sc, ex, chunk, speaker=voice)
                self._repeat_pause_spaced(sc, ex, chunk)
                self._beat(sc, ex)
            self._instruct(sc, ex, "natural")
            self._speak(sc, ex, item.target, speaker=voice)
            self._repeat_pause(sc, ex, item.target)
        if (not build_up or item.syllables) and not plain:
            self._slow_model(sc, ex, item, voice)  # a built-up part was already said slowly, piece by piece
        if item.word_syllables:
            self.phrase_word_models(sc, ex, item, voice)  # #439 step 4: the hard words a part of two words or more names («fyrramálið»)
        self._form_contrast(sc, ex, item, voice, construction)
        self._narr(sc, ex, self._as(gender, self._meaning_prompt(meaning)))
        self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=voice)
        self._gap(sc, ex)
        return ex

    def _intro_variant(self, sc: Script, item: Item, base: Item) -> Exercise:
        """A near form of something the learner has met («tvær» for «tveir», «góð» for «gott»),
        introduced as that: «You know this:» the form they have, «Here is another form:» the
        new one, said and repeated, then a short sentence it goes in, and a first retrieval."""
        ex = sc.new_exercise("intro", "intro", [item.id], f"new: {item.target}")
        self._frame(sc, ex, self.prompts.get("variant_known"))
        self._speak(sc, ex, base.target)
        self._beat(sc, ex)
        self._frame(sc, ex, self.prompts.get("variant_form", meaning=self._m(item.spoken_meaning)))
        self._speak(sc, ex, item.target)
        self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, item.target)
        self._repeat_pause(sc, ex, item.target)
        gen = self.generate_with(item, avoid_heard=True)
        if gen is not None:
            self.used_combos.add(gen.key)
            gender, sentence = self._filled(gen.construction, gen.fills)
            voice = VOICE_OF[gender or "f"]
            split = self._lead_instruct(sc, ex, "embed_sentence", "listen", frame=True, gender=gender)
            self._speak(sc, ex, sentence, speaker=voice)
            self._beat(sc, ex)
            self._narr(sc, ex, self.prompts.get("embed_meaning", meaning=self._m(gen.meaning)))
            self._beat(sc, ex)
            if split:
                self._instruct(sc, ex, "repeat")  # review of #551: «Listen, then repeat.» became «Hlustaðu.», and nothing here said repeat
            self._speak(sc, ex, sentence, speaker=voice)
            self._repeat_pause(sc, ex, sentence)
            self.heard.add(_norm_utterance(sentence))
        self._narr(sc, ex, self._meaning_prompt(item.spoken_meaning))
        self._answer_pause(sc, ex, item.target, item, generative=False)
        self._answer(sc, ex, item.target)
        self._gap(sc, ex)
        return ex

    def worked_example_fills(self, item: Item, worked_fills: dict[str, Item] | None = None) -> dict[str, Item] | None:
        """The fills of a pattern's worked example: the authored example, a part taken out next (``worked_fills``), and, where the authored filler is not one
        the learner has, a known filler of the slot (the worked example uses words the learner has)."""
        fills = self.cur.example_fill(item)
        fills.update(worked_fills or {})
        for slot, tag in item.slots.items():
            if slot in fills and slot not in (worked_fills or {}) and not self._available(fills[slot].id):
                known = next((i for i in self.cur.items_with_tag(tag, item) if self._available(i.id)), None)
                if known is not None:
                    fills[slot] = known
        if self.usual is None or self._usual_fills(item, fills):
            return fills
        # the trust check: the example's sentence has a pair of words no Icelandic text has: the filling that changes the fewest slots to fillers the
        # learner has, whose sentence has none (a part taken out next, ``worked_fills``, stays); None when there is none, and the pattern waits
        free = [slot for slot in item.slots if slot not in (worked_fills or {}) and slot in fills]
        choices = [[fills[slot], *(i for i in self.cur.items_with_tag(item.slots[slot], item) if i is not fills[slot] and self._available(i.id))]
                   for slot in free]
        combos = sorted(itertools.islice(itertools.product(*choices), WORKED_EXAMPLE_SEARCH),
                        key=lambda c: sum(f is not fills[sl] for sl, f in zip(free, c)))
        return next(({**fills, **dict(zip(free, c))} for c in combos if self._usual_fills(item, {**fills, **dict(zip(free, c))})), None)

    def _usual_fills(self, item: Item, fills: dict[str, Item]) -> bool:
        """The trust check on the sentence ``fills`` make of ``item``, in either voice."""
        return self.usual is None or all(self.usual(self.cur.resolve_slots(item, fills, g)[0]) for g in "fm")

    def _intro_construction(self, sc: Script, item: Item, worked_fills: dict[str, Item] | None = None) -> Exercise:
        ex = sc.new_exercise("intro", "intro", [item.id], f"new pattern: {item.target}")
        fills = self.worked_example_fills(item, worked_fills)
        target, meaning = self.cur.resolve_slots(item, fills)
        self.used_combos.add(_combo_key(item, fills))  # the worked example is heard, not new
        ex.item_ids += [f.id for s_, f in fills.items() if f.id not in ex.item_ids and s_ not in (worked_fills or {})]
        for f in (worked_fills or {}).values():  # the sentence heard here is the part's whole when it is introduced next (#262)
            gender_, target_ = self._filled(item, fills)
            self.modeled_wholes[f.id] = {"through": item.id, "answer": target_, "meaning": meaning, "gender": gender_, "fills": whole_meaning.record(item, fills)}
        known_example = not self.is_new_utterance(target)  # #239: «Eigðu góðan dag.» is known: the pattern is that phrase with other words, not news
        self._intro_scene(sc, ex, item, fills)
        if known_example:
            # #429 step 33: the same line as a known sentence a part is taken from, «Þú kannt þetta.» once taught
            self._instruct(sc, ex, "embed_known" if self.command_item("embed_known") else "pattern_known_example", frame=True)
            self._speak(sc, ex, target)
            self._beat(sc, ex)
            # «you can say it with other words» is shown at once by a second sentence with another known filler; with none yet, the same sentence
            # is asked next, so the line says the other words come later (lesson 34: «Ég er með ofnæmi fyrir hnetum.», and no swap for minutes)
            other = self.generate(item, exclude=fills) is not None
            self._frame(sc, ex, self.prompts.get("construction_of_known" if other else "construction_of_known_later"))
            gen = self.generate(item, exclude=fills)
        else:
            self._narr(sc, ex, self.prompts.get("construction_intro", meaning=self._m(meaning)))
            self._beat(sc, ex)
            self._speak(sc, ex, target)
            self._beat(sc, ex)
            self._instruct(sc, ex, "repeat")
            self._speak(sc, ex, target)
            self._repeat_pause(sc, ex, target)
            if item.difficulty >= 2 and len(target.split()) > 1:
                self._instruct(sc, ex, "slowly")
                self._slow_line(sc, ex, target)
                self._repeat_pause_spaced(sc, ex, target)
                self._instruct(sc, ex, "natural")
                self._speak(sc, ex, target)
                self._repeat_pause(sc, ex, target)
            if self._fills_gendered(item, fills):
                # the words follow the speaker's gender: a man's form too, in the man's voice
                target_m = self.cur.resolve_slots(item, fills, "m")[0]
                self._narr(sc, ex, self.prompts.get("man_says"))
                self._speak(sc, ex, target_m, speaker=VOICE_OF["m"])
                self._repeat_pause(sc, ex, target_m)
            # «other words in the same place» only when a second example with another filler follows; with none the same sentence is asked
            # next (the remark of lesson 34 on a known example, #388, found here by the claims check on a new one)
            gen = self.generate(item, exclude=fills)
            self._frame(sc, ex, self.prompts.get("construction_slot" if gen is not None else "construction_slot_later"))
        # a second example with a known fill, as the first retrieval
        if gen is None:
            gender, target = self._filled(item, fills)
            self._narr(sc, ex, self._as(gender, self._meaning_prompt(meaning)))
            self._answer_pause(sc, ex, target, item, generative=False)
            self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        else:
            gender, target = self._filled(item, gen.fills)
            self._speak(sc, ex, target, speaker=VOICE_OF[gender or "f"])
            self._beat(sc, ex)
            self._narr(sc, ex, self._as(gender, self._meaning_prompt(gen.meaning)))
            self._answer_pause(sc, ex, target, item, generative=False)
            self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
            self.used_combos.add(gen.key)
        self._gap(sc, ex)
        return ex

    def _intro_transform(self, sc: Script, item: Item) -> Exercise:
        ex = sc.new_exercise("intro", "intro", [item.id], f"new: {item.meaning}")
        self._narr(sc, ex, self.prompts.get("transform_intro_answer" if item.answers else "transform_intro"))
        shown = item.examples[:2]
        for exm in shown:
            self._speak(sc, ex, exm.source)
            self._narr(sc, ex, self.prompts.get("transform_answer" if item.answers else "transform_becomes"))
            self._speak(sc, ex, exm.result)
            self._beat(sc, ex)
            self._examples_said.append(item.id + ":" + exm.source)
        self._narr(sc, ex, self.prompts.get("transform_try"))
        exm = self._pick_example(item)
        self._transform_prompt(sc, ex, item, exm)
        self._gap(sc, ex)
        return ex

    # --------------------------------------------------------------- recall

    def recall(self, sc: Script, item: Item, stage: str, met_fills: bool = False, form: str | None = None) -> Exercise:
        """``met_fills``: a recombination may fill slots with words met in earlier lessons
        and not failed, not only learned ones (a substitution drill, #151). ``form``: the
        negative or question form of a construction, for a recombination (#171)."""
        if item.kind == "transform":
            return self._recall_transform(sc, item, stage)
        if stage == "recombine":
            gen_ex = self._recombine(sc, item, met_fills, form)
            if gen_ex is not None:
                return gen_ex
            stage = "meaning"
        if stage == "situation" and not self.situation_usable(item):
            stage = "meaning"
        if stage == "cloze" and item.word_count < 3:
            stage = "hinted"
        if item.kind == "construction" and stage in ("cloze", "hinted", "meaning", "situation"):
            return self._recall_construction(sc, item, stage)
        if stage in ("meaning", "situation") and (pattern := self.number_pattern(item)) is not None:
            # #451 step 3b (the owner after lesson 52: «mínus þrjár gráður» far too often, always three): the sentence's frame is what is learned, its number
            # what varies. After the introduction, the cloze and the hint, it is asked as its pattern's sentence with the number the learner has said least
            # (`_recall_construction`'s per-sentence count), from its meaning: the phrase's situation names its own number
            try:
                ex = self._recall_construction(sc, pattern, "meaning")
            except NoAllowedSentence:
                ex = None  # the trust check allows no other sentence of the pattern: the phrase is asked as itself, below
            if ex is not None:
                ex.item_ids[:] = [item.id] + [i for i in ex.item_ids if i not in (item.id, pattern.id)]  # the phrase's practice; the pattern is not met through it
                return ex

        if stage == "situation" and (cue := self.prompt_item(item)) is not None:
            return self._partner_cue_recall(sc, item, *cue)
        if stage == "situation" and not self.situation_room(item):
            stage = "meaning"  # that situation was narrated in full enough times: the short cue
        gender = self.speaker_gender(item)
        target = self._gendered(item, gender)
        voice = VOICE_OF[gender or "f"]
        ex = sc.new_exercise("recall", stage, [item.id], f"{stage}: {target}")
        if stage == "cloze":
            # say what to complete: «Ég skil…» alone could be «Ég skil.» or «Ég skil ekki.»
            self._narr(sc, ex, self._as(gender, self.prompts.get("cloze", meaning=self._m(item.spoken_meaning))))
            words = [w for w in target.split() if any(ch.isalnum() for ch in w)]
            partial = " ".join(words[:-1]) + "…"
            self._speak(sc, ex, partial, role="partial")
            self._answer_pause(sc, ex, target, item, generative=False, supported=True)
        elif stage == "hinted":
            self._narr(sc, ex, self._as(gender, self.prompts.get("hinted", meaning=self._m(item.spoken_meaning))))
            self._speak(sc, ex, target.split()[0].rstrip(".,?!"), role="hint")
            self._answer_pause(sc, ex, target, item, generative=False, supported=True)
        elif stage == "situation":
            self._narr(sc, ex, self._as(gender, self._situation(item)))  # type: ignore[arg-type]
            self._look_alike_hint(sc, ex, item)
            self._answer_pause(sc, ex, target, item, generative=True)
        else:  # meaning (also the fallback for 'dialogue' when no dialogue fits)
            self._narr(sc, ex, self._as(gender, self._meaning_prompt(item.cue_meaning, item.context)))
            self._look_alike_hint(sc, ex, item)
            self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=voice)
        asked_before = self.produced[_norm_utterance(target)]
        self.produced[_norm_utterance(target)] += 1
        if (stage in ("cloze", "hinted") or item.difficulty >= 4) and asked_before < self.echo_asked:
            self._repeat_pause(sc, ex, target)  # the repeat after the model teaches while the line is new; past two askings it only repeats
            self._answer(sc, ex, target, speaker=voice)
        self._maybe_alternative(sc, ex, item, stage)
        self._gap(sc, ex)
        return ex

    def look_alike_known(self, item: Item) -> bool:
        """#657: whether the learner has met another item of ``item``'s look-alike group, which the same English could ask for."""
        return bool(item.look_alike) and any(
            o.id != item.id and o.look_alike == item.look_alike and (self.learner.has_met(o.id) or o.id in self.in_lesson) for o in self.cur.items
        )

    def _look_alike_hint(self, sc: Script, ex: Exercise, item: Item) -> None:
        """#657: an item's word-for-word words after its cue, when a look-alike the learner knows could answer the same English («I'm doing well.»
        is «Ég hef það gott.», word for word 'I have it good', not «Ég er í lagi.»)."""
        if item.literal and self.look_alike_known(item):
            self._narr(sc, ex, self.prompts.get("look_alike_hint", literal=item.literal))

    def _maybe_alternative(self, sc: Script, ex: Exercise, item: Item, stage: str, said: list[str] | None = None, speaker: str | None = None) -> None:
        """Once an item is past the hint stages, sometimes mention another acceptable answer (once a lesson): a construction's
        ``said``, its alternatives filled as the sentence just answered was."""
        alternatives = item.alternatives if said is None else said
        if not alternatives or stage in ("intro", "cloze", "hinted"):
            return
        key = item.id + ":alt"
        if key in self.used_examples or self.rng.random() > 0.5:
            return
        self.used_examples.add(key)
        self._beat(sc, ex)
        self._frame(sc, ex, self.prompts.get("also"))
        self._speak(sc, ex, self.rng.choice(alternatives), speaker=speaker or "native_a", role="alternative")

    def _intro_scene(self, sc: Script, ex: Exercise, construction: Item, fills: dict[str, Item]) -> None:
        """A pattern's sentence is introduced in its scene, the scene check's line, so the first hearing says where and to whom it is said
        («Áttu vegabréf?», whether a friend has one, against «Ertu með vegabréfið?», whether they have it on them now): nothing when the sentence
        has no line in the learner's language."""
        scene = self.fill_scene(construction, fills)
        if scene:
            self._narr(sc, ex, scene, role="scene")

    def fill_scene(self, construction: Item, fills: dict[str, Item]) -> str | None:
        """The scene check's line for a pattern's sentence (from ``[scenes.<pattern>]``): the line of the one fill that has one (``Item.fill_scenes``), else
        the pattern's line (``Item.pattern_scene``): when no fill has a line, or the fills of a several-slot sentence name two (a verdict is on one fill, not
        on a combination). None when neither."""
        found = [construction.fill_scenes[f.id] for f in fills.values() if f.id in construction.fill_scenes]
        return found[0] if len(found) == 1 else construction.pattern_scene or None

    def scene_line(self, construction: Item, fills: dict[str, Item]) -> str | None:
        """``fill_scene``'s line while it is free (``situation_rank`` 0, the rule of every situation): a recent line is avoided as an authored
        situation's recent variant is, the sentence's meaning being its other way; None: the sentence is asked from its meaning."""
        line = self.fill_scene(construction, fills)
        return line if line is not None and self.situation_rank(line) == 0 else None

    def _scene_say(self, gender: str | None, scene: str, meaning: str) -> str:
        """The cue that narrates a scene line («{scene} Say: {meaning}»), counted as narrated. Every path that asks a sentence with its scene says it
        through this."""
        self._narrated(scene)
        return self._as(gender, self.prompts.get("scene_say", scene=scene, meaning=self._m(meaning)))

    def sentence_cue(self, gender: str | None, construction: Item, fills: dict[str, Item], meaning: str, form: str | None = None) -> tuple[str, str]:
        """``(stage, cue)`` for asking a pattern's sentence from its meaning, by whichever path asks it: its scene (``fill_scene``, stage ``situation``) when
        the plain sentence has one, else the meaning (stage ``meaning``). Every path that asks a judged sentence keeps its scene (review of #352)."""
        scene = self.scene_line(construction, fills) if not form else None
        if scene is not None:
            return "situation", self._scene_say(gender, scene, meaning)  # every caller narrates the cue it gets
        return "meaning", self._as(gender, self._meaning_prompt(meaning))

    def _recall_construction(self, sc: Script, item: Item, stage: str) -> Exercise:
        """Recall of a construction always goes through a filled example; at the situation
        stage, one with the fills the situation names."""
        fixed = self.cur.situation_fills(item) if stage == "situation" and self.situation_usable(item) else {}
        if fixed and self.ask_cap and self.ask_count is not None and self.ask_count(self.cur.resolve_slots(item, {**self.cur.example_fill(item), **fixed})[0]) >= self.ask_cap:
            fixed, stage = {}, "meaning"  # #336: the situation names one filling, whose sentence has been asked as often as a pattern's sentence may be: another one, from its meaning
        gen = self.generate(item, fixed=fixed)
        if gen is None:
            # no filler the learner knows: one they have met, as a substitution drill takes (#151), which `generate` picks apart from the sentence just said.
            # Lesson 29: «tvo» and «þrjá» were met, not yet learned, so the recall fell to the authored example, «Þrjá miða, takk.», right after a word's
            # practice had said it
            gen = self.generate(item, fixed=fixed, met_fills=True)
        if gen is None:
            fills = {**self.cur.example_fill(item), **fixed}
            if not self._usual_fills(item, fills):  # the trust check: an available filling the generator allows, before an unusual example
                fills = next((f for f, _, _ in self.filling_options(item) if all(f[k] is v for k, v in fixed.items())), None)
                if fills is None:
                    raise NoAllowedSentence(item.id)  # no sentence of it the check allows: the planner asks something else
            target, meaning = self.cur.resolve_slots(item, fills)
            gen = Generated(item, fills, target, meaning)
        if not fixed and self.ask_count is not None:
            # #336: ``generate`` draws on learned fillers, so with the others only met inside their phrases (or none) every recall would be the same sentence;
            # a filling the learner can say that was asked fewer times this lesson takes its place, so the per-sentence count holds on this path too
            options = [o for o in self.filling_options(item) if self.ask_count(o[1]) < self.ask_count(gen.target)]
            recent = set(self.recent_answers)

            def just_said(fills: dict[str, Item]) -> bool:
                return bool({_norm_utterance(self.cur.resolve_slots(item, fills, g)[0]) for g in "fm"} & recent)

            # not the sentence the learner has just said, when another one is possible (#190, as ``generate``)
            options = [o for o in options if not just_said(o[0])] or (options if just_said(gen.fills) else [])
            if options:
                fills, target, meaning = min(options, key=lambda o: self.ask_count(o[1]))
                gen = Generated(item, fills, target, meaning)
        self.used_combos.add(gen.key)
        gender, target = self._filled(item, gen.fills)
        own_situation = stage == "situation" and item.has_situation and self.situation_room(item) and bool(fixed)
        scene = self.scene_line(item, gen.fills) if stage in ("meaning", "situation") and not own_situation else None
        if scene is not None:
            stage = "situation"  # the scene check's line is the cue: the learner pictures where the sentence is said (lesson 27: «Ég nenni ekki að sofa.»)
        ex = sc.new_exercise("recall", stage, gen.item_ids, f"{stage}: {target}")
        if stage == "hinted":
            self._narr(sc, ex, self._as(gender, self.prompts.get("hinted", meaning=self._m(gen.meaning))))
            self._speak(sc, ex, target.split()[0].rstrip(".,?!"), role="hint")
        elif scene is not None:
            self._narr(sc, ex, self._scene_say(gender, scene, gen.meaning))
        elif stage == "situation" and item.has_situation and self.situation_room(item):
            self._narr(sc, ex, self._as(gender, self._situation(item)))  # type: ignore[arg-type]
        else:
            self._narr(sc, ex, self._as(gender, self._meaning_prompt(gen.meaning)))
        self._answer_pause(sc, ex, target, item, generative=is_generative(stage), supported=stage == "hinted")
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._maybe_alternative(sc, ex, item, stage, self.cur.resolve_alternatives(item, gen.fills, gender), VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def _recombine(self, sc: Script, item: Item, met_fills: bool = False, form: str | None = None, exclude: dict[str, Item] | None = None, avoid: frozenset[str] = frozenset()) -> Exercise | None:
        """Generative practice: a sentence the learner has not heard in this lesson (issue
        #105). With no such combination left, None: the caller falls back to a plain recall
        rather than replaying a line under a "make a sentence" label. A plain number is never moved to a new sentence (#439 step 1a): None, and the
        caller asks it in the expression it was taught in."""
        if item.kind != "construction" and plain_number(item, self.cur):
            return None
        if item.kind == "construction":
            if self.construction_full(item) or self.frame_spent(sc, item):
                return None  # the ceiling: about ten generated sentences of one pattern in a lesson (#180)
            gen = self.generate(item, avoid_heard=True, met_fills=met_fills, forms=True, form=form, exclude=exclude)
        else:
            spent = frozenset(c for c in self._number_frames() if self.frame_spent(sc, self.cur.by_id[c]))
            gen = self.generate_with(item, avoid_heard=True, forms=True, avoid=avoid | spent)
        if gen is None:
            return None
        self.used_combos.add(gen.key)
        self.construction_counts[gen.construction.id] = self.construction_counts.get(gen.construction.id, 0) + 1
        self.form_counts[gen.form or "plain"] = self.form_counts.get(gen.form or "plain", 0) + 1
        if gen.form and form is None:
            self.form_extra[gen.form] = self.form_extra.get(gen.form, 0) + 1
        gender, target = self._filled(gen.construction, gen.fills, form=gen.form)
        ids = [item.id] + [i for i in gen.item_ids if i != item.id]  # the practised item comes first
        linked = bool(sc.exercises) and item.id in sc.exercises[-1].item_ids  # #287: «it» / «the pattern again» name what the exercise just before practised
        ex = sc.new_exercise("generative", "recombine", ids, f"recombine: {target}")
        # the generator only *prefers* unused combinations, so claim novelty only when true
        if item.kind == "construction":
            key = "recombine_new" if self.is_new_utterance(target) else "recombine_again" if linked else "recombine"
            if key == "recombine_new":
                # what is new is the pattern and its form, not each filler (#197): announced once per construction and form in a lesson
                form_id = (gen.construction.id, gen.form or "plain")
                if form_id in self.novelty_announced:
                    key = "recombine_again" if linked else "recombine"
                self.novelty_announced.add(form_id)
        else:
            # a part right after an exercise that practised it is used «in a sentence» (#287); after anything else the cue is the plain meaning: every part is
            # asked through a sentence (#270), so «In a sentence.» named nothing new and not which word (owner, after lesson 44)
            key = "recombine_vocab_again" if linked else None
        if self.scene_line(gen.construction, gen.fills) is not None and not gen.form:
            if key and f"{key}_lead" in self.prompts.data:  # the scene replaces the cue's «Say: …», not its news or link: «Now something you haven't heard yet.» stays
                self.lead_line(sc, ex, self.prompts.get(f"{key}_lead"), alone=True)
            self._narr(sc, ex, self.sentence_cue(gender, gen.construction, gen.fills, gen.meaning, gen.form)[1])  # the scene check's line (owner, 2026-10-16)
        else:
            self._narr(sc, ex, self._as(gender, self.prompts.get(key, meaning=self._m(gen.meaning)) if key else self._meaning_prompt(gen.meaning)))
        self._answer_pause(sc, ex, target, item, generative=True)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        if not gen.form:  # an alternative is of the plain sentence
            c = gen.construction
            self._maybe_alternative(sc, ex, c, "recombine", self.cur.resolve_alternatives(c, gen.fills, gender), VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def model_form(self, sc: Script, c: Item, form: str) -> Exercise | None:
        """Model a construction's negative or question form before it is asked (#211), after ``_intro_variant``: «You know this
        one:» the plain sentence, «As a question:» the same sentence in the form, said and repeated; then «Another word, the same
        form.» with another filler, asked without being spoken first (the form is first produced there). Marks ``construction:form`` as modelled (this lesson, and the learner's state
        through ``apply_to_learner``). None when the construction has no sentence to show (no filler is available)."""
        first = self.generate(c, met_fills=True, shown_as=form)
        if first is None or form not in c.forms:
            return None
        gender, plain = self._filled(c, first.fills)
        _, shown = self._filled(c, first.fills, form=form)
        meaning = self.cur.resolve_slots(c, first.fills, form=form)[1]
        second = self.generate(c, met_fills=True, exclude=dict(first.fills), shown_as=form)
        voice = VOICE_OF[gender or "f"]
        ids = list(dict.fromkeys([c.id, *first.item_ids, *(second.item_ids if second else [])]))
        ex = sc.new_exercise("model", "form", ids, f"model: {shown}")
        self._frame(sc, ex, self.prompts.get("form_model_known"))
        self._speak(sc, ex, plain, speaker=voice)
        self._beat(sc, ex)
        self._frame(sc, ex, self.prompts.get(f"form_model_{form}"))
        self._speak(sc, ex, shown, speaker=voice)
        self._beat(sc, ex)
        self._narr(sc, ex, self.prompts.get("embed_meaning", meaning=self._m(meaning)))
        self._beat(sc, ex)
        self._instruct(sc, ex, "repeat")
        self._speak(sc, ex, shown, speaker=voice)
        self._repeat_pause(sc, ex, shown)
        self.heard.update({_norm_utterance(plain), _norm_utterance(shown)})
        asked, asked_meaning = shown, meaning
        if second is not None:
            # the second filler is where the form is first produced (review of #232): asked without being spoken first; the answer
            # after the pause still plays it
            gender, asked = self._filled(c, second.fills, form=form)
            asked_meaning = self.cur.resolve_slots(c, second.fills, form=form)[1]
            voice = VOICE_OF[gender or "f"]
            self._frame(sc, ex, self.prompts.get("form_model_again"))
        self._narr(sc, ex, self._as(gender, self._meaning_prompt(asked_meaning)))
        self._answer_pause(sc, ex, asked, c, generative=True)
        self._answer(sc, ex, asked, speaker=voice)
        self._gap(sc, ex)
        self.used_combos.add(_combo_key(c, first.fills, form))
        if second is not None:
            self.used_combos.add(_combo_key(c, second.fills, form))
        self.construction_counts[c.id] = self.construction_counts.get(c.id, 0) + 1
        self.form_counts[form] = self.form_counts.get(form, 0) + 1
        key = f"{c.id}:{form}"
        self.forms_modelled.add(key)
        self.models_now.append(key)
        return ex

    def sentence_recall(self, sc: Script, item: Item) -> Exercise | None:
        """A short item asked inside a sentence it was already in this lesson (#179): the closing recall
        of an item said in sentences asks a sentence, not the bare part. A plain meaning recall of a
        filled pattern (a heard line may repeat; it is not offered as «make a sentence»), preferring the
        item's ``context`` sentence. None when no known pattern takes the item."""
        gen = None
        want = _norm_utterance(item.context) if item.context else ""
        for _ in range(12 if want else 1):
            state = self.rng.getstate()
            cand = self.generate_with(item, ceiling=False)  # a recall of a sentence, not a generated one: no ceiling
            if cand is None:
                return None
            gen = cand
            if not want or _norm_utterance(cand.meaning) == want:
                break
            self.rng.setstate(state)  # keep the draw order stable, then try the next home
            self.rng.random()
        if gen is None:
            return None
        gender, target = self._filled(gen.construction, gen.fills, form=gen.form)
        if self.said_cap and self.said[_norm_utterance(target)] >= self.said_cap:
            return None  # the sentence has been said as often as a lesson allows: no one more identical drill (#192)
        self.used_combos.add(gen.key)  # the construction's own recall does not make the same sentence next (#190 review)
        ids = [item.id] + [i for i in gen.item_ids if i != item.id]
        stage, cue = self.sentence_cue(gender, gen.construction, gen.fills, gen.meaning, gen.form)
        ex = sc.new_exercise("recall", stage, ids, f"{stage}: {target}")
        self._narr(sc, ex, cue)
        self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def recall_whole(self, sc: Script, item: Item, whole: dict) -> Exercise | None:
        """A noun asked in the sentence it is said in, from that sentence's meaning (#270): ``whole`` is ``{prompt, answer, through}`` as ``review_wholes.whole_for``
        gives it. None when the sentence has been said as often as a lesson allows."""
        target = whole["answer"]
        if self.said_cap and self.said[_norm_utterance(target)] >= self.said_cap:
            return None
        self.said[_norm_utterance(target)] += 1
        through = self.cur.by_id.get(whole.get("through", ""))
        gender = self.speaker_gender(through) if through is not None and through.target_m else None  # a sentence that follows the speaker's gender keeps the voice
        scene = self.scene_line(through, {next(iter(through.slots)): item}) if through is not None and through.kind == "construction" and len(through.slots) == 1 else None
        stage = "situation" if scene else "meaning"
        ex = sc.new_exercise("recall", stage, [item.id], f"{stage}: {target}")
        if scene:  # the part's sentence is a judged sentence of its pattern: asked with its scene (review of #352)
            meaning = self.cur.resolve_slots(through, {next(iter(through.slots)): item})[1]  # type: ignore[union-attr]
            self._narr(sc, ex, self._scene_say(gender, scene, meaning))
        else:
            self._narr(sc, ex, whole["prompt"])
        self._answer_pause(sc, ex, target, item, generative=False)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def sibling_recall(self, sc: Script, pattern: Item, exclude: dict[str, Item]) -> Exercise | None:
        """A plain meaning recall of another sentence of ``pattern`` than the one a linked phrase says (#192): when every
        such sentence was heard in this lesson, the one said fewest times (a heard line may repeat; it is not offered as
        «make a sentence»). The exercise holds the pattern and its fillers, never the phrase. None when no filler is left."""
        gen = self.generate(pattern, exclude=exclude, met_fills=True)
        if gen is None:
            return None
        gender, target = self._filled(gen.construction, gen.fills, form=gen.form)
        if self.ask_cap and self.ask_count is not None and self.ask_count(target) >= self.ask_cap:
            return None  # #336: that sentence has been asked as often as a pattern's sentence may be: another word's practice does not take it again
        self.used_combos.add(gen.key)
        stage, cue = self.sentence_cue(gender, gen.construction, gen.fills, gen.meaning, gen.form)
        ex = sc.new_exercise("recall", stage, list(gen.item_ids), f"{stage}: {target}")
        self._narr(sc, ex, cue)
        self._answer_pause(sc, ex, target, pattern, generative=False)
        self._answer(sc, ex, target, speaker=VOICE_OF[gender or "f"])
        self._gap(sc, ex)
        return ex

    def homes_of(self, item: Item) -> list[tuple[Item, str]]:
        """The available constructions with a slot that takes ``item`` by its tags, with the slot (#326)."""
        return [
            (c, slot) for c in self.cur.items
            if c.kind == "construction" and self._frame_available(c.id)
            for slot, tag in c.slots.items() if tag in item.tags
        ]

    def recombine_status(self, item: Item, met_fills: bool = False) -> str:
        """Whether a recombine exercise for ``item`` could make a sentence now: "novel" (one
        not yet heard this lesson), "heard" (only already-presented sentences are possible)
        or "impossible" (no known fills at all, or a plain number, which is never moved to a new sentence: #439 step 1a). No side effects: the
        generator's random state is restored."""
        if item.kind != "construction" and plain_number(item, self.cur):
            return "impossible"
        state = self.rng.getstate()
        try:
            def gen(it: Item, avoid_heard: bool = False) -> Generated | None:
                if it.kind == "construction":
                    return self.generate(it, avoid_heard=avoid_heard, met_fills=met_fills, forms=True)
                return self.generate_with(it, avoid_heard=avoid_heard, forms=True)

            if item.kind == "construction" and self.construction_full(item):
                return "heard"
            if gen(item, avoid_heard=True) is not None:
                return "novel"
            return "heard" if gen(item) is not None else "impossible"
        finally:
            self.rng.setstate(state)

    def _recall_transform(self, sc: Script, item: Item, stage: str) -> Exercise:
        ex = sc.new_exercise("recall", stage, [item.id], f"{stage}: {item.meaning}")
        exm = self._pick_example(item)
        self._transform_prompt(sc, ex, item, exm, hint=(stage == "hinted"))
        self._gap(sc, ex)
        return ex

    def _transform_prompt(self, sc: Script, ex: Exercise, item: Item, exm: TransformExample, hint: bool = False) -> None:
        """When the example's words follow the speaker's gender, alternate forms like any
        gendered item: the source in that voice, and — only when the learner's own answer
        changes («Ég var þreyttur í gær.») — an announcement and the answer in that voice.
        A result about someone else («Hún er glöð.») stays as it is.
        The instruction is narrated in full under the cap of any situation (``situation_rank``:
        ``SITUATION_FULL_MAX`` times a lesson; lesson 31 narrated «Say it more politely, as a
        question:» 9 times, G12), then «Same change:» only when the exercise just before was the same
        transform. After any other exercise the instruction is said in full again: lesson 43 heard «Same
        change:» six times, between other tasks and once four minutes after the last transform, and «égをhunに»
        was too much to keep in mind; after another transform it would name the wrong change."""
        gender = self.speaker_gender(item, gendered=bool(exm.source_m or exm.result_m))
        man = gender == "m"
        source = exm.source_m if man and exm.source_m else exm.source
        result = exm.result_m if man and exm.result_m else exm.result
        answer_gender = gender if exm.result_m else None
        before = sc.exercises[-2].index if len(sc.exercises) >= 2 and sc.exercises[-1] is ex else None
        # an answer drill's instruction names the answer, which differs from pair to pair: never shortened to «Same change:» (review of #506)
        if not item.answers and self.situation_rank(item.instruction) is None and self._last_instruction == item.instruction and self._last_instruction_ex == before:
            self._narr(sc, ex, self._as(answer_gender, self.prompts.get("transform_same")), role="short_instruction")
        else:
            # an answer drill names the answer it asks for (``Item.answers``): «Answer: It costs six hundred krónur.»
            instruction = item.instruction.format(result_meaning=self._m(exm.result_meaning)) if item.answers else item.instruction
            self._narr(sc, ex, self._as(answer_gender, instruction))
            self._narrated(item.instruction, recent=False)
        self._last_instruction, self._last_instruction_ex = item.instruction, ex.index
        self._speak(sc, ex, source, role="source", speaker=VOICE_OF[gender or "f"])
        if hint:
            self._speak(sc, ex, result.split()[0].rstrip(".,?!"), role="hint")
        self._answer_pause(sc, ex, result, item, generative=True, supported=hint)
        self._answer(sc, ex, result, speaker=VOICE_OF[answer_gender or "f"])
        self._examples_said.append(item.id + ":" + exm.source)

    def _pick_example(self, item: Item) -> TransformExample:
        """The pair said least this lesson (a pair shown in the introduction counts), and of pairs said as often, the one said longest ago (G17;
        lesson 31 asked «asking for the same thing more politely» 8 times from 5 pairs: once every pair had come, any could come again, the one just
        asked included). Pairs not said yet are drawn from as before."""
        said = self._examples_said
        uses = {e.source: said.count(item.id + ":" + e.source) for e in item.examples}
        fresh = [e for e in item.examples if not uses[e.source]]
        if fresh:
            return self.rng.choice(fresh)
        last = {key: i for i, key in enumerate(said)}
        return min(item.examples, key=lambda e: (uses[e.source], last[item.id + ":" + e.source]))

    # ------------------------------------------------------------ generation

    def generate(
        self,
        construction: Item,
        *,
        exclude: dict[str, Item] | None = None,
        prefer_unused: bool = True,
        fixed: dict[str, Item] | None = None,
        avoid_heard: bool = False,
        met_fills: bool = False,
        forms: bool = False,
        form: str | None = None,
        shown_as: str | None = None,
    ) -> Generated | None:
        """Fill a construction with words the learner knows; prefer combos not yet used.
        ``fixed`` pins slots to specific fills (a situation's binding). ``avoid_heard`` drops
        combinations whose sentence was already presented this lesson (None if none is left).
        ``met_fills`` also takes words met in an earlier lesson and not failed
        (``_frame_available``), for substitution drills (#151). ``forms`` lets the sentence be
        the construction's negative or question form too, once the note that teaches that form has
        been heard (#171); ``form`` asks for one (None if the construction has none, or it isn't
        taught yet). ``shown_as``: the plain sentence will also be said in this form, so its fills must fit that template too
        (``Curriculum.fits_form``: no reflexive fill where the subject is the person spoken to)."""
        usable = self._frame_available if met_fills else self._available
        options: dict[str, list[Item]] = {}
        for slot, tag in construction.slots.items():
            if fixed and slot in fixed:
                options[slot] = [fixed[slot]]
                continue
            cands = [i for i in self.cur.items_with_tag(tag, construction) if usable(i.id)]
            if exclude and slot in exclude:
                cands = [c for c in cands if c.id != exclude[slot].id]
            if not cands:
                return None
            options[slot] = cands
        slots = list(options)
        combos = self._product(options, slots)
        self.rng.shuffle(combos)
        if shown_as:  # the plain sentence is also to be said in this form (``model_form``): its fills must fit that template too
            combos = [c for c in combos if self.cur.fits_form(construction, c, shown_as)]
            if self.usual is not None:  # the trust check, on the form it will also be said in («Þarftu húfu?»)
                combos = [c for c in combos if all(self.usual(self.cur.resolve_slots(construction, c, g, shown_as)[0]) for g in "fm")]
        taught = self.forms_taught()
        if form:
            if form not in construction.forms or form not in taught or not self.form_modelled(construction, form):
                return None
            order: list[str | None] = [form]
        else:
            offered = [f for f in construction.forms if f in taught and self.form_modelled(construction, f)]
            order = self._form_order([None] + (offered if forms else []))
        for chosen_form in order:
            picks = [(chosen_form, c) for c in combos if self.cur.fits_form(construction, c, chosen_form)]
            if self.usual is not None:  # the trust check: a combination whose sentence has a pair no Icelandic text has is not made, in either voice
                picks = [(f, c) for f, c in picks if all(self.usual(self.cur.resolve_slots(construction, c, g, f)[0]) for g in "fm")]
            if avoid_heard:
                picks = [
                    (f, c) for f, c in picks
                    if not {_norm_utterance(self.cur.resolve_slots(construction, c, g, f)[0]) for g in "fm"} & self.heard
                ]
            if not picks:
                continue
            if prefer_unused:
                unused = [(f, c) for f, c in picks if _combo_key(construction, c, f) not in self.used_combos]
                picks = unused or picks
            if self.recent_answers:  # not the sentence the learner has just said, when another one is possible
                fresh = [
                    (f, c) for f, c in picks
                    if not {_norm_utterance(self.cur.resolve_slots(construction, c, g, f)[0]) for g in "fm"} & set(self.recent_answers)
                ]
                picks = fresh or picks
            if len(picks) > 1 and (self.said or self.ask_count is not None):  # when every combination was used, the one said fewest times (#192)
                def times(pick: tuple[str | None, dict[str, Item]]) -> int:
                    sentences = {self.cur.resolve_slots(construction, pick[1], g, pick[0])[0] for g in "fm"}
                    # #336: the lesson's count of asks of the sentence, by every path (a pattern's own recall does not add to ``said``, a phrase's does)
                    return max(max(self.said.get(_norm_utterance(t), 0), self.ask_count(t) if self.ask_count is not None else 0) for t in sentences)

                counts = [times(p) for p in picks]
                picks = [p for p, n in zip(picks, counts) if n == min(counts)]
            if chosen_form:
                # a form adds variety rather than replacing: when the plain sentence of that combination was heard
                picks = [(f, c) for f, c in picks if _combo_key(construction, c) in self.used_combos] or picks
            fills = picks[0][1]
            target, meaning = self.cur.resolve_slots(construction, fills, form=chosen_form)
            return Generated(construction, fills, target, meaning, chosen_form)
        return None

    def _form_order(self, options: list[str | None]) -> list[str | None]:
        """The forms a generated sentence may take, the one furthest below its share first (#171
        review): the plain sentence is at least half of a lesson's generated sentences and each other
        form at most about a quarter, so the newest form doesn't crowd out the sentences the trip
        needs; a form taught in this lesson takes only ``FORM_EXTRA_NEW`` sentences beyond its
        practice right after the note (``do_forms_practice``)."""
        if len(options) == 1:
            return options
        taught = self.forms_taught()
        share = min(FORM_SHARE, 0.5 / max(1, len(taught)))
        desired = {f: (share if f else 1 - share * len(taught)) for f in options}
        total = sum(self.form_counts.values())
        fresh = {n.teaches for n in self.cur.notes if n.teaches and n.id in self.notes_taught and self.learner.notes_heard.get(n.id, 0) == 0}
        ranked = []
        for f in options:
            if f in fresh and self.form_extra.get(f, 0) >= FORM_EXTRA_NEW:
                continue
            actual = self.form_counts.get(f or "plain", 0) / total if total else 0.0
            if f and total >= FORM_CAP_FROM:
                # the shares this sentence would leave (#180: the plain sentences stay at least half of the
                # lesson's: a cap tested before the sentence let the forms settle at the cap, plain just under half)
                forms_after = (total - self.form_counts.get("plain", 0) + 1) / (total + 1)
                form_after = (self.form_counts.get(f, 0) + 1) / (total + 1)
                if form_after > FORM_HARD_CAP or forms_after > FORM_ALL_HARD_CAP:
                    continue  # at its share: the supply may run short rather than the forms crowd out the plain sentences
            ranked.append((-(desired[f] - actual) + self.rng.random() * 0.01, f))
        return [f for _, f in sorted(ranked, key=lambda t: t[0])] or [None]

    def _number_frame(self, item: Item) -> Item | None:
        """The pattern of a fixed phrase whose one filler is a number, whatever the learner knows (#451 step 3b); None otherwise."""
        if item.kind != "phrase" or not item.instance_of or not item.instance_fill or len(item.instance_fill) != 1 or item.instance_form:
            return None
        pattern = self.cur.by_id.get(item.instance_of)
        own = self.cur.by_id.get(next(iter(item.instance_fill.values())))
        if pattern is None or own is None or len(pattern.slots) != 1 or not (set(own.tags) & NUMBER_TAGS or value_of(own.target) is not None or number_in(own.target)):
            return None
        return pattern

    def _number_frames(self) -> dict[str, frozenset[str]]:
        """Pattern id -> the ids of its frame: the pattern and its number phrases (#451 step 3b)."""
        if self._frames is None:
            frames: dict[str, set[str]] = {}
            for it in self.cur.items:
                if (pattern := self._number_frame(it)) is not None:
                    frames.setdefault(pattern.id, {pattern.id}).add(it.id)
            self._frames = {k: frozenset(v) for k, v in frames.items()}
        return self._frames

    def number_frame_of(self, item: Item) -> Item | None:
        """The pattern whose number frame ``item`` belongs to (the pattern itself, or one of its number phrases); None for any other item."""
        return next((self.cur.by_id[c] for c, ids in self._number_frames().items() if item.id in ids), None)

    def frame_spent(self, sc: Script, c: Item) -> bool:
        """#451 step 3b: the lesson has asked ``c``'s frame (the pattern and its number phrases) ``FRAME_BUDGET`` times: no more of its generated sentences."""
        ids = self._number_frames().get(c.id)
        return bool(ids) and sum(1 for e in sc.exercises if ids & set(e.item_ids)) >= FRAME_BUDGET

    def number_pattern(self, item: Item) -> Item | None:
        """#451 step 3b: the pattern of a fixed phrase whose one filler is a number («Það eru mínus þrjár gráður.» of «Það eru mínus {count} gráður.»), when the
        learner can say it with another number now; None for any other item. Such a phrase is taught whole (§9 "Parts against utterances") and practised
        through its pattern's values (``recall``)."""
        pattern = self._number_frame(item)
        return pattern if pattern is not None and self.combos_available(pattern) >= 2 else None

    def filling_options(self, c: Item) -> list[tuple[dict[str, Item], str, str]]:
        """Every filling of ``c`` by the available fillers: (fills, sentence, meaning) (#336). The combinations ``generate`` allows (``_product``: no two fills
        sharing a word, «Ég ætla að fá mjólk með mjólk.» is not one), so a fallback never picks a sentence the generator would refuse and ``pattern_spent``
        does not wait on one that can never reach the cap."""
        options = {sl: [i for i in self.cur.items_with_tag(tag, c) if self._available(i.id)] for sl, tag in c.slots.items()}
        if not options or any(not p for p in options.values()):
            return []
        out = []
        for fills in self._product(options, list(options))[:60]:
            if not self._usual_fills(c, fills):
                continue  # the trust check, as ``generate`` makes it: a filling whose sentence has a pair no Icelandic text has is no option
            target, meaning = self.cur.resolve_slots(c, fills)
            out.append((fills, target, meaning))
        return out

    def filling_sentences(self, c: Item) -> list[str]:
        """The sentences of ``c`` the learner can be asked now (#336)."""
        return [t for _, t, _ in self.filling_options(c)]

    def combos_available(self, c: Item) -> int:
        """How many different fillings of ``c`` the learner can be asked now (known fillers, or heard this lesson), for every slot together (#336): with one, a
        construction's recalls can only be the same sentence."""
        total = 1
        for slot, tag in c.slots.items():
            total *= sum(1 for i in self.cur.items_with_tag(tag, c) if self._available(i.id))
        return total

    def construction_full(self, c: Item) -> bool:
        """A construction that has had ``CONSTRUCTION_CEILING`` generated sentences this lesson (#180). The
        backstop: it stops a word's sentences, and the pattern's own recombinations, going to that pattern.
        Its introduction and its timed recalls (not generated sentences) are not held to it."""
        return self.construction_counts.get(c.id, 0) >= CONSTRUCTION_CEILING

    def generate_with(self, vocab: Item, avoid_heard: bool = False, forms: bool = False, ceiling: bool = True, avoid: frozenset[str] = frozenset()) -> Generated | None:
        """Find a known construction with a slot that accepts ``vocab`` and fill it.
        ``avoid_heard``: only sentences not yet presented this lesson (None if none is left).
        ``forms``: the construction's negative or question form may do (#171).
        ``avoid``: constructions not to take (#326: a hard word is practised in another pattern than the ones it was in)."""
        homes = []
        for c in self.cur.items:
            if c.kind != "construction" or not self._frame_available(c.id) or c.id in avoid:
                continue
            for slot, tag in c.slots.items():
                if tag in vocab.tags and vocab.id not in c.exclude_fills:  # a named exception holds on this path too: no «Áttu leigubíl?» (#192)
                    homes.append((c, slot))
        if not homes:
            return None
        self.rng.shuffle(homes)
        # rotate (#180): the home with the fewest sentences this lesson first, so a new pattern with many
        # fillers doesn't win most draws; one that is full takes no more (the ceiling, for a word with one home)
        if ceiling:
            homes = [h for h in homes if not self.construction_full(h[0])]
        homes.sort(key=lambda h: self.construction_counts.get(h[0].id, 0))
        fallback = None
        for c, slot in homes:
            gen = self.generate(c, fixed={slot: vocab}, avoid_heard=avoid_heard, forms=forms)
            if gen is None:
                continue
            if gen.key not in self.used_combos:
                return gen
            fallback = fallback or gen
        return fallback

    def _available(self, item_id: str) -> bool:
        """Known, or introduced earlier this lesson: usable as a part of a generated sentence."""
        return self.learner.knows(item_id) or item_id in self.in_lesson

    def _frame_available(self, item_id: str) -> bool:
        """A construction as the frame for recombining a filler (issue #80): available as
        a part, or met in an earlier lesson and not failed at its last report. The
        construction's own review already recombines it with known fills while it is being
        learned; a filler reviewed the same day may use it for the very same sentences.
        Before, «Ég ætla að fá {thing}» met yesterday could not frame «vatn», which was then
        drilled as "say: water" five times in its first lesson."""
        if self._available(item_id):
            return True
        st = self.learner.items.get(item_id)
        return bool(st and st.stage != "intro" and st.last_outcome != "not_recalled")

    def situation_usable(self, item: Item) -> bool:
        """Whether ``item``'s situation can be practised now: every fill it names is available
        ("Ask her if she speaks German." waits until þýsku is known)."""
        return (item.has_situation
                and all(self._available(f.id) for f in self.cur.situation_fills(item).values()))

    @staticmethod
    def _product(options: dict[str, list[Item]], slots: list[str]) -> list[dict[str, Item]]:
        """Every combination of the slots' fills, less those in which two fills share a word (#251 review: «Ég ætla að fá mjólk
        með mjólk.»): a sentence repeating a word of its own is not plausible (§9). Short function words don't count."""
        out: list[dict[str, Item]] = [{}]
        for s in slots:
            out = [{**d, s: it} for d in out for it in options[s]]
        return [c for c in out if not _fills_repeat_a_word(c)]

    # ------------------------------------------------------------------ note

    def _speak_note_text(self, sc: Script, ex: Exercise, text: str) -> None:
        """Narrate ``text``, speaking «...» spans in their own voice (see ``split_note_span``).
        Punctuation-only prose between spans (the "," in "«a», «b»") becomes a beat rather
        than a TTS call of its own.

        Each sentence of the prose is its own narration with a beat after it (#259: an aside read in one breath can't be followed). A sentence ends
        at «. », «? », «! » or «: » followed by a capital letter, or at «。», «！», «？»; «e.g.» and «vedur.is» don't split. A «…» span inside a
        sentence stays inline. The last sentence of the text gets no beat of its own: the caller's closing beat follows."""
        parts = [(i, p.strip()) for i, p in enumerate(NOTE_TARGET_RE.split(text))]
        parts = [(i, p) for i, p in parts if p]
        for n, (i, part) in enumerate(parts):
            last_part = n == len(parts) - 1
            if i % 2:
                lang, display, speech = split_note_span(part)
                self._speak(sc, ex, display, lang=lang, speech_text=speech if speech != display else None)
            elif not any(ch.isalnum() for ch in part):
                self._beat(sc, ex)
            else:
                sentences = [s for s in _SENTENCE_BREAK.split(part) if s.strip()]
                for k, sentence in enumerate(sentences):
                    if not any(ch.isalnum() for ch in sentence):
                        self._beat(sc, ex)  # a lone «.» left over from a span's end is a breath, not a sentence to narrate (#198 review)
                        continue
                    self._narr(sc, ex, sentence.strip())
                    if k < len(sentences) - 1 or (not last_part and _SENTENCE_END.search(sentence)):
                        self._beat(sc, ex)  # the sentence is over: a breath before the next (a sentence going on into a span gets none)

    def note(self, sc: Script, note: Note) -> Exercise:
        """An aside, no retrieval, bookended so it isn't mistaken for the next exercise. A
        milestone gets its own framing: it is part of the lesson, not a detour."""
        ex = sc.new_exercise("note", None, list(note.items), f"note: {note.id}")
        milestone = note.milestone or note.teaches
        if milestone:
            self._frame(sc, ex, self.prompts.get("milestone_intro"))
        else:
            self._instruct(sc, ex, "aside", frame=True)  # #429 step 7: «Smá útúrdúr.» once taught; before, «A quick aside.» as always
        self._speak_note_text(sc, ex, note.text)
        if note.parts:
            self._beat(sc, ex)
            self._lead_instruct(sc, ex, "note_pieces", "repeat")
            for k, group in enumerate(note.parts):
                if k:
                    self._beat(sc, ex)
                if note.parts_lead:  # what this group builds (lesson 46: «ur», «pottur», «inn», «urinn», «potturinn» in a row was hard to follow)
                    self._speak_note_text(sc, ex, note.parts_lead[k])
                for piece in group:  # built up piece by piece, each once, slowly, then the learner's repeat: as a hard word's split (``_slow_model``)
                    self._speak(sc, ex, piece, speaker="native_a", rate=self.timing.slow_rate)
                    self._repeat_pause(sc, ex, piece)
                self._instruct(sc, ex, "natural")  # the group's whole form, as the lesson says it
                self._speak(sc, ex, group[-1], speaker="native_a")
                self._repeat_pause(sc, ex, group[-1])
        self._beat(sc, ex)
        if milestone:
            self._narr(sc, ex, self.prompts.get("milestone_end"))
        else:
            self._instruct(sc, ex, "aside_end", role="aside_end")  # #429 step 7: «Aftur að efninu.» once taught, as «Aftur að tala.» ends a listening task
        self._gap(sc, ex)
        return ex

    # ---------------------------------------------------------------- connect

    def connect(self, sc: Script, items: list[Item]) -> Exercise:
        """Two already-known items in one exercise, used for an arc's connected use and to
        break a drill streak.

        If ``items[1]`` has a bridge written for ``items[0]`` (``partner_cue_after``), this is
        an ``exchange``: one scene, with the partner's line spoken between the two answers.
        Otherwise there is no relation to show, so it is presented as mixed review (stage
        ``recombine``): two independent situations, framed as review and joined by a neutral
        transition, never as a connection or a continuation."""
        first, second = items[0], items[1]
        ids = [first.id, second.id]
        bridged = bool(second.partner_cue) and second.partner_cue_after == first.id
        # the partner speaks in the voice the narration's he/she implies; the learner's model
        # answers take the other voice, so the two sides never sound alike — and words that
        # follow the speaker's gender take that voice's form, announced
        partner = second.partner_cue_speaker if bridged else "native_b"
        learner_voice = _other_voice(partner)
        first_gender, first_target, first_meaning = self._connect_turn(first, learner_voice)
        second_gender, second_target, second_meaning = self._connect_turn(second, learner_voice)
        label = f"connect: {first.id}+{second.id}" if bridged else f"mixed review: {first.id}+{second.id}"
        ex = sc.new_exercise("connect", "exchange" if bridged else "recombine", ids, label)
        if bridged or not self._mixed_review_said:
            self._narr(sc, ex, self.prompts.get("connect_intro" if bridged else "mixed_review_intro"))
            self._beat(sc, ex)
            self._mixed_review_said = self._mixed_review_said or not bridged
        # a bridge's own scene replaces the items' standalone situations
        self._narr(sc, ex, self._as(first_gender, second.partner_cue_setup if bridged else self._cue(first, first_meaning)))  # type: ignore[arg-type]
        self._answer_pause(sc, ex, first_target, first, generative=True)
        self._answer(sc, ex, first_target, speaker=learner_voice)
        self._beat(sc, ex)
        if bridged:
            self._speak_spaced(sc, ex, second.partner_cue, partner, first.slows_partner)
            self._beat(sc, ex)
            if self.translate_partner and self.learner.bridges_heard.get(second.id, 0) < BRIDGE_GLOSS_ENCOUNTERS:
                # early encounters say what the partner said; later ones rely on comprehension
                self._narr(sc, ex, self.prompts.get("dialogue_partner_said", meaning=second.partner_cue_meaning))
                self._beat(sc, ex)
        else:
            self._instruct(sc, ex, "connect_next")  # #429 step 32: «Nú kemur annað.» once taught
        self._narr(sc, ex, self._as(second_gender, second.partner_cue_situation if bridged else self._cue(second, second_meaning)))  # type: ignore[arg-type]
        self._answer_pause(sc, ex, second_target, second, generative=True)
        self._answer(sc, ex, second_target, speaker=learner_voice)
        self._gap(sc, ex)
        return ex

    def _connect_turn(self, item: Item, voice: str) -> tuple[str | None, str, str | None]:
        """(speaker gender or None, spoken target, filled meaning or None) of a ``connect()`` turn
        answered in ``voice``. A construction is filled first, with the fills its situation names
        pinned, since connect() narrates that situation; its meaning is the filled sentence's (#178)."""
        if item.kind != "construction":
            gender = self.speaker_gender(item, voice)
            return gender, self._gendered(item, gender), None
        if not self.situation_usable(item):
            # the planner never pairs such an item; refuse rather than speak an unmet fill
            raise ValueError(f"connect(): {item.id!r}'s situation names a fill the learner doesn't have yet")
        fixed = self.cur.situation_fills(item)
        gen = self.generate(item, fixed=fixed)
        if gen is None:
            fills = {**self.cur.example_fill(item), **fixed}
            return (*self._filled(item, fills, voice), self.cur.resolve_slots(item, fills)[1])
        self.used_combos.add(gen.key)
        return (*self._filled(item, gen.fills, voice), gen.meaning)

    # -------------------------------------------------------------- dialogue

    def dialogue(
        self,
        sc: Script,
        dlg: Dialogue,
        *,
        replay: bool = False,
        max_turns: int | None = None,
        translate: bool | frozenset[int] | set[int] = True,
        listening: frozenset[str] | set[str] = frozenset(),
        heard_turns: frozenset[int] | set[int] = frozenset(),
        heard_play: bool = False,
        turn_items: dict[int, list[str]] | None = None,
        voiced_turns: frozenset[int] | set[int] = frozenset(),
        lead_turns: frozenset[int] | set[int] = frozenset(),
    ) -> Exercise:
        """Play a dialogue; ``max_turns`` lets early encounters stop after a few turns.

        ``listening`` names required items the learner hasn't learned (H8, #149 step 3): their
        turns are heard, not asked for: «Here you say:», the line, what it means. The
        scene carries the meaning; nothing is expected back for them.

        ``heard_play`` (#218 b1, #263): the scene played again as spare time. The partner is heard; a learner line is asked or heard
        by ``heard_turns`` like in any play, and the opening follows from what is asked.

        ``turn_items``: a theme level's turns have literal lines and so no item to name; this maps a turn's index to the items it needs, so the
        exercise names the items it asked (``item_ids``) apart from those of the lines only heard (``heard_ids``, #263).

        ``heard_turns``: indices of the learner's turns heard, not asked (#240, the owner: a line never taught can't be said
        at all, so it is never asked): the cue (the intent) stays, then «Here you say:», the line and its meaning. A
        theme level's turn with an item the learner has never met; the theme exchange's lines are literal, so they have no
        item to name.

        ``voiced_turns`` (#416): among ``heard_turns``, a set reply the learner plainly knows («Takk.», «Já, takk.») in an exchange played
        again: the line is said in the learner's model voice, as the exchange goes, with no cue, no «Here you say:» and no meaning.

        ``lead_turns`` (#427): among ``heard_turns``, a known line that leads into a short exchange cut from a level, the line the partner's
        next line answers: voiced as ``voiced_turns`` are, without their note (it is not a set reply).

        ``translate`` gives the partner's lines their meaning: ``True`` for every turn, or the indices of the turns
        whose lines are heard for the first time (the opener before a turn and the reply after it). Only the
        translation fades (#210). The cue, the intent, plays in every encounter, for every turn: no turn of an exchange
        that goes on drops it (the partner's line never decides the reply)."""
        note_voiced = bool(voiced_turns)
        voiced_turns = frozenset(voiced_turns) | frozenset(lead_turns)
        turns = dlg.turns if max_turns is None else dlg.turns[: max(1, max_turns)]
        ids = [t.expect for t in turns if t.expect] + [r for r in dlg.requires if r not in {t.expect for t in turns}]
        label = ("heard: " if heard_play else "dialogue: ") + dlg.id + ("" if len(turns) == len(dlg.turns) else f" ({len(turns)}/{len(dlg.turns)} turns)")
        if dlg.variant:
            label += f" [lines {dlg.variant}]"
        heard_ids: list[str] = []
        for k, its in (turn_items or {}).items():
            if k < len(turns):
                (heard_ids if k in heard_turns else ids).extend(i for i in its if i in self.cur.by_id)
        if turn_items is None and heard_turns:
            # an authored dialogue's turn heard or voiced (#416) names no practice: its items go with the heard ones, unless another turn asks them.
            # A turn's items: the item it expects and its fills, or for a literal line («Nei, takk.») the dialogue's required items whose words are all
            # in it («nei», «takk»; review of #430: «nei» stayed practised)
            def items_of(t) -> set[str]:
                if t.expect:
                    return {t.expect, *t.expect_fill.values()}
                said = {w.lower() for w in WORD.findall(t.expect_text or "")}
                return {
                    r for r in dlg.requires
                    if r in self.cur.by_id and (ws := {w.lower() for w in WORD.findall(self.cur.by_id[r].target)}) and ws <= said
                }
            asked = set().union(*(items_of(t) for k, t in enumerate(turns) if k not in heard_turns))
            only_heard = set().union(*(items_of(t) for k, t in enumerate(turns) if k in heard_turns)) - asked
            heard_ids.extend(i for i in ids if i in only_heard)
            ids = [i for i in ids if i not in only_heard]
        ids = list(dict.fromkeys(ids))
        heard_ids = [i for i in dict.fromkeys(heard_ids) if i not in ids]
        ex = sc.new_exercise("dialogue", "dialogue", ids, label)
        ex.heard_ids = heard_ids
        partner = dlg.partner_speaker
        learner_voice = _other_voice(partner)
        # the switch from drills to a conversation is the biggest change of mode in a lesson
        if listening or heard_play:
            # the framing says what follows (#240, #263): «just hear it» only when nothing is asked of the learner
            if heard_play:
                asked = [k for k in range(len(turns)) if k not in heard_turns]
                new_heard = [k for k in range(len(turns)) if k in heard_turns and k not in voiced_turns]  # a voiced set reply is known, not new (#416)
                key = "listening_intro" if not asked else "listening_intro_known" if not new_heard else "listening_intro_some_asked"
                if voiced_turns and key == "listening_intro_known":
                    # #416 review: what is asked and what is played, said before it starts; once a lesson (#438, lesson 41: three times,
                    # about 19 s), then only «The conversation again.»
                    key = "listening_intro_again" if self.voiced_guide_said else "listening_intro_known_voiced"
                    self.voiced_guide_said = True
            else:
                key = "listening_intro_some_asked" if any(not t.expect or t.expect not in listening for t in turns) else "listening_intro"
            if key in ("listening_intro_known", "listening_intro_again"):
                self._instruct(sc, ex, "listening_intro_known")  # #429 steps 9 and 36: «Samtalið aftur.» once taught, voiced replies or not
            elif key == "listening_intro_known_voiced" and self.command_item("listening_intro_known") is not None:
                # #429 step 36: «Samtalið aftur.», then what is asked and what is played (step 38: in Icelandic once its two sentences are taught)
                self._instruct(sc, ex, "listening_intro_known")
                self._instruct(sc, ex, "dialogue_voiced_note")
            else:
                self._narr(sc, ex, self.prompts.get(key))
        if not heard_play:
            self._narr(sc, ex, self.prompts.get("dialogue_start_part" if dlg.part else "dialogue_start"))  # a scene heard again has the one intro, whichever it is (#272)
        if note_voiced and not (heard_play and key in ("listening_intro_known_voiced", "listening_intro_again")) and not self.voiced_guide_said:
            # #416: the learner answers when told what to say; the short replies are played. #429 step 38: in Icelandic once taught, in a scene
            # heard again; the lesson's own exchange opens on «Nú kemur stutt samtal.» and its setting in the learner's language (step 3)
            if heard_play:
                self._instruct(sc, ex, "dialogue_voiced_note")
            else:
                self._narr(sc, ex, self.prompts.get("dialogue_voiced_note"))
            self.voiced_guide_said = True  # #438: said once a lesson
        self._narr(sc, ex, dlg.setting)
        self._beat(sc, ex)
        lines: list[tuple[str, str, bool]] = []  # (voice, text, said word by word)
        slow_reply = False  # the learner just asked the partner to speak slower (#261)
        for k, turn in enumerate(turns):
            glossed = translate is True or (translate is not False and k in translate)
            if turn.scene:
                self._frame(sc, ex, turn.scene)
            if turn.opener:
                if k > 0 and not turn.scene:
                    self._beat(sc, ex)  # the previous turn's meaning or line has ended: the next opener is a new line (#241 review)
                self._speak_spaced(sc, ex, turn.opener, partner, slow_reply)
                lines.append((partner, turn.opener, slow_reply))
                slow_reply = False
                if glossed and self.translate_partner and turn.opener_meaning:
                    self._beat(sc, ex)
                    self._narr(sc, ex, self.prompts.get("dialogue_partner_said", meaning=turn.opener_meaning))
                else:
                    self._beat_after_partner(sc, ex)
            gender = None
            meaning_text = ""
            if turn.expect:
                item = self.cur.item(turn.expect)
                meaning_text = item.spoken_meaning
                gender = self.speaker_gender(item, learner_voice)
                expected = self._gendered(item, gender)
                if item.kind == "construction":
                    # every spoken part must be a required item (validate() enforces this too)
                    unbound = set(item.slots) - set(turn.expect_fill)
                    if unbound:
                        raise ValueError(f"dialogue {dlg.id!r}: construction turn {item.id!r} leaves slots {sorted(unbound)} unbound")
                    fills = {s: self.cur.by_id[f] for s, f in turn.expect_fill.items()}
                    gender, expected = self._filled(item, fills, learner_voice)
                    meaning_text = self.cur.resolve_slots(item, fills)[1]
            else:
                item = None
                gender = GENDER_OF[learner_voice] if turn.expect_text_m else None
                expected = (turn.expect_text_m if gender == "m" else turn.expect_text) or ""
            line_heard = k in heard_turns or (item is not None and item.id in listening)
            if line_heard and (k not in heard_turns or k in voiced_turns):
                pass  # a listening scene's line, or a known set reply voiced (#416): no task cue, nothing is asked
            else:
                self._narr(sc, ex, self._as(gender, turn.cue))
            if k in voiced_turns and k in heard_turns:
                self._answer(sc, ex, expected, speaker=learner_voice)
            elif line_heard:
                self._instruct(sc, ex, "listening_line", frame=True)  # #429 step 13: «Hér segir maður:» once taught
                self._answer(sc, ex, expected, speaker=learner_voice)
                self._beat(sc, ex)
                if meaning_text:
                    self._narr(sc, ex, self._m(meaning_text))
            else:
                if item is not None:
                    ids = [item.id, *turn.expect_fill.values()]
                else:
                    ids = list((turn_items or {}).get(k, []))
                # a literal line (``expect_text``) made only of words of items the learner has said is those items (#272 review)
                ids, said = self.reply_familiarity(ids, expected, item is None)
                self._reply_pause(sc, ex, expected, item, ids, heard_play or said)
                self._answer(sc, ex, expected, speaker=learner_voice)
            lines.append((learner_voice, expected, False))
            line_items = [item] if item is not None else [self.cur.by_id[i] for i in (turn_items or {}).get(k, []) if i in self.cur.by_id]
            slow_reply = any(i.slows_partner for i in line_items)  # #261: the partner's next line answers a request to speak slower; a theme's literal line asks it through its items
            if turn.partner:
                self._beat_after_partner(sc, ex)  # the learner's line has its beat already (a heard line without a meaning ends on one)
                if turn.partner_scene:
                    self._frame(sc, ex, turn.partner_scene)
                self._speak_spaced(sc, ex, turn.partner, partner, slow_reply)
                lines.append((partner, turn.partner, slow_reply))
                slow_reply = False
                if glossed and self.translate_partner and turn.partner_meaning:
                    self._beat(sc, ex)
                    self._narr(sc, ex, self.prompts.get("dialogue_partner_said", meaning=turn.partner_meaning))
                else:
                    self._beat_after_partner(sc, ex)
        if replay:
            self._gap(sc, ex)
            self._frame(sc, ex, self.prompts.get("dialogue_replay"))
            for who, text, spaced in lines:
                self._speak_spaced(sc, ex, text, who, spaced)
                self._beat(sc, ex)
        if self.close_conversations:
            last = sc.segments[-1] if sc.segments else None
            if not (last is not None and last.type == "pause" and last.exercise == ex.index):
                self._beat(sc, ex)
            # a part of a level says so (lesson 53: «That's the end of the conversation.» after the room number, with the key still to ask for)
            self._narr(sc, ex, self.prompts.get("conversation_part_back" if dlg.part else "conversation_back"), role="conversation_back")
        last = sc.segments[-1] if sc.segments else None
        if last is not None and last.type == "pause" and last.role == "beat" and last.exercise == ex.index:
            sc.segments.pop()  # the exercise gap follows the last line: not a beat and a gap one after the other (#272 review)
        self._gap(sc, ex)
        return ex
