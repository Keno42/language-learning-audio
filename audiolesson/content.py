"""Structured learning material: items, dialogues, curriculum.

Everything the planner works on is one of these objects. Nothing here knows
about audio, voices, or the learner — that keeps the curriculum reusable
across learners and TTS providers.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from itertools import product
from pathlib import Path

from .sounds import split_breaks_a_cluster
from .text import WORD, norm_utterance

KINDS = ("vocab", "phrase", "construction", "transform")
GENDERS = ("masc", "fem", "neut")

_SLOT_RE = re.compile(r"\{(\w+)\}")
# ``{slot:form}`` in a construction's meaning asks for the fill's ``meaning_forms[form]``:
# "I'm {inf:ing}." → "I'm going home."
_FORM_SLOT_RE = re.compile(r"\{(\w+):(\w+)\}")
_WORD_RE = re.compile(r"\w+", re.UNICODE)

# «...» in a note's text is spoken by the target-language voice, not narrated.
NOTE_TARGET_RE = re.compile(r"«([^»]+)»")

# A «...» span may start with a language code for a third language («ja:sate»), and may split
# display text from what the TTS provider receives («ja:sate|さて»), so pronunciation never
# depends on a provider reading a romanization correctly.
NOTE_LANG_PREFIX_RE = re.compile(r"^([a-z]{2,3}):\s*(.+)$", re.DOTALL)


def split_note_span(span: str) -> tuple[str | None, str, str]:
    """Split a «...» span into (language code or None, display text, speech text).

    ``"Halló"`` → ``(None, "Halló", "Halló")``; ``"ja:onigiri"`` → ``("ja", "onigiri",
    "onigiri")``; ``"ja:sate|さて"`` → ``("ja", "sate", "さて")``.
    """
    m = NOTE_LANG_PREFIX_RE.match(span)
    if not m:
        return (None, span, span)
    lang, rest = m.group(1), m.group(2)
    display, _, speech = rest.partition("|")
    return (lang, display, speech or display)

# Romanized Japanese left outside «ja:…» markup is read by the English voice (#219). A word is flagged when it is made only
# of Japanese morae AND has a mark English rarely has: a macron, tsu/shi/chi/fu/ji, an ending -masu/-desu/-shita, or "gozai".
_MORA = r"(?:(?:tch|ssh|kk|ss|tt|pp|ch|sh|ts|[kgszjtdnhfbpmrw]y?|y)?[aiueoāīūēō]|n(?![aiueoyāīūēō]))"
_JAPANESE_WORD_RE = re.compile(rf"^(?:{_MORA})+$")
_JAPANESE_MARK_RE = re.compile(r"[āīūēō]|tsu|shi|chi|fu|ji|(?:masu|desu|shita)$|gozai")
_ROMAJI_WORD_RE = re.compile(r"[A-Za-zāīūēōĀĪŪĒŌ]+")
# English words that look Japanese, each with its reason; an item's English `meaning` is where they turn up.
ROMAJI_ALLOWED = {
    "fun": "English",
    "machine": "English",
    "chinese": "English (the language)",
    "sushi": "English loanword; the English voice says it as English does",
}


# Known romanized Japanese the mark heuristic cannot see (plain morae: no macron, tsu/shi/chi/fu/ji…). A word here fails wherever
# it appears unmarked; add the next one a note about Japan tempts (#219). Exact words only: «onsens» passes. Words English has
# taken in (futon, tatami, ramen) are left out on purpose: the English voice says them acceptably.
ROMAJI_DENIED = frozenset({
    "genkan", "keigo", "onsen", "sento", "natto", "ryokan", "kanpai", "izakaya", "konbini", "omiyage", "shinkansen",
    "onigiri", "ojama", "arigato", "sumimasen", "okaeri", "tadaima", "itterasshai", "ittekimasu", "yoroshiku",
    "otsukaresama", "senpai", "kohai", "yukata", "obon", "matsuri",
})


def unmarked_japanese(text: str) -> list[str]:
    """Words of ``text`` that look like romanized Japanese, outside «…» spans (which carry their own language)."""
    out = []
    for w in _ROMAJI_WORD_RE.findall(NOTE_TARGET_RE.sub("", text)):
        w = w.lower()
        if w in ROMAJI_DENIED or (len(w) > 2 and w not in ROMAJI_ALLOWED and _JAPANESE_WORD_RE.match(w) and _JAPANESE_MARK_RE.search(w)):
            out.append(w)
    return out


# A run of vowels approximates one syllable. Used only to judge whether a single word is long
# enough for extra practice (``Item.is_hard``), never to split it.
_VOWEL_RUN_RE = re.compile(r"[aáàâäæeéèêëiíîïoóôöœuúùûüyýÿ]+", re.IGNORECASE)


@dataclass
class TransformExample:
    """One before/after pair for a grammatical transformation."""

    source: str
    source_meaning: str
    result: str
    result_meaning: str
    # the man's forms when the words follow the speaker's gender («Ég er þreyttur.»); a
    # side whose words don't change (the listener, "she") stays empty
    source_m: str = ""
    result_m: str = ""


@dataclass
class Item:
    id: str
    kind: str
    target: str
    meaning: str
    components: list[str] = field(default_factory=list)
    prereqs: list[str] = field(default_factory=list)
    difficulty: int = 2  # 1 (trivial) .. 5 (hard to say / remember)
    tags: list[str] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)
    situation: str | None = None  # known-language cue for situational recall
    # alternative cues, rotated on repeat retrieval; override ``situation`` when non-empty
    situations: list[str] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)  # other acceptable answers; a construction's take its slots («Hún er {hour}.»), filled as its sentence is
    pronunciation_notes: str = ""
    chunks: list[str] | None = None  # backward-build chunks, shortest first
    set_reply: bool = False  # #416: a set reply («Takk.», «Já, takk.», «Nei.»): once learned, voiced rather than asked in an exchange played again (``Planner.known_set_reply``)
    sounds_familiar: bool = False  # a loanword or a name said much as in English or Japanese («latte», «Tókýó»): no slow, split model, whatever its letters (lesson 35)
    syllables: list[str] | None = None  # #212: a hard-to-say word cut into syllables, authored (never guessed), spoken slowly one at a time at its introduction
    word_syllables: dict[str, list[str]] | None = None  # #337: a phrase's hard words cut into syllables, authored: word (lower case) -> pieces; said slowly once at the phrase's introduction and when the phrase is reported hard. A vocab item of two words or more takes it too («í fyrramálið», #439 step 4)
    slots: dict[str, str] = field(default_factory=dict)  # construction: slot -> required tag
    example: dict[str, str] = field(default_factory=dict)  # construction: slot -> item id
    # construction: slot -> the fill its situation names ("Ask her if she speaks English." only fits
    # «Talar þú ensku?»). Exercises that narrate the situation use it; others generate freely.
    situation_fill: dict[str, str] = field(default_factory=dict)
    # slot filler: other known-language renderings of ``meaning`` ("go home" / "going home"),
    # requested by a construction's ``{slot:form}``; the target-language fill never changes.
    # ``in_sentence`` replaces ``meaning`` for a plain ``{slot}``, so a recall disambiguator
    # ("English (the language)") stays out of sentence prompts.
    meaning_forms: dict[str, str] = field(default_factory=dict)
    # what the instructor says for ``meaning`` when it names the item alone ("Say: …"): a
    # recall disambiguator written in brackets («eggs (after 'allergic to')», «本（〜は・〜が）»)
    # reads as a note on the page but is spoken verbatim, so the spoken form folds it into
    # natural speech ("eggs, as in: I'm allergic to eggs", «本が»). Per language (``meaning_spoken_ja``), never
    # borrowed from another: without one the plain ``meaning`` is spoken. The transcript's
    # written glosses keep ``meaning``.
    meaning_spoken: str = ""
    instruction: str = ""  # transform: known-language instruction, e.g. "Make it negative:"
    # construction (#270): why a noun takes another form in this frame, in the learner's language, said once a lesson after the form is
    # named against the one the learner knows («This form comes after «leita að».»). Names the words that decide, never the translation
    form_reason: str = ""
    # a phrase or a chunk that holds a noun in a form other than its basic word, when the noun has no item of its own (#439 step 3; lessons 52
    # and 54: «nafninu» in «Á nafninu Yuki.», «mánudaginn» in «á mánudaginn»): ``form_base`` is the basic word («nafn», «mánudagur»), ``form_word``
    # the word of the target that changed (the target itself when it is one word). The introduction names the form against its basic word, then says
    # ``form_reason`` once a lesson: which form it is and the words that decide it
    form_word: str = ""
    form_base: str = ""
    # #548 step 2 (the owner, 2026-11-20: the «why» of a form in text, not in the audio): a word of the target in another form than its basic word,
    # and the anchor frame whose noun takes the same form («um» → «um bankann», «frá» → «frá bankanum», «til» → «til bankans»: ``CASE_FRAMES``).
    # The bot's card shows the day's forms beside the frames; nothing is said in the lesson. A form its verb or a fixed phrase sets is named the same
    # way: the pointer is the form's look-alike, not its reason
    like: dict[str, str] = field(default_factory=dict)
    # #548, the form its verb sets (the owner, 2026-11-20: the «why» in text): one line for the bot's card where no anchor frame explains the form
    # («Fluginu er seinkað.»: «seinka» puts what is delayed in this form; «Mér er kalt.»: the one who feels is «mér»). Never said in the lesson
    form_why: str = ""
    # #627: the item's own words in the learner's language where they differ from its meaning («Ég hef það gott.»: "I have it good" for "I'm
    # doing well"). Authored, never built from the words' glosses; a candidate until a fluent reader checks it (#209). The introduction says it
    # once after the first model, and the written review shows it with the answer, not before it: before, it would give the answer away
    literal: str = ""
    # #657 (the owner: «I need the literal hint when there is more than one possible similar answer»): a group of items whose English another
    # of them could answer («I'm doing well.», «I'm OK.», «I feel unwell.»). Asked while the learner knows another of its group, an item with a
    # ``literal`` gets it with the cue, in the lesson and in the written review
    look_alike: str = ""
    # #439 step 1b: the noun (its ``noun`` key) a form of 1–4 in this phrase, or in this construction's sentences, agrees with («midi» for «Tvo miða,
    # takk.»): a line that names it is one the lesson can set beside a line of another gender, so the form is practised as the noun's choice
    counts: str = ""
    # #439 step 2: a gendered line's word said of him and of her ({"m": "Hann er svangur.", "f": "Hún er svöng."}), with their meanings
    # (``said_of_meaning``, per language): a lesson sets the two side by side, so the form is practised as the person's choice, not only the speaker's
    said_of: dict[str, str] = field(default_factory=dict)
    # #429 (the long run): the instructor's instruction this phrase says in the target language, by its phrasing key («repeat» for «Endurtaktu.»):
    # once taught it replaces the instruction, said in a native voice, with the instruction after it in the lesson that teaches it and the next
    # (``Builder.command_support``)
    command: str = ""
    # #429, lesson 75's remark («too long: split it»): a taught instruction is one sentence. One of several sentences names them here, in order
    # (items: an instruction taught alone, or a line the learner has, such as the question «Hvað kostar þetta?»); it is never taught whole and is
    # said once the learner has each of them (``Planner.next_command``, ``Builder.command_item``). Its target is its parts' targets joined.
    made_of: list[str] = field(default_factory=list)
    said_of_meaning: dict[str, str] = field(default_factory=dict)
    # #528 step 1 (the owner, 2026-11-12: «I want to feel a coach who makes me choose the right verb form»): a sentence the learner says with
    # «ég», said with other subjects. ``subjects_base`` is the «ég» sentence («Ég fer á morgun.»; for a pattern, one of its sentences),
    # ``subjects`` the same sentence for ``we`` / ``she`` / ``he`` / ``you`` / ``they`` («Við förum á morgun.»), ``subjects_meaning`` what each
    # means (per language), ``subject_verbs`` the verb's form for ``i`` and for each subject («fer», «förum»). A lesson sets them side by side
    # and asks each: the verb is practised as the subject's choice
    subjects_base: str = ""
    subjects: dict[str, str] = field(default_factory=dict)
    subjects_meaning: dict[str, str] = field(default_factory=dict)
    subject_verbs: dict[str, str] = field(default_factory=dict)
    examples: list[TransformExample] = field(default_factory=list)  # transform pairs
    # transform: each result answers its source (a question and its answer, «Hvað kostar kaffi?» → «Það kostar sex hundruð krónur.»), so the pairs are
    # introduced as a question and its answer, not «becomes», and ``instruction`` may name the answer's meaning as ``{result_meaning}`` (draft of lesson 52:
    # «Hvað kostar … ?» «becomes» «Það kostar þúsund krónur.» for coffee, tea, beer and «this», asked five times)
    answers: bool = False
    order: int = 0
    gender: str | None = None  # noun's grammatical gender ("masc" | "fem" | "neut"), for agreement
    # #270, a noun is one entry whose forms are items: ``noun`` names the noun this item is a form of, ``form`` which form («nom», «acc», «dat», «nom_def»,
    # «pl»…), ``noun_base`` the basic word when no item carries it («kaka» for «köku»). Each form keeps its own item id, so the learner's state is per
    # form and an old id resolves to its noun and form without a mapping to migrate (``Curriculum.noun_form``).
    noun: str = ""
    form: str = ""
    noun_base: str = ""
    # construction: {slot} -> {"from": controlling slot, <gender>: surface form, ...}. Never
    # filled by picking an item; its text follows the gender of the ``from`` slot's fill, so
    # "{adj} {noun}." generates «Góður bíll.» / «Góð bók.» / «Gott hús.».
    agreement: dict[str, dict[str, str]] = field(default_factory=dict)
    # an adjective-like item whose surface form follows the gender of the noun it is said of (#158): the forms for
    # the genders other than the stored one («blár» → fem «blá», neut «blátt»). A construction's agreement rule
    # {"from": noun slot, "fills": true} puts the form of this slot's own fill into the sentence.
    gender_forms: dict[str, str] = field(default_factory=dict)
    # An authored bridge: the partner line spoken after item ``partner_cue_after`` and before
    # this item, so "A → partner_cue → this" reads as one real exchange. Set both or neither.
    partner_cue: str = ""
    partner_cue_after: str = ""
    # #261: saying this makes the partner slow down: the partner's next line is spoken word by word with gaps (``Builder._speak_spaced``)
    slows_partner: bool = False
    # The bridge's scene, required with ``partner_cue``: ``setup`` replaces A's situation,
    # ``meaning`` says what the partner said (narrated only on the first encounters, see
    # LearnerState.bridges_heard), ``situation`` replaces this item's situation.
    partner_cue_setup: str = ""
    # who speaks ``partner_cue``: match the narration's he/she. Every profile voices native_a
    # female and native_b male; the learner's model answers take the other voice
    partner_cue_speaker: str = "native_b"
    # what a man says when the words follow the speaker's gender («Ég er seinn.» for «Ég er
    # sein.»). ``target`` is the woman's form; lessons practise both and announce which one
    target_m: str = ""
    partner_cue_meaning: str = ""
    partner_cue_situation: str = ""
    # G12 (lesson 13 feedback): the item whose line the partner says to prompt this one
    # («Hvaðan ert þú?» for «Ég er frá Japan.»). Once that line is known (or was introduced
    # earlier in the lesson) it is this item's situation cue, said by the partner with no
    # English narration; until then the authored ``situation`` is narrated as before.
    prompt_by: str = ""
    # §9 "Repetition" (G14): the item this one is a near form of: another case of a noun
    # («bankanum» for «bankinn»), another gender of an adjective («góð» for «gott»). When a lesson has
    # run out of other material, such a variant of something the learner knows (or met earlier
    # that lesson) may be introduced beyond the lesson's new-item limit, to fill the time with
    # something close to what they can already say rather than with the same words again.
    variant_of: str = ""
    # #192 / #149 step 2: a fixed phrase that is one instance of a pattern («Þrjá miða, takk.» of «{count} miða, takk.»):
    # the construction and the fills that make it. Once the pattern is known, the phrase's later practice in a lesson is
    # another sentence of the pattern with other fillers, credited to the pattern and its fillers, never to the phrase.
    instance_of: str = ""
    instance_fill: dict[str, str] = field(default_factory=dict)
    # #280: the phrase is the pattern's own ``negative`` / ``question`` form filled this way («Er þetta hættulegt?» of «Er þetta {adj}?»): it is introduced
    # lightly as that form once the plain sentence is known or taught earlier in the lesson, and costs as a form
    instance_form: str = ""
    not_instance: bool = False  # #333: the phrase says what a pattern says by coincidence of text, not by meaning («Ertu með regnhlíf?» is not «Ertu með {condition}?» of an illness): `validate` does not ask for a link
    # A construction: fills (item ids) that its generated sentences never take although their tags fit a slot: a named
    # exception to the tags («Áttu leigubíl?» is not said; the tags explain nine cases in ten, #192, §9 "Good enough
    # overall"). Not a tagging scheme: an authored fill (example, situation_fill, instance_fill) is still used.
    exclude_fills: list[str] = field(default_factory=list)
    # A fill whose pronoun refers back to the subject («hvíla mig»: rest myself). Said by the learner about themself, it goes only into a template whose
    # subject is «ég»: «Viltu hvíla mig?» would be "do you want to rest me?" (lesson 31 on the replay of the lesson-30 export). The learner is not taught
    # the other person's form («hvíla þig»), so the sentence is not made rather than changed.
    reflexive: bool = False
    # A construction: its templates whose subject is the person spoken to («Viltu {inf}?», the question «Ætlarðu að {inf}?»), by form: "plain",
    # "negative", "question". A ``reflexive`` fill never goes into them, and a fill with a man's form agrees there with the person spoken to, not
    # with the speaker («Ertu þreytt?» asks a woman): no speaker's form is named for it (``speaker_agrees``).
    addressee: list[str] = field(default_factory=list)
    # A construction: the scene check (owner, 2026-10-16): a fill whose sentence has a scene the learner can picture, with that scene in one line («It's
    # raining and your friend suggests a walk.»), used as the cue when the sentence is asked. Read from the curriculum's ``[scenes.<pattern>]`` tables
    # (``95-scenes.toml``), where ``false`` adds the fill to ``exclude_fills``: every verdict on a pattern's sentences in one place.
    # ``pattern_scene``: the table's line for the whole pattern (key ``"*"``), for every fill without a line of its own, when the scene does not depend on
    # the fill («Your friend asks what time it is.» for every hour): one line, not a copy per fill (review of #361).
    fill_scenes: dict[str, str] = field(default_factory=dict)
    pattern_scene: str = ""
    scene_verdicts: set[str] = field(default_factory=set)  # the fills the scene check has judged (a scene or false), whatever the learner's language; "*": a pattern line
    # A construction: what a learner can listen for in a sentence of it (#248): each probe is {kind, answer, meanings} where ``answer`` is
    # the part of the sentence that carries the information, written with the construction's slots («{count} þúsund krónur»), and
    # ``meanings`` its meaning per known language, with the same slots. The kind (price, time, count, place) picks the question.
    # Never inferred from a slot's name: «Hvenær opnar {place}?» has no time in it to listen for.
    information_probes: list[dict] = field(default_factory=list)
    # A short known-language sentence the word is said in («This is good.» for «gott»): the recall
    # prompt after its introduction says «Say: good, as in: This is good.», so the answer is the
    # form that sentence takes rather than any of the word's family (gott, góður, góðan…).
    context: str = ""
    # §9 "Repetition" / #171: a construction's other forms, authored (never derived): the negative
    # («Það er ekki {weather}.») and the yes/no question («Er {weather}?»), each a target template
    # with the construction's slots and a meaning. They are used in generated sentences only
    # once the note that teaches them (``Note.teaches``) has been heard.
    # A light review (#171, owner): once the learner knows this construction and it isn't open, this
    # many sentences of it come in every lesson, spread over the time, with the fillers changing. Not a
    # drill: a construction that is core to what a traveller says (asking permission, saying what you
    # will do) stays in the ear. The first lesson and a failure get the usual practice instead.
    refresh: int = 0
    negative: str = ""
    negative_meaning: str = ""
    question: str = ""
    question_meaning: str = ""

    # ---- derived helpers -------------------------------------------------

    @property
    def spoken_meaning(self) -> str:
        """``meaning`` as the instructor says it when naming the item alone."""
        return self.meaning_spoken or self.meaning

    @property
    def cue_meaning(self) -> str:
        """The meaning a recall cue says: with a ``context`` sentence, the word as it is in that sentence (``meaning_forms`` ``in_sentence``:
        «skyr», not «skyr, the Icelandic dairy»), since the context says what it is; else ``spoken_meaning``."""
        return (self.meaning_forms.get("in_sentence") if self.context else None) or self.spoken_meaning

    @property
    def slot_names(self) -> list[str]:
        return _SLOT_RE.findall(self.target)

    def form_templates(self, form: str | None) -> tuple[str, str]:
        """(target, meaning) template of ``form`` ("negative" / "question"); the plain ones for
        None or a form this construction doesn't have."""
        if form == "negative" and self.negative:
            return self.negative, self.negative_meaning
        if form == "question" and self.question:
            return self.question, self.question_meaning
        return self.target, self.meaning

    @property
    def forms(self) -> list[str]:
        """The authored forms besides the plain one."""
        return [f for f, t in (("negative", self.negative), ("question", self.question)) if t]

    @property
    def word_count(self) -> int:
        return len(_WORD_RE.findall(self.target))

    @property
    def has_situation(self) -> bool:
        return bool(self.situations or self.situation)

    def situation_for(self, exposures: int) -> str | None:
        """The situation cue for this exposure: ``situations`` round-robin, else ``situation``."""
        if self.situations:
            return self.situations[exposures % len(self.situations)]
        return self.situation

    def is_hard(self) -> bool:
        """Should the introduction use backward construction?"""
        if self.chunks or self.difficulty >= 4 or self.word_count >= 5:
            return True
        # a single long word (3+ syllable-ish vowel runs) is just as hard to hold in memory
        # as a multi-word phrase, even though word_count alone can't see that
        return self.word_count == 1 and len(_VOWEL_RUN_RE.findall(self.target)) >= 3

    def backward_chunks(self) -> list[str]:
        """Progressively longer tails of the phrase, shortest first ("vel" / "svo vel" /
        "Gjörðu svo vel"), or the authored ``chunks``.

        Splits on words only. A single word is never cut into syllables: a guessed boundary
        can be wrong, and TTS mispronounces fragments out of context.
        """
        if self.chunks:
            return list(self.chunks)
        words = self.target.split()
        if len(words) <= 2:
            return [self.target]
        # 1 word, 2 words, ... but cap at 4 partial steps before the full phrase
        steps = min(len(words) - 1, 4)
        out = [" ".join(words[-n:]) for n in range(1, steps + 1)]
        out.append(self.target)
        return out


@dataclass
class DialogueTurn:
    cue: str  # narrator instruction in the known language
    expect: str | None = None  # item id the learner should produce
    expect_text: str | None = None  # or a literal target-language line
    expect_meaning: str | None = None
    expect_text_m: str | None = None  # the man's form of ``expect_text`` when the words follow the speaker's gender
    partner: str | None = None  # what the other speaker says after the learner
    partner_meaning: str | None = None
    opener: str | None = None  # partner line spoken *before* the learner's turn
    opener_meaning: str | None = None
    # when ``expect`` is a construction: slot -> item id for every slot, so the learner
    # generates e.g. «Það kostar fimm þúsund krónur.» mid-exchange. The fills count as
    # required items.
    expect_fill: dict[str, str] = field(default_factory=dict)
    # a scene line narrated every time: before the turn's opener (or its cue), and before the partner's reply (#210)
    scene: str = ""
    partner_scene: str = ""


@dataclass
class Dialogue:
    id: str
    setting: str  # narrator, known language
    turns: list[DialogueTurn]
    topics: list[str] = field(default_factory=list)
    partner_speaker: str = "native_b"
    variant: str = ""  # a theme exchange: which variant of each varying partner line is spoken (#134), for the label
    requires: list[str] = field(default_factory=list)  # extra items the expect_text turns rely on
    part: bool = False  # a short exchange cut from a theme level that goes on after it (a hard item's scene line): announced and closed as a part
    # the owner, 2026-11-19 («the "20000 kr is too expensive" dialogue: simple lines, and every time I was fed up»): the theme levels that play this
    # dialogue's scene, with partner lines that vary («pharmacy:1» for «apotek»); once one has played, the fixed script does not return
    superseded_by: list[str] = field(default_factory=list)

    @property
    def required_items(self) -> list[str]:
        out = [t.expect for t in self.turns if t.expect]
        for t in self.turns:
            out += [f for f in t.expect_fill.values() if f not in out]
        for r in self.requires:
            if r not in out:
                out.append(r)
        return out


@dataclass
class Note:
    """A short aside in the learner's language, spoken by the instructor.

    Asides are rationed and placed right after an exercise on one of ``items``.
    A ``milestone`` note names a grammatical pattern: it fires as soon as every one of
    ``items`` has been met, is never used as filler, and is followed by discrimination
    practice. ``«...»`` spans in ``text`` are spoken by the target-language voice.
    """

    id: str
    text: str
    items: list[str] = field(default_factory=list)  # related item ids; they trigger the note
    topics: list[str] = field(default_factory=list)
    milestone: bool = False
    # items a milestone's discrimination practice may use once known; never needed to fire
    transfer_items: list[str] = field(default_factory=list)
    # items the note recommends the learner say: it waits until each is learned or was
    # introduced earlier in the lesson. Mere illustrations need no entry.
    requires: list[str] = field(default_factory=list)
    # #171: "negative" or "question": the note that teaches that form of the constructions. It
    # has no ``items``; it plays once the learner knows two constructions that have the form, and
    # until it has been heard the form is not used in generated sentences.
    teaches: str = ""
    # #198: a note about the contrast between two forms of the same words in its ``items`` («heitur pottur» / «heiti potturinn»). It plays once every one of
    # ``items`` has been met or was introduced earlier in the lesson, and it outranks the other asides on the same items in the notes cap.
    contrast: bool = False
    # #198 (the owner's decision): the pieces the note's endings are built from, in groups; after the text each group is said once, slowly and carefully, piece by
    # piece, the last piece being the whole form («ur», «pottur» / «inn», «urinn», «potturinn»), a beat after each group. Lesson 46: each piece gets the
    # learner's repeat, and each group ends on its whole form at natural speed, as a hard word's split does (``Builder._slow_model``)
    parts: list[list[str]] = field(default_factory=list)
    # lesson 46: one line per group of ``parts``, said before it, naming what the group builds (a run of bare endings is not recognisable by ear)
    parts_lead: list[str] = field(default_factory=list)
    # the background the note's ``text`` assumes («ja»: it compares with Japan or says a Japanese word), and the text said to a learner without it,
    # the same point with no comparison; a note with an audience and no ``text_plain`` is not played to them (``for_background``)
    audience: str = ""
    text_plain: str = ""


@dataclass
class ContrastLine:
    """One sentence of a ``Contrast``: the noun's form in it (``word``), the question that asks for it by its meaning («Where are you going?»), the
    answer («Á flugvöllinn.»), and ``like``: an item the learner knows whose sentence has the same form or the same deciding word («fyrir framan
    hótelið»), said after it as a link to what they have."""

    target: str
    word: str
    ask: str
    answer: str
    like: str = ""


@dataclass
class Contrast:
    """#548 (lesson 58: «the reason a case is chosen is not explained, and no practice nearby uses another case of the same word»; the owner,
    2026-11-16: no case names, «going there and being there change the form», linked to what the learner knows): one noun in two sentences whose
    forms differ, and what changes the form, said in ``lead`` in the learner's language with no grammatical term. ``by``: "meaning" (going there /
    being there, «á flugvöllinn» / «á flugvellinum») or "word" (the verb or preposition before it, «elska fisk» / «ofnæmi fyrir fiski»). It plays
    once every item of ``requires`` is met and not failing (``Planner.form_choice_pool``)."""

    id: str
    lead: str
    lines: list[ContrastLine]
    by: str = "meaning"
    requires: list[str] = field(default_factory=list)
    # #429 step 39: the words a lead of the form «After «leita að», the word changes.» names, in its order, so the lead is said «Orðið breytist á
    # eftir» and the words once taught (``Builder._after_line``); empty for any other lead, which stays in the learner's language
    after: list[str] = field(default_factory=list)


CONTRAST_BY = ("meaning", "word")


@dataclass
class Curriculum:
    name: str
    target_lang: str
    known_lang: str
    items: list[Item]
    dialogues: list[Dialogue]
    level: str = "A1"
    source: str = ""
    notes: list[Note] = field(default_factory=list)
    contrasts: list[Contrast] = field(default_factory=list)  # #548: a noun in two forms and what changes it
    # #548 step 2: the anchor frames (``frames/anchors.toml``), glossed in the known language: {"noun", "lead", "frames": [{"frame", "line",
    # "meaning"}]}; {} for a course without them. Only the bot's card shows them (``Item.like`` points to them); the lessons say nothing
    case_anchors: dict = field(default_factory=dict)
    known_langs: list[str] = field(default_factory=list)  # languages the file carries glosses for
    missing_glosses: list[str] = field(default_factory=list)  # ids without a gloss in the requested known_lang
    # the owner, 2026-11-28: the pairs of neighbouring words looked up in Icelandic texts (``trust/pairs.json``, ``audiolesson.trust``); None for a
    # course without the table. The planner says only lines none of whose pairs is missing from every text (``PlanConfig.trusted``)
    trust: object | None = None
    # site_update_notifier#291: the ids of instruction items a rewording replaced («Markmið dagsins:» → «Þetta lærum við í dag.»). A learner's
    # written-review queue still holds their cards, so ``--instructions off`` withdraws them too (``cli instructions``)
    retired_commands: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.by_id: dict[str, Item] = {i.id: i for i in self.items}
        self.dialogue_by_id: dict[str, Dialogue] = {d.id: d for d in self.dialogues}
        self.note_by_id: dict[str, Note] = {n.id: n for n in self.notes}
        self.nouns: dict[str, dict] = {}  # noun id → {"gender", "base", "forms": {form: item id}} (#270)
        for it in self.items:
            if it.noun:
                entry = self.nouns.setdefault(it.noun, {"gender": it.gender, "base": it.noun_base, "forms": {}})
                entry["base"] = entry["base"] or it.noun_base
                entry["forms"].setdefault(it.form, it.id)

    def noun_form(self, item_id: str) -> tuple[str, str] | None:
        """``(noun, form)`` an item id is a form of, or None: how an old id (a learner file's item state, a review queue's entry) resolves to the noun entry (#270)."""
        it = self.by_id.get(item_id)
        return (it.noun, it.form) if it is not None and it.noun else None

    def item(self, item_id: str) -> Item:
        return self.by_id[item_id]

    @property
    def lesson_review_ids(self) -> frozenset[str]:
        """The item ids a lesson may review, as the pace counts its due items (``LearnerState.due_count``): every item but an instruction, which
        the learner understands when heard and never says; the written review asks what it means (#666)."""
        return frozenset(i.id for i in self.items if not i.command)

    def items_with_tag(self, tag: str, construction: Item | None = None) -> list[Item]:
        """The items with ``tag``; for ``construction``'s slot, without the fills its ``exclude_fills`` names, and without a ``reflexive`` fill when the
        construction's plain template speaks to the other person."""
        skip = construction.exclude_fills if construction is not None else ()
        addressed = construction is not None and "plain" in construction.addressee
        return [i for i in self.items if tag in i.tags and i.id not in skip and not (addressed and i.reflexive)]

    def takes(self, tag: str, construction: Item | None, item: Item) -> bool:
        """``item in self.items_with_tag(tag, construction)``, asked of the item alone. The planner asks it of every pattern of the course whenever it
        looks for a sentence that holds a part; building the list each time (every item of the course read, then compared with the part field by
        field) was more than half of the time a lesson takes to build."""
        own = self.by_id.get(item.id)  # ids are unique (``validate``): the one item of the course that can equal ``item``
        if own is None or not (own is item or own == item) or tag not in own.tags:
            return False
        return construction is None or (own.id not in construction.exclude_fills and not ("plain" in construction.addressee and own.reflexive))

    @staticmethod
    def speaker_agrees(construction: Item, form: str | None = None) -> bool:
        """Whether a fill's man's form in ``construction``'s template of ``form`` follows the speaker («Ég er {state}.»): not in a template whose
        subject is the person spoken to (``addressee``), where it follows that person («Ertu {state}?», to a woman)."""
        return (form or "plain") not in construction.addressee

    @staticmethod
    def fits_form(construction: Item, fills: dict[str, Item], form: str | None) -> bool:
        """Whether ``fills`` may go into ``construction``'s template of ``form``: no ``reflexive`` fill in a template whose subject is the person spoken to."""
        return (form or "plain") not in construction.addressee or not any(f.reflexive for f in fills.values())

    def resolve_alternatives(self, construction: Item, fills: dict[str, Item], speaker: str | None = None) -> list[str]:
        """A construction's other acceptable answers for the sentence ``fills`` make, filled as its target is: «Klukkan er tólf.» → «Hún er tólf.»."""
        return [self.resolve_slots(replace(construction, target=alt), fills, speaker)[0] for alt in construction.alternatives]

    def resolve_slots(self, construction: Item, fills: dict[str, Item], speaker: str | None = None, form: str | None = None) -> tuple[str, str]:
        """Return (target, meaning) with every slot filled from ``fills``; agreement
        placeholders resolve first, from the gender of their ``from`` slot's fill.
        ``speaker="m"`` fills with each fill's man's form (``target_m``) where it has one:
        «Ég er {state}.» → «Ég er glaður.»"""
        target, form_meaning = construction.form_templates(form)
        meaning = construction.spoken_meaning if form_meaning == construction.meaning else form_meaning  # narrated: no recall disambiguator in brackets
        for slot, rule in construction.agreement.items():
            gender = fills[rule["from"]].gender
            if rule.get("fills"):
                # the slot's own fill, in the form its noun's gender takes (#158): «Bíllinn er blár.» / «Bókin er blá.»
                fill = fills[slot]
                target = target.replace("{" + slot + "}", fill.gender_forms.get(gender, fill.target).rstrip("."))
                continue
            target = target.replace("{" + slot + "}", rule[gender])
        for slot, item in fills.items():
            spoken = item.target_m if speaker == "m" and item.target_m else item.target
            target = target.replace("{" + slot + "}", spoken.rstrip("."))
            # #667: a sentence is said aloud, so a fill's recall disambiguator in brackets («my friend (male)») gives way to its spoken form
            plain = item.meaning_spoken if item.meaning_spoken and _UNSPEAKABLE_RE.search(item.meaning) else item.meaning
            meaning = meaning.replace("{" + slot + "}", item.meaning_forms.get("in_sentence", plain).rstrip("."))
            meaning = _FORM_SLOT_RE.sub(
                lambda m: item.meaning_forms.get(m.group(2), plain).rstrip(".") if m.group(1) == slot else m.group(0), meaning
            )
        # a sentence that opens with a slot ("{thing} virkar ekki.") still starts with a capital
        if construction.form_templates(form)[0].startswith("{"):
            target = target[:1].upper() + target[1:]
        if construction.form_templates(form)[1].startswith("{"):
            meaning = meaning[:1].upper() + meaning[1:]
        return target, meaning

    def situation_fills(self, construction: Item) -> dict[str, Item]:
        """The fills a construction's authored situation is bound to, by slot."""
        return {slot: self.by_id[ref] for slot, ref in construction.situation_fill.items()}

    def example_fill(self, construction: Item) -> dict[str, Item]:
        """The author's example fill for a construction, or the first tagged item per slot."""
        fills: dict[str, Item] = {}
        for slot, tag in construction.slots.items():
            if slot in construction.example:
                fills[slot] = self.by_id[construction.example[slot]]
            else:
                candidates = self.items_with_tag(tag, construction)
                if not candidates:
                    raise CurriculumError(f"construction {construction.id!r}: no items tagged {tag!r} for slot {slot!r}")
                fills[slot] = candidates[0]
        return fills

    def topics(self) -> list[str]:
        seen: dict[str, None] = {}
        for i in self.items:
            for t in i.topics:
                seen.setdefault(t, None)
        return list(seen)


INSTRUCTION_MODES = ("gradual", "off", "pending")


def for_instructions(cur: Curriculum, learner, mode: str = "gradual") -> tuple[Curriculum, str, list[str]]:
    """#429 (owner, 2026-11-14): whether the lessons replace their instructions with Icelandic ones, the learner's choice, asked once by the
    bot. ``gradual``: one a lesson (``Planner.next_command``), the English after each in the lesson that teaches it and the next. ``off``: the
    instruction phrases leave the course, so none is taught or said, and their items, kept in the learner's state, are not reviewed (the
    pace counts only the course's items, #526); the bot drops their written-review cards (plan.json ``withdrawn_items``). ``pending``, not
    answered yet: ``off`` for a learner who has met no instruction phrase, ``gradual`` for one who has (the learner the question came after).
    Returns the curriculum the lesson uses, the mode resolved and the ids withdrawn."""
    if mode not in INSTRUCTION_MODES:
        raise ValueError(f"instructions must be one of {', '.join(INSTRUCTION_MODES)}, not {mode!r}")
    commands = [i.id for i in cur.items if i.command]
    if mode == "pending":
        mode = "gradual" if any(learner.has_met(i) for i in commands) else "off"
    if mode == "gradual" or not commands:
        return cur, mode, []
    return replace(cur, items=[i for i in cur.items if not i.command]), mode, commands


def for_background(cur: Curriculum, background: str = "") -> Curriculum:
    """The asides a learner can follow: a note written for a background (``Note.audience``, «ja»: «Treat it like a Japanese bath») plays as
    written to a learner who has it, by ``background`` (``generate --background``) or by the language they learn in (the Japanese text of a
    learner taught in Japanese); to any other learner it plays its ``text_plain``, or not at all. The note keeps its id, so it is heard once."""
    has = {cur.known_lang.split("-")[0], background} - {""}
    notes = []
    for n in cur.notes:
        if not n.audience or n.audience in has:
            notes.append(n)
        elif n.text_plain:
            notes.append(replace(n, text=n.text_plain))
    return replace(cur, notes=notes)


class CurriculumError(ValueError):
    pass


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


PATTERN_SCENE = "*"  # the key of a pattern's own line in [scenes.<pattern>]: not an id any item can have


def scene_sheet(cur: Curriculum, patterns: list[str] | None = None, met: set[str] | None = None, judged: bool = False) -> list[tuple[Item, Item, str, str]]:
    """The scene check's sheet (owner, 2026-10-16; docs/SCENE-REVIEW.md): ``(pattern, fill, sentence, meaning)`` for each fill of a pattern's slots that has no
    verdict yet (``judged``: those with one too), the other slots filled with the authored example. A fill without a verdict of its own in a pattern with a
    pattern line (``scene_covered``) counts as judged: the line was written for every fill. ``patterns``: only these; ``met``: only patterns and fills
    in it (what the learner's lessons can generate now), so the check goes where the lessons are going."""
    rows = []
    for c in cur.items:
        if c.kind != "construction" or not c.slots or (patterns and c.id not in patterns) or (met is not None and c.id not in met):
            continue
        example = cur.example_fill(c)
        seen: set[str] = set()
        for slot, tag in c.slots.items():
            for f in [*cur.items_with_tag(tag, c), *(cur.by_id[x] for x in c.exclude_fills if judged and x in cur.by_id and tag in cur.by_id[x].tags)]:
                if f.id in seen or (met is not None and f.id not in met) or ((f.id in c.scene_verdicts or PATTERN_SCENE in c.scene_verdicts) and not judged):
                    continue
                seen.add(f.id)
                target, meaning = cur.resolve_slots(c, {**example, slot: f})
                rows.append((c, f, target, meaning))
    return rows


def scene_covered(c: Item, fill_id: str) -> bool:
    """Whether a fill takes its pattern's line with no verdict of its own: judged by the pattern line alone, so a fill tagged later is covered without a
    review, as the scene check accepts for a line that does not depend on the fill (LEARNING-DESIGN §9 "The scene check")."""
    return PATTERN_SCENE in c.scene_verdicts and fill_id not in c.scene_verdicts


def said_scene_rows(cur: Curriculum, lines: Iterable[str]) -> list[tuple[str, str, str | None, str, str]]:
    """The scene check on what the lessons say (G6): ``(pattern, fill, form, sentence, meaning)`` for each of ``lines`` (the target-language lines lessons
    said, spoken or as a model answer) that a pattern with slots makes, in its plain form (``form`` None), its negative or its question, once for each fill of
    the sentence with no verdict of its own, in a pattern with no ``"*"`` line (which judges every such fill, ``scene_covered``). Sorted, each once.
    ``scene_sheet`` lists what the patterns can make; this, what lessons said: a word introduced today and the forms included (the replay's sheet)."""
    said = {norm_utterance(t) for t in lines}
    rows: set[tuple[str, str, str | None, str, str]] = set()
    for c in cur.items:
        if c.kind != "construction" or not c.slots or PATTERN_SCENE in c.scene_verdicts:
            continue
        for combo in product(*(cur.items_with_tag(tag, c) for tag in c.slots.values())):
            unjudged = [f.id for f in combo if f.id not in c.scene_verdicts]
            if not unjudged:
                continue
            fills = dict(zip(c.slots, combo))
            for form in (None, *c.forms):
                if not cur.fits_form(c, fills, form):
                    continue
                for speaker in (None, "m"):  # a fill's man's form (``target_m``) is said in a man's voice
                    target, meaning = cur.resolve_slots(c, fills, speaker, form)
                    if norm_utterance(target) in said:
                        rows.update((c.id, f, form, target, meaning) for f in unjudged)
    return sorted(rows, key=lambda r: (r[0], r[1], r[2] or "", r[3]))


def load_curriculum(path: str | Path, known_lang: str | None = None) -> Curriculum:
    """Load one .toml file, or a directory of them (merged in sorted filename order).

    In a directory, exactly one file carries ``[curriculum]``; ``[[items]]`` and
    ``[[dialogues]]`` from every file are concatenated, so a course can be split
    into topic modules (``01-greetings.toml``, ``02-cafe.toml`` …).

    ``known_lang`` selects the learner's language when a file carries glosses for
    several (``meaning_ja``, ``situation_ja``, ``cue_ja`` … next to the primary
    ``meaning``). Items without a gloss in that language are listed in
    ``Curriculum.missing_glosses`` and fall back to the primary text.
    """
    path = Path(path)
    if path.is_dir():
        files = sorted(path.glob("*.toml"))
        if not files:
            raise CurriculumError(f"{path}: no .toml files")
        merged: dict = {"items": [], "dialogues": [], "notes": [], "contrasts": [], "scenes": {}}
        for f in files:
            with f.open("rb") as fh:
                raw = tomllib.load(fh)
            if "curriculum" in raw:
                if "curriculum" in merged:
                    raise CurriculumError(f"{f}: [curriculum] is already defined in another file")
                merged["curriculum"] = raw["curriculum"]
            merged["items"] += raw.get("items", [])
            merged["dialogues"] += raw.get("dialogues", [])
            merged["notes"] += raw.get("notes", [])
            merged["contrasts"] += raw.get("contrasts", [])
            for pattern, verdicts in raw.get("scenes", {}).items():
                if pattern in merged["scenes"]:
                    raise CurriculumError(f"{f}: [scenes.{pattern}] is already defined in another file")
                merged["scenes"][pattern] = verdicts
        if "curriculum" not in merged:
            raise CurriculumError(f"{path}: no file defines [curriculum]")
        cur = curriculum_from_dict(merged, source=str(path), known_lang=known_lang)
        if (anchors := path / "frames" / "anchors.toml").exists():
            cur.case_anchors = load_case_anchors(anchors, cur.known_lang)
        from .trust import load as load_trust  # here: trust lists the course's lines with this module's types

        cur.trust = load_trust(path)
        return cur
    with path.open("rb") as fh:
        raw = tomllib.load(fh)
    return curriculum_from_dict(raw, source=str(path), known_lang=known_lang)


# fields that may carry per-language glosses (``<field>_<lang>``)
_GLOSSED_ITEM = ("meaning", "context", "negative_meaning", "question_meaning", "situation", "situations", "instruction", "meaning_forms", "partner_cue_setup", "partner_cue_meaning", "partner_cue_situation", "form_reason", "said_of_meaning", "subjects_meaning", "form_why", "literal")
_GLOSSED_EXAMPLE = ("source_meaning", "result_meaning")
_GLOSSED_TURN = ("cue", "opener_meaning", "partner_meaning", "expect_meaning", "scene", "partner_scene")
_GLOSSED_DIALOGUE = ("setting",)
_GLOSSED_NOTE = ("text", "parts_lead")
_GLOSSED_CONTRAST = ("lead",)
_GLOSSED_CONTRAST_LINE = ("ask",)
_GLOSSED_META = ("name",)


def _pick_spoken(entry: dict, lang: str | None) -> dict:
    """``meaning_spoken`` is optional per language: the learner's language's own, or none
    (the plain meaning is then spoken). It never mixes languages: a glossed meaning never
    takes the primary language's spoken form (English in a Japanese instruction), and a
    meaning that falls back to the primary language takes its spoken form too."""
    out = {k: v for k, v in entry.items() if not k.startswith("meaning_spoken")}
    key = f"meaning_spoken_{lang}" if lang and f"meaning_{lang}" in entry else "meaning_spoken"
    if key in entry:
        out["meaning_spoken"] = entry[key]
    return out


def _pick_gloss(entry: dict, fields: tuple[str, ...], lang: str | None, langs: list[str], missing: list[str], label: str) -> dict:
    """Return a copy of ``entry`` with ``<field>_<lang>`` promoted to ``<field>`` and all other
    ``<field>_<xx>`` keys dropped. Records which languages appear and what is missing."""
    out = dict(entry)
    for f in fields:
        for key in list(out):
            if key.startswith(f + "_") and key[len(f) + 1 :].isalpha() and len(key) - len(f) - 1 <= 3:
                lang_code = key[len(f) + 1 :]
                if lang_code not in langs:
                    langs.append(lang_code)
                val = out.pop(key)
                if lang and lang_code == lang:
                    out[f] = val
        if lang and f in entry and (f + "_" + lang) not in entry:
            missing.append(f"{label}.{f}")
    return out


def curriculum_from_dict(raw: dict, source: str = "", known_lang: str | None = None) -> Curriculum:
    meta = raw.get("curriculum", {})
    for key in ("name", "target_lang", "known_lang"):
        if key not in meta:
            raise CurriculumError(f"[curriculum] is missing {key!r}")
    lang = None if known_lang in (None, meta["known_lang"]) else known_lang
    langs: list[str] = [meta["known_lang"]]
    missing: list[str] = []
    meta = _pick_gloss(meta, _GLOSSED_META, lang, langs, missing, "curriculum")

    items: list[Item] = []
    for order, entry in enumerate(raw.get("items", [])):
        label = entry.get("id", f"item#{order}")
        glossed = _pick_gloss(_pick_spoken(entry, lang), _GLOSSED_ITEM, lang, langs, missing, label)
        if lang and f"literal_{lang}" not in entry:
            glossed.pop("literal", None)  # #627: literal words in another language than the lesson's are not said: none rather than English in Japanese
        entry = glossed
        if "examples" in entry:
            entry["examples"] = [_pick_gloss(e, _GLOSSED_EXAMPLE, lang, langs, missing, f"{label}.examples") for e in entry["examples"]]
        items.append(_item_from_dict(entry, order))

    dialogues: list[Dialogue] = []
    for entry in raw.get("dialogues", []):
        label = entry.get("id", "dialogue")
        entry = _pick_gloss(entry, _GLOSSED_DIALOGUE, lang, langs, missing, label)
        turns = [DialogueTurn(**_pick_gloss(t, _GLOSSED_TURN, lang, langs, missing, f"{label}.turn")) for t in entry.get("turns", [])]
        dialogues.append(
            Dialogue(
                id=entry["id"],
                setting=entry["setting"],
                turns=turns,
                topics=list(entry.get("topics", [])),
                partner_speaker=entry.get("partner_speaker", "native_b"),
                requires=list(entry.get("requires", [])),
                superseded_by=list(entry.get("superseded_by", [])),
            )
        )

    notes = [Note(**_pick_gloss(n, _GLOSSED_NOTE, lang, langs, missing, n.get("id", "note"))) for n in raw.get("notes", [])]
    for n in notes:
        if n.parts_lead and len(n.parts_lead) != len(n.parts):
            raise CurriculumError(f"note {n.id!r}: parts_lead has {len(n.parts_lead)} lines for {len(n.parts)} groups of parts")
    contrasts = []
    for c in raw.get("contrasts", []):
        label = c.get("id", "contrast")
        c = _pick_gloss(c, _GLOSSED_CONTRAST, lang, langs, missing, label)
        lines = [ContrastLine(**_pick_gloss(ln, _GLOSSED_CONTRAST_LINE, lang, langs, missing, f"{label}.line")) for ln in c.pop("lines", [])]
        contrasts.append(Contrast(lines=lines, **c))
    _apply_scenes(items, raw.get("scenes", {}), lang, meta["known_lang"])

    cur = Curriculum(
        name=meta["name"],
        target_lang=meta["target_lang"],
        known_lang=known_lang or meta["known_lang"],
        level=meta.get("level", "A1"),
        items=items,
        dialogues=dialogues,
        source=source,
        notes=notes,
        contrasts=contrasts,
        known_langs=langs,
        missing_glosses=missing,
        retired_commands=list(meta.get("retired_commands", [])),
    )
    if live := [i for i in cur.retired_commands if i in cur.by_id]:
        raise CurriculumError(f"[curriculum] retired_commands lists items the course still has: {live}")
    validate(cur)
    return cur


def load_case_anchors(path: Path, known_lang: str) -> dict:
    """The anchor frames of #548 step 2 (``frames/anchors.toml``), with the lead and each frame's meaning in ``known_lang`` (``<field>_<lang>``, else
    the English). The frames are the plain line and one per ``CASE_FRAMES``."""
    with path.open("rb") as fh:
        raw = tomllib.load(fh)
    gloss = lambda d, k: d.get(f"{k}_{known_lang}") or d.get(k, "")  # noqa: E731
    frames = [{"frame": f.get("frame", ""), "line": f["line"], "meaning": gloss(f, "meaning")} for f in raw.get("frames", [])]
    if [f["frame"] for f in frames] != ["", *CASE_FRAMES]:
        raise CurriculumError(f"{path}: frames are the plain line, then {CASE_FRAMES}, in that order")
    return {"noun": raw.get("noun", ""), "lead": gloss(raw, "lead"), "frames": frames}


def _apply_scenes(items: list[Item], scenes: dict, lang: str | None, primary: str) -> None:
    """The scene check's verdicts (``[scenes.<pattern>]``: fill id → a scene line, or ``false``): a line goes to the pattern's ``fill_scenes``, ``false`` to its
    ``exclude_fills``; the key ``"*"`` is the pattern's own line (``pattern_scene``), never ``false``. A line is in the curriculum's primary language
    (``primary``), or a table per language (``{ en = "…", ja = "…" }``) read by the learner's language (``_scene_text``); a learner whose language has no line gets no scene, only the meaning, as before. ``validate`` checks that each fill is one of the pattern's."""
    by_id = {i.id: i for i in items}
    for pattern, verdicts in scenes.items():
        item = by_id.get(pattern)
        if item is None or item.kind != "construction" or not isinstance(verdicts, dict):
            raise CurriculumError(f"[scenes.{pattern}] names no construction")
        for fill, verdict in verdicts.items():
            if verdict == "":
                continue  # a line of the sheet left as printed: no verdict yet (docs/SCENE-REVIEW.md)
            if verdict is False:
                if fill == PATTERN_SCENE:
                    raise CurriculumError(f"[scenes.{pattern}] \"*\" is the line for every fill; a sentence nobody would say is false on its own fill")
                if fill not in item.exclude_fills:
                    item.exclude_fills.append(fill)
            elif (text := _scene_text(verdict, lang, primary, f"[scenes.{pattern}] {fill}")) is not None:
                if fill == PATTERN_SCENE:
                    item.pattern_scene = text
                else:
                    item.fill_scenes[fill] = text
            item.scene_verdicts.add(fill)


def _scene_text(verdict, lang: str | None, primary: str, where: str) -> str | None:
    """A scene verdict's line for the learner's language: a plain line is the primary language's; a table per language is read by the learner's language,
    never by its order (review of #352). None when there is no line in it: the meaning alone."""
    if isinstance(verdict, str) and verdict.strip():
        return verdict.strip() if lang is None else None
    if isinstance(verdict, dict) and all(isinstance(v, str) for v in verdict.values()):
        text = verdict.get(lang or primary)
        return text.strip() if text else None
    raise CurriculumError(f"{where}: a scene is a line of text (or one per language), or false")


def _item_from_dict(entry: dict, order: int) -> Item:
    entry = dict(entry)
    examples = [TransformExample(**e) for e in entry.pop("examples", [])]
    kind = entry.get("kind", "phrase")
    if kind not in KINDS:
        raise CurriculumError(f"item {entry.get('id')!r}: unknown kind {kind!r} (expected one of {KINDS})")
    known_fields = set(Item.__dataclass_fields__) - {"fill_scenes", "pattern_scene", "scene_verdicts"}  # the scene check's verdicts live in [scenes.<pattern>], in one place
    unknown = set(entry) - known_fields
    if unknown:
        raise CurriculumError(f"item {entry.get('id')!r}: unknown fields {sorted(unknown)}")
    return Item(order=order, examples=examples, **entry)


# written-only marks: brackets and 〜 read aloud as noise (or «から») by TTS
_UNSPEAKABLE_RE = re.compile(r"[()（）〜～]")
_INSTRUCTION_SENTENCE = re.compile(r"[^.?!]+[.?!]")  # a sentence of an instruction: «Hvað kostar þetta?» and «Hlustaðu og segðu það.» are two
_ANY_SLOT_RE = re.compile(r"\{[^{}]+\}")  # {slot} and {slot:form}
def _slot_names(text: str) -> list[str]:
    """The slots a template names, ignoring a ``:form`` suffix."""
    return [m[1:-1].split(":")[0] for m in _ANY_SLOT_RE.findall(text)]


# #429: the instructor's lines a phrase may say in the target language (their phrasing keys): «Repeat.», «Listen.», «Slowly.», a pick-out's «Listen
# again.»; step 1 after lesson 57: «And at natural speed.», a pick-out's «The answer:», and the ways back «Back to speaking.» and «That's the end
# of the conversation.» (``transitions.WAYS_BACK_SAID``); step 3: a conversation's opening, «Now a short conversation.»
# (``transitions.OPENING_SAID``); step 4: a cue's frame, «Say:» and «How do you say:» (``exercises.cue_frames``); step 5: a cloze's «Complete the
# sentence to say:» and a new item's «Something new.», framed the same way; step 6: the form work's «Say each sentence.» and its way back, «The
# exercise is over.»; step 7: an aside's own lines, «A quick aside.» and «Back to the topic.» (``Builder.note``); step 8: a part's frame
# inside its sentence, «These words are in the sentence:» and «This word is in the sentence:», and a build-up's lead, «Let's begin at the end.»
# (``Builder._lead_instruct``); step 9: a line asked as a use of known words, «From words you know.» (``Builder._intro_from_known``), and a known
# conversation's opening, «The conversation again.» (``Builder.dialogue``); step 10: a pick-out's
# need, «Listen, then answer: How long does this take?» and «Listen, then answer: How much does this cost?» (``listening_tasks._build``); step 11: the next needs, «Listen, then answer: Which number? / At what time? / What is the temperature?»; step 12: a hinted cue's «The first word is:» (``Builder._framed_cue``); step 13: a heard learner line's «Here you say:» (``Builder.dialogue``); step 14: a part's sentence right after its practice, «Use it in a sentence.» (``Builder.lead_line``); step 16: a part of a conversation's opening, «Now part of a conversation.» (``transitions.OPENING_SAID``); step 17: a part's way back, «Enough of this conversation.» (``transitions.WAYS_BACK_SAID``), and a contrast's «Answer now.» (``Builder.contrast_choice``); step 18: the closing's announcement, «Finally, we go over the new material.»
# (``Builder.final_block_announce``), and the goal's lead, «This is what we learn today.» (``Builder._say_goal``); step 19: a catch's «He answers:» / «She answers:», the
# partner's answer to the learner's question (``listening_tasks._build``); step 20: the form work's lead in the goal, «This is what we practise today.»
# (``Builder.goal_form_work``; step 34: a sentence, not a heading), and the closing's «Today's form work again.» (``Builder.subject_again``); step 21: a conversation right after another,
# «Now another short conversation.» (``transitions.OPENING_SAID``); step 22: a cue's lead «Your turn.» (``Builder.lead_line``); step 23: the same cue's
# other lead, «Put it together yourself.» (``Builder.lead_line``); step 24: what the form work is, in the goal after its lead, «A sentence you know, about
# someone else.» (``Builder._say_goal``); step 25: the speaker's form a cue names, «As a man:» / «As a woman:» (``Builder.lead_line``); step 26: the
# opening line of the number choice and of the authored contrast, «One number, different forms: …», «One noun, two forms.» (``Builder._instruct``);
# step 27: the subject choice's opening, «One verb, other subjects: …» (``Builder._instruct``), and its «The verb is «…».» (``Builder._verb_line``);
# step 28: the word a form choice turns on, «With «hún», she:», «With «miða»: «tvo».» (``Builder._with_line``); step 29: a number's changed form,
# «With «miða», «þrír» becomes «þrjá».», said «Með orðinu:» «miða», «þrír» «breytist í» «þrjá» (``Builder._change_line``); step 30: the form a noun
# choice names, «Here it is «bókum».», said «Hér er það» and the form (``Builder._here_line``); step 32: a mixed review's way to its second
# situation, «Now another one.», «Nú kemur annað.» (``Builder.connect``); step 33: the line before a known sentence a new part or pattern is
# taken from, «You know this.», «Þú kannt þetta.» (``Builder.embed``, ``Builder._intro_out_of``, ``Builder._intro_construction``); step 35: the known
# sentence a contrast's line is like, «Like «…».», «Eins og» and the sentence (``Builder._like_line``); step 37: the line before the other sentence a
# new part is heard in, «In another sentence.», «Í annarri setningu.» (``Builder._lead_instruct``); step 38: what a conversation with set replies
# asks and plays, «Answer when you're told what to say. Short replies …», said from its two sentences once both are taught (``Builder.dialogue``);
# step 39: a contrast's lead that names the words the form changes after, «After «…», the word changes.», «Orðið breytist á eftir» and the words
# (``Builder._after_line``); step 40: a new recombination's lead, «Now something you haven't heard yet.», «Nú kemur setning sem þú hefur ekki heyrt.»
# (``Builder.lead_line``)
COMMAND_KEYS = ("repeat", "listen", "slowly", "pick_out_again", "natural", "pick_out_answer", "listening_back", "conversation_back", "dialogue_start",
                "say_frame", "how_say_frame", "cloze_frame", "new_frame", "number_choice_say", "form_back", "aside", "aside_end",
                "embed_part_words", "build_up_lead", "embed_part", "from_known", "listening_intro_known",
                "pick_out_need_duration", "pick_out_need_price", "pick_out_need_number", "pick_out_need_time", "pick_out_need_temperature",
                "hint_frame", "listening_line", "recombine_vocab_again_lead", "dialogue_start_part", "conversation_part_back", "contrast_answer",
                "final_block", "lesson_goal_lead", "pick_out_need_listen",
                "need_question_number", "need_question_temperature", "catch_told_he", "catch_told_she",
                "lesson_goal_form_lead", "closing_form_work", "dialogue_start_another", "recombine_turn_lead",
                "recombine_build_lead", "form_work_subjects", "speak_as_m_lead", "speak_as_f_lead", "number_choice_intro", "contrast_intro",
                "subjects_intro", "subject_verb", "with_word", "form_becomes", "noun_choice_form", "connect_next", "embed_known",
                "contrast_like", "embed_sentence_lead", "dialogue_voiced_note", "voiced_answer", "voiced_played",
                "contrast_after", "recombine_new_lead")
PROBE_KINDS = ("price", "time", "count", "place", "duration", "number", "temperature")  # what an information probe asks to listen for (#248); "number": a number used as a name, a room, a bus, a code (#451 step 2c); "temperature" (#451 step 2d)
# #548 step 2: the anchor frames a form points to (``Item.like``), as a native teacher gave the cases: one noun, the small word in front changed
CASE_FRAMES = ("um", "frá", "til")
FORMS = ("negative", "question")  # a construction's authored forms besides the plain one (#171)

SPEAKERS = ("native_a", "native_b")  # native_a is voiced female, native_b male, in every profile


def _check_glossed(obj, names: tuple, where: str) -> None:
    """Fail on romanized Japanese in the English fields the narrator reads (#219); ``names`` is the glossing's own list."""
    for name in names:
        value = getattr(obj, name, "") or ""
        texts = value.values() if isinstance(value, dict) else [value] if isinstance(value, str) else value
        for w in (w for text in texts for w in unmarked_japanese(text or "")):
            raise CurriculumError(f"{where}: {name}: romanized Japanese read by the English voice (only a note can mark it «ja:…»; reword): {w!r}")


def notes_cutting_sentences(cur: Curriculum) -> dict[str, int]:
    """#301: notes with a sentence of English that holds more than one inline target fragment («...»): the sentence is cut around the fragments, each a change of
    voice. Maps the note id to the number of such sentences. A note says its sentence whole and then its examples as lines of their own."""
    # a colon ends a sentence only before a capital letter, not before a fragment (review of #359: «Allt í lagi» is 'all in order': «lag» is … is one
    # sentence cut twice)
    sentence_break = re.compile(r"(?<=[.?!])\s+(?=[A-ZÁÐÉÍÓÚÝÞÆÖ§])|(?<=:)\s+(?=[A-ZÁÐÉÍÓÚÝÞÆÖ])|(?<=[。！？])")
    out: dict[str, int] = {}
    for n in cur.notes:
        prose = NOTE_TARGET_RE.sub(lambda m: "§. " if m.group(1).rstrip().endswith((".", "?", "!")) else "§", n.text)  # a line ending in a full stop is a sentence of its own
        cut = sum(1 for sent in sentence_break.split(prose) if sent.count("§") > 1 and re.search(r"[^\W\d_]{2}", sent.replace("§", " ")))
        if cut:
            out[n.id] = cut
    return out


def _same_case_tag(slot_tag: str, tags: list[str]) -> bool:
    """Whether ``tags`` holds another tag of the slot tag's case (``acc_thing`` for a slot of ``acc_request``): the prefix before the first «_» (nom, acc, dat, gen)."""
    case = slot_tag.split("_", 1)[0]
    return case in ("nom", "acc", "dat", "gen") and any(t.split("_", 1)[0] == case for t in tags)


# lesson 44: «Ask if she's Icelandic.» was answered «Ert þú íslensk?»: an instruction to ask someone about themselves names them as the object of
# «ask» («Ask her if she's Icelandic.», «Ask the receptionist if she speaks English.»), so the learner knows the question is put to her (þú) and
# which form the adjective takes; with no object, «she» reads as a third person («Er hún íslensk?»). A question about someone else names who it is
# about («Ask what the girl is called.»).
_ASK_BARE_RE = re.compile(r"\b[Aa]sk (?:if|whether|where|what|how|when|who|why|which)\b([^.;!?]*)")
_PERSON_RE = re.compile(r"\b(?:she|he|they|her|him|his|them|their)\b", re.IGNORECASE)


def ask_without_addressee(texts: Iterable[tuple[str, str]]) -> list[tuple[str, str]]:
    """The ``(where, text)`` cues that tell the learner to ask with no one named after «ask» while the question is about a person («Ask where she
    lives.»): they read as a question about her, not to her."""
    return [(where, t) for where, t in texts if t and any(_PERSON_RE.search(m.group(1)) for m in _ASK_BARE_RE.finditer(t))]


# lesson 60: «Your friend suggests a taxi. Say you'll go by bus instead.» was answered «Við förum með strætó.»: the English «you» does not tell «ég»
# from «við», and the course holds both («Ég fer á morgun.» / «Við förum á morgun.», #528). A cue whose answer opens with «Við» names the group
# («you two», «both», «the four of you», «we»), and one whose answer opens with «Þú» is said to the person («Tell him he may.»), not about them.
_WE_RE = re.compile(r"\b(?:we|we'll|we're|we'd|we've|us|our|let's|both|together)\b|\byou (?:two|both|all)\b|\b(?:two|three|four|five|six) of you\b|"
                    r"\bhow many\b", re.IGNORECASE)
_YOU_RE = re.compile(r"\btell (?:him|her|them)\b|\byou\b", re.IGNORECASE)
_SUBJECT_CUE = {"við": _WE_RE, "þú": _YOU_RE}


def subject_unnamed(cur: Curriculum, more: Iterable[tuple[str, str, str]] = ()) -> list[tuple[str, str, str]]:
    """The cues whose answer opens with a subject the English «you» does not name: «Við …» with no group in the cue («Say you'll walk up.»),
    «Þú …» with the cue about the person, not to them («Say he may.»). Read on items' situations, dialogue turns' cues and ``more`` (where,
    answer, cue), a theme level's turns. As (where, answer, cue)."""
    pairs = [(it.id, it.target, cue) for it in cur.items for cue in [it.situation, *it.situations, it.partner_cue_situation]]
    pairs += [(f"dialogue {d.id}", t.expect_text or "", t.cue) for d in cur.dialogues for t in d.turns]
    out = []
    for where, answer, cue in [*pairs, *more]:
        first = re.match(r"[^\W\d_]+", answer or "")
        rule = _SUBJECT_CUE.get(first.group(0).casefold()) if first else None
        if rule is not None and isinstance(cue, str) and cue and not rule.search(cue):
            out.append((where, answer, cue))
    return out


def _meaning_key(text: str) -> str:
    return re.sub(r"[^\w']+", " ", text.casefold()).strip()


def same_meaning_answers(cur: Curriculum) -> list[tuple[str, list[str]]]:
    """Lesson 47: the meanings that cue two different answers. A cue built from a meaning («How do you say: It's raining.») cannot tell the learner
    which one is asked when two sentences share it («Það rignir.» and the pattern's «Það er rigning.»). Read in ``cur``'s known language: each
    fixed sentence's meaning, written and as the instructor says it (``spoken_meaning``: a cue speaks ``meaning_spoken`` where there is one), and
    each sentence a pattern makes with one slot's fill varied (``scene_sheet``, the other slots their example; ``resolve_slots`` gives the spoken
    form). Returns ``(meaning, [answer (id), …])``."""
    by: dict[str, dict[str, str]] = {}
    for it in cur.items:
        if it.kind != "construction" and "{" not in it.target and it.meaning:
            for said in dict.fromkeys((it.meaning, it.spoken_meaning)):
                by.setdefault(_meaning_key(said), {}).setdefault(_meaning_key(it.target), f"{it.target} ({it.id})")
    for c, f, target, meaning in scene_sheet(cur, judged=True):
        if f.id in c.exclude_fills:
            continue
        by.setdefault(_meaning_key(meaning), {}).setdefault(_meaning_key(target), f"{target} ({c.id} + {f.id})")
    return sorted((m, sorted(v.values())) for m, v in by.items() if m and len(v) > 1)


def cue_texts(cur: Curriculum) -> list[tuple[str, str]]:
    """Every instruction in the primary known language that tells the learner what to say: items' situations and scene cues, and dialogue turns'
    cues, as ``(where, text)``."""
    out: list[tuple[str, str]] = []
    for it in cur.items:
        for name in ("situation", "partner_cue_setup", "partner_cue_situation"):
            out.append((f"{it.id}.{name}", getattr(it, name) or ""))
        out += [(f"{it.id}.situations", t) for t in it.situations or []]
    for d in cur.dialogues:
        out += [(f"dialogue {d.id}", t.cue) for t in d.turns if t.cue]
    return out


def unlinked_instances(cur: Curriculum) -> list[tuple[str, str, str, str, str]]:
    """#311: phrases that are an instance of a one-slot pattern but not linked as such. A phrase whose target equals the pattern filled with an existing item
    of the slot's tag (and, for a pattern's own negative / question form, in that form) is taught as a unit with its new word in one sentence only; linked
    (``instance_of`` + ``instance_fill``) it is practised through its pattern and its filler. Returns ``(phrase, pattern, slot, filler, form)``."""
    made: dict[str, list[tuple[str, str, str, str]]] = {}
    for c in cur.items:
        if c.kind != "construction" or len(c.slots) != 1:
            continue
        (slot, tag), = c.slots.items()
        for f in cur.items:
            if f.kind not in ("vocab", "phrase") or f.id in c.exclude_fills or not (tag in f.tags or _same_case_tag(tag, f.tags)):
                continue  # #333: also an item that has a tag of the slot's case but not the slot's own («Get ég fengið leigubíl?»: `acc_thing`, the slot asks `acc_request`)
            for form in (None, *c.forms):
                try:
                    text = cur.resolve_slots(c, {slot: f}, form=form)[0]
                except (KeyError, ValueError, IndexError):
                    continue
                if "{" not in text:
                    made.setdefault(text.strip().casefold(), []).append((c.id, slot, f.id, form or ""))
    out = []
    for it in cur.items:
        if it.kind != "phrase" or it.instance_of or it.not_instance:
            continue
        for c_id, slot, f_id, form in made.get(it.target.strip().casefold(), []):
            if f_id != it.id:
                out.append((it.id, c_id, slot, f_id, form))
                break
    return out


def phrase_frames(cur: Curriculum, min_frame: int = 2, share: float = 0.4) -> list[tuple[str, list[str]]]:
    """#336: groups of fixed phrases of one scene that say one frame and differ in one stretch (a destination, an order): «Fer þessi strætó í miðbæinn?» /
    «… á flugvöllinn?», «Á flugvöllinn, takk.» / «Á þetta hótel, takk.». The comparison is of the text, not of slot tags: two phrases that share a topic have a
    frame when what they share at the start and at the end is at least ``min_frame`` words and ``share`` of the shorter one, each holding a different stretch
    between. Phrases with the same frame form a group; a group whose phrases are all instances of one pattern is not reported (it is made). Returns
    ``(frame, phrase ids)``, largest groups first; advisory (a prompt for a per-case choice, §9 «Good enough overall»: only the frames a scene actually varies)."""
    phrases = [it for it in cur.items if it.kind == "phrase"]
    words = {it.id: [w.casefold() for w in _WORD_RE.findall(it.target)] for it in phrases}
    plain = {"ég", "þú", "við", "hann", "hún", "það", "þetta", "er", "að", "á", "í", "af", "til", "með", "um"}  # pronouns, the copula and prepositions: not a frame by themselves
    frames: dict[tuple[tuple[str, ...], tuple[str, ...]], set[str]] = {}
    for k, a in enumerate(phrases):
        wa = words[a.id]
        for b in phrases[k + 1 :]:
            wb = words[b.id]
            if not wa or not wb or wa == wb or not set(a.topics) & set(b.topics):
                continue
            pre = 0
            while pre < min(len(wa), len(wb)) and wa[pre] == wb[pre]:
                pre += 1
            suf = 0
            while suf < min(len(wa), len(wb)) - pre and wa[-1 - suf] == wb[-1 - suf]:
                suf += 1
            if pre + suf >= min_frame and pre + suf >= share * min(len(wa), len(wb)) and len(wa) > pre + suf and len(wb) > pre + suf:
                key = (tuple(wa[:pre]), tuple(wa[len(wa) - suf :]) if suf else ())
                frames.setdefault(key, set()).update((a.id, b.id))
    out = []
    for (pre, suf), ids in frames.items():
        if all(w in plain for w in (*pre, *suf)):
            continue  # a subject, a copula or a preposition alone is not a frame a scene varies
        if len({cur.by_id[i].instance_of for i in ids}) == 1 and cur.by_id[next(iter(ids))].instance_of:
            continue
        out.append((" ".join(pre) + " … " + " ".join(suf), sorted(ids)))
    return sorted(out, key=lambda g: (-len(g[1]), g[0]))


def _check_counts(cur: Curriculum, it: Item) -> None:
    """#439 step 1b: ``counts`` names a noun with a gender, on a phrase whose form of 1–4 agrees with it, or on a construction of one slot whose fillers
    that are forms of 1–4 all agree with it."""
    from .numbers import agrees, noun_gender, number_in, value_of  # numbers reads items; imported here so content stays importable on its own

    gender = noun_gender(cur, it.counts)
    if gender is None:
        raise CurriculumError(f"item {it.id!r}: counts names a noun with a gender (an item's noun key), not {it.counts!r}")
    if it.kind == "phrase" or (it.kind == "vocab" and it.word_count >= 2):  # «fyrir tvær nætur» too
        found = number_in(it.target)
        if found is None or not agrees(found[0], found[1], gender):
            raise CurriculumError(f"item {it.id!r}: counts {it.counts!r} ({gender}), but its form of 1–4 does not agree with it: {it.target!r}")
        return
    if it.kind != "construction" or len(it.slots) != 1:
        raise CurriculumError(f"item {it.id!r}: counts goes on a phrase, a vocab item of two words or more, or a construction of one slot")
    (tag,) = it.slots.values()
    for f in cur.items_with_tag(tag, it):
        value = value_of(f.target.strip(".?!"))
        if value is not None and not agrees(f.target.strip(".?!"), value, gender):
            raise CurriculumError(f"item {it.id!r}: counts {it.counts!r} ({gender}), but its filler {f.id!r} ({f.target!r}) does not agree with it")


def said_of_words(it: Item) -> tuple[str, str] | None:
    """#439 step 2: the words a gendered line changes, as (his, hers): («svangur», «svöng») for «Ég er svöng.» / «Ég er svangur.»; None when
    ``target`` and ``target_m`` do not differ word for word."""
    words = lambda text: re.findall(r"[^\W\d_]+", text)
    fem, masc = words(it.target), words(it.target_m)
    changed = [(f, m) for f, m in zip(fem, masc) if f != m]
    if len(fem) != len(masc) or not changed:
        return None
    return " ".join(m for _, m in changed), " ".join(f for f, _ in changed)


_CUE_FUNCTION_WORDS = frozenset(
    "a an the this that these those it it's its i i'm i'd i'll me my you you're your he she him her his we us our they them their is are was were be "
    "do does did can could to of in on at for from with and or not no yes so very what how where who why when here there please say says think".split()
)


def pronoun_cues(cur: Curriculum) -> list[tuple[str, str, list[str]]]:
    """Lesson 51 («Your neighbour complains about the snow. Say you think it's beautiful.» asked for «Mér finnst snjórinn fallegur.»): a situation whose
    instruction says «it» for a thing its setup named, while the answer names that thing, admits another answer («Mér finnst það fallegt.»). As (item id,
    situation, the words of the meaning named in the setup only). ``validate`` lists them as an advisory: the instruction should name what the answer
    names. English situations only (the course's primary language)."""
    words = lambda text: re.findall(r"[^\W\d_]+(?:'[a-z]+)?", re.sub(r"\([^)]*\)", "", text).lower())
    out = []
    for it in cur.items:
        if it.kind not in ("phrase", "vocab"):
            continue
        for situation in [it.situation, *it.situations, it.partner_cue_situation]:
            if not isinstance(situation, str) or not situation:
                continue
            *setup, instruction = re.split(r"(?<=[.!?:])\s+", situation.strip())
            said = set(words(instruction))
            if not said & {"it", "it's"}:
                continue
            missing = [w for w in dict.fromkeys(words(it.meaning)) if w not in _CUE_FUNCTION_WORDS and w not in said and w in set(words(" ".join(setup)))]
            if missing:
                out.append((it.id, situation, missing))
    return out


SUBJECTS = {"we": "við", "she": "hún", "he": "hann", "you": "þú", "they": "þau"}  # #528: the subjects a sentence may be said with, and their pronoun


def _check_subjects(it: Item) -> None:
    """#528 step 1: ``subjects`` goes on a phrase or a pattern, with its «ég» sentence, two subjects or more, a meaning for each, and the verb's
    form for «ég» and for each subject; each line opens with its pronoun and holds its verb form."""
    if it.kind not in ("phrase", "construction"):
        raise CurriculumError(f"item {it.id!r}: subjects goes on a phrase or a pattern")
    words = lambda text: re.findall(r"[^\W\d_]+", text.lower())
    if len(it.subjects) < 2 or set(it.subjects) - set(SUBJECTS):
        raise CurriculumError(f"item {it.id!r}: subjects needs two or more of {', '.join(SUBJECTS)}")
    if set(it.subjects_meaning) != set(it.subjects) or set(it.subject_verbs) != set(it.subjects) | {"i"}:
        raise CurriculumError(f"item {it.id!r}: subjects_meaning needs a line for each subject, and subject_verbs one for each and for «i»")
    base = words(it.subjects_base)
    if not base or base[0] != "ég" or it.subject_verbs["i"].lower() not in base:
        raise CurriculumError(f"item {it.id!r}: subjects_base is the «ég» sentence and holds its verb ({it.subjects_base!r})")
    for key, line in it.subjects.items():
        said = words(line)
        if not said or said[0] != SUBJECTS[key] or it.subject_verbs[key].lower() not in said:
            raise CurriculumError(f"item {it.id!r}: subjects {key} opens with «{SUBJECTS[key].capitalize()}» and holds «{it.subject_verbs[key]}»: {line!r}")


def _check_said_of(it: Item) -> None:
    """#439 step 2: ``said_of`` goes on a gendered phrase (``target_m``), with a line for him («Hann …») and for her («Hún …») and a meaning for each;
    the line for him says the word ``target_m`` changes, the line for her that word of ``target``."""
    if it.kind != "phrase" or not it.target_m:
        raise CurriculumError(f"item {it.id!r}: said_of goes on a phrase with target_m")
    if sorted(it.said_of) != ["f", "m"] or sorted(it.said_of_meaning) != ["f", "m"]:
        raise CurriculumError(f"item {it.id!r}: said_of and said_of_meaning each need a line for m and for f")
    found = said_of_words(it)
    if found is None:
        raise CurriculumError(f"item {it.id!r}: said_of needs target and target_m to differ word for word")
    for g, pronoun, own in (("m", "hann", found[0]), ("f", "hún", found[1])):
        line = re.findall(r"[^\W\d_]+", it.said_of[g].lower())
        if not line or line[0] != pronoun or not set(own.lower().split()) <= set(line):
            raise CurriculumError(f"item {it.id!r}: said_of {g} starts with «{pronoun.capitalize()}» and says «{own}»: {it.said_of[g]!r}")


def validate(cur: Curriculum) -> None:
    ids = set()
    targets: dict[str, str] = {}
    for it in cur.items:
        if it.id in ids:
            raise CurriculumError(f"duplicate item id {it.id!r}")
        ids.add(it.id)
        key = it.target.strip().lower()
        if key in targets:
            raise CurriculumError(f"items {targets[key]!r} and {it.id!r} have the same target {it.target!r}")
        targets[key] = it.id
        if it.noun or it.form or it.noun_base:
            if not (it.noun and it.form):
                raise CurriculumError(f"item {it.id!r}: noun and form go together (noun {it.noun!r}, form {it.form!r})")
            if it.kind != "vocab":
                raise CurriculumError(f"item {it.id!r}: noun forms are vocab items")
            if it.gender is None:
                raise CurriculumError(f"item {it.id!r}: a noun form needs the noun's gender")
            if it.noun_base and it.noun_base.strip().lower() == it.target.strip().lower():
                raise CurriculumError(f"item {it.id!r}: noun_base is the basic word when it differs from the form ({it.target!r})")
        if it.form_reason and not (it.kind == "construction" and it.slots) and not it.form_base:
            raise CurriculumError(f"item {it.id!r}: form_reason goes on a construction with a slot (#270: the frame that asks the form), or on an item with form_base")
        if it.like:
            words = {w.lower() for w in WORD.findall(it.target)}
            bad = {w: f for w, f in it.like.items() if f not in CASE_FRAMES or w.lower() not in words}
            if bad:
                raise CurriculumError(f"item {it.id!r}: like names a word of its target and one of {CASE_FRAMES} (#548): {bad}")
        if it.form_why and (it.kind != "phrase" or "«" not in it.form_why):
            raise CurriculumError(f"item {it.id!r}: form_why is a phrase's one line for the card, naming its words in «…» (#548)")
        if it.look_alike and sum(1 for o in cur.items if o.look_alike == it.look_alike) < 2:
            raise CurriculumError(f"item {it.id!r}: look_alike {it.look_alike!r} names a group of one; it is for items another could be mistaken for (#657)")
        if it.literal and (it.kind not in ("phrase", "vocab") or "{" in it.target or it.literal.strip() == it.meaning.strip()):
            raise CurriculumError(f"item {it.id!r}: literal is a phrase's or a word's own words where they differ from its meaning (#627): {it.literal!r}")
        if it.form_base or it.form_word:
            words = [w.lower() for w in _WORD_RE.findall(it.target)]
            word = (it.form_word or (words[0] if len(words) == 1 else "")).lower()
            if it.kind not in ("phrase", "vocab") or it.noun:
                raise CurriculumError(f"item {it.id!r}: form_base goes on a phrase or a chunk whose noun has no item of its own (a noun form has noun_base, #270)")
            if not it.form_base or not word or word not in words:
                raise CurriculumError(f"item {it.id!r}: form_base names the basic word of form_word, a word of the target ({it.target!r})")
            if it.form_base.strip().lower() == word:
                raise CurriculumError(f"item {it.id!r}: form_base is the basic word when it differs from the form ({word!r})")
        if it.gender is not None and it.gender not in GENDERS:
            raise CurriculumError(f"item {it.id!r}: gender {it.gender!r} must be one of {sorted(GENDERS)}")
        if bad := [k for k, v in it.meaning_forms.items() if _UNSPEAKABLE_RE.search(v)]:
            raise CurriculumError(f"item {it.id!r}: meaning_forms {bad} are said inside sentences, so they take no brackets or 〜 (#667)")
        if it.kind != "transform" and _UNSPEAKABLE_RE.search(it.spoken_meaning):
            field = "meaning_spoken" if it.meaning_spoken else "meaning"
            raise CurriculumError(
                f"item {it.id!r}: its {field} is spoken verbatim, so it takes no brackets or 〜 "
                f"(write a bracket-free meaning_spoken): {it.spoken_meaning!r}"
            )
        if "inf" in it.tags and cur.known_lang == "en" and not it.spoken_meaning.startswith("to "):
            # an infinitive filler said alone: «Say: buy a ticket» asks for the imperative («Kauptu miða»),
            # «Say: to buy a ticket» for what the item is («kaupa miða»); sentences fill from `meaning`
            raise CurriculumError(f"item {it.id!r}: an infinitive is named with «to» (meaning_spoken = \"to {it.meaning}\"): {it.spoken_meaning!r}")
        if it.meaning_spoken and sorted(_ANY_SLOT_RE.findall(it.meaning_spoken)) != sorted(_ANY_SLOT_RE.findall(it.meaning)):
            raise CurriculumError(f"item {it.id!r}: meaning_spoken must keep the meaning's slots: {it.meaning_spoken!r}")
    for d in cur.dialogues:
        _check_glossed(d, _GLOSSED_DIALOGUE, f"dialogue {d.id!r}")
        for k, t in enumerate(d.turns, 1):
            _check_glossed(t, _GLOSSED_TURN, f"dialogue {d.id!r} turn {k}")
        if d.id in {x.id for x in cur.dialogues if x is not d}:
            raise CurriculumError(f"duplicate dialogue id {d.id!r}")
        for t in d.turns:
            if t.expect_text_m and (not t.expect_text or t.expect_text_m == t.expect_text):
                raise CurriculumError(f"dialogue {d.id!r}: expect_text_m is the man's form of expect_text and must differ from it")
        if d.partner_speaker not in SPEAKERS:
            raise CurriculumError(f"dialogue {d.id!r}: partner_speaker must be one of {SPEAKERS}, not {d.partner_speaker!r}")
    seen_contrasts: set[str] = set()
    for c in cur.contrasts:
        if c.id in seen_contrasts:
            raise CurriculumError(f"duplicate contrast id {c.id!r}")
        seen_contrasts.add(c.id)
        if c.by not in CONTRAST_BY:
            raise CurriculumError(f"contrast {c.id!r}: by must be one of {CONTRAST_BY}, not {c.by!r}")
        if len(c.lines) < 2:
            raise CurriculumError(f"contrast {c.id!r}: two lines or more, each with the noun in another form")
        if len({norm_utterance(ln.word) for ln in c.lines}) < len(c.lines):
            raise CurriculumError(f"contrast {c.id!r}: each line's word is another form")
        for ref in c.requires + [ln.like for ln in c.lines if ln.like]:
            if ref not in ids:
                raise CurriculumError(f"contrast {c.id!r} references unknown item {ref!r}")
        for ln in c.lines:
            for text in (ln.target, ln.answer):
                if norm_utterance(ln.word) not in norm_utterance(text).split():
                    raise CurriculumError(f"contrast {c.id!r}: «{ln.word}» is not a word of «{text}»")
            if not ln.ask:
                raise CurriculumError(f"contrast {c.id!r}: a line without its question ({ln.target!r})")
    seen_notes: set[str] = set()
    for n in cur.notes:
        if n.id in seen_notes:
            raise CurriculumError(f"duplicate note id {n.id!r}")
        seen_notes.add(n.id)
        for ref in n.items + n.transfer_items + n.requires:
            if ref not in ids:
                raise CurriculumError(f"note {n.id!r} references unknown item {ref!r}")
        if n.teaches:
            if n.teaches not in FORMS:
                raise CurriculumError(f"note {n.id!r}: teaches must be one of {FORMS}, not {n.teaches!r}")
            if n.milestone or n.items:
                raise CurriculumError(f"note {n.id!r}: a note that teaches a form has no items and isn't a milestone (it plays once the learner knows two constructions that have it)")
            if sum(1 for x in cur.notes if x.teaches == n.teaches) > 1:
                raise CurriculumError(f"note {n.id!r}: more than one note teaches {n.teaches!r}")
        # strip matched pairs; any « or » left over is malformed ("»foo«", "«a» «b")
        unmatched = NOTE_TARGET_RE.sub("", n.text)
        if "«" in unmatched or "»" in unmatched:
            raise CurriculumError(f"note {n.id!r} has malformed or unmatched «» markers")
        for w in unmarked_japanese(n.text):
            raise CurriculumError(f"note {n.id!r}: romanized Japanese outside «ja:…» markup: {w!r}")
        # an aside that assumes the learner knows Japan says so (``Note.audience``), so a learner without that background gets its plain text
        if not n.audience and ("«ja:" in n.text or re.search(r"\bJapan", NOTE_TARGET_RE.sub("", n.text))):
            raise CurriculumError(f"note {n.id!r}: it compares with Japan or says a Japanese word: give it audience = \"ja\" and a text_plain without it")
        if n.text_plain and ("«ja:" in n.text_plain or re.search(r"\bJapan", NOTE_TARGET_RE.sub("", n.text_plain))):
            raise CurriculumError(f"note {n.id!r}: text_plain is for a learner without the background: no Japan, no «ja:…»")
        if n.text_plain and not n.audience:
            raise CurriculumError(f"note {n.id!r}: text_plain is said in place of text to a learner without the note's audience; give it one")
    for it in cur.items:
        _check_glossed(it, _GLOSSED_ITEM, f"item {it.id!r}")  # every English field of an item, the list the glossing uses
        for k, e in enumerate(it.examples, 1):
            _check_glossed(e, _GLOSSED_EXAMPLE, f"item {it.id!r} example {k}")
        for ref in it.components + it.prereqs:
            if ref not in ids:
                raise CurriculumError(f"item {it.id!r} references unknown item {ref!r}")
        if it.set_reply and it.kind != "phrase":
            raise CurriculumError(f"item {it.id!r}: set_reply marks a fixed phrase (a thanks, a yes or a no)")
        if it.sounds_familiar and (it.syllables or it.kind != "vocab"):
            raise CurriculumError(f"item {it.id!r}: sounds_familiar is for a vocab word said as in the learner's languages, so it has no syllables")
        if it.syllables is not None:
            joined = "".join(it.syllables).casefold()
            plain = re.sub(r"[\s.?!,]", "", it.target).casefold()
            if len(it.syllables) < 2 or it.word_count != 1 or joined != plain:
                raise CurriculumError(f"item {it.id!r}: syllables are two or more pieces of a one-word target that join to it exactly: {it.syllables!r} vs {it.target!r}")
            if (cut := split_breaks_a_cluster(it.syllables)) is not None:
                raise CurriculumError(f"item {it.id!r}: syllables {it.syllables!r} cut the cluster «{cut}» in two; keep it inside one piece (said apart it is an ordinary sound)")
        for word, pieces in (it.word_syllables or {}).items():
            phrase_words = {w.casefold() for w in _WORD_RE.findall(it.target)}
            if word != word.casefold():
                raise CurriculumError(f"item {it.id!r}: word_syllables key {word!r} must be lower case (it is matched against the lower-cased target)")
            if not (it.kind == "phrase" or (it.kind == "vocab" and it.word_count >= 2)) or word.casefold() not in phrase_words or len(pieces) < 2 or "".join(pieces).casefold() != word.casefold():
                raise CurriculumError(f"item {it.id!r}: word_syllables {word!r}: a word of the target of a phrase or a vocab item of two words or more, cut into two or more pieces that join to it exactly: {pieces!r}")
            if (cut := split_breaks_a_cluster(pieces)) is not None:
                raise CurriculumError(f"item {it.id!r}: word_syllables {word!r} cut the cluster «{cut}» in two; keep it inside one piece")
        if bool(it.partner_cue) != bool(it.partner_cue_after):
            raise CurriculumError(f"item {it.id!r}: partner_cue and partner_cue_after must be set together, or not at all")
        if it.target_m and (it.kind == "construction" or it.target_m == it.target):
            raise CurriculumError(f"item {it.id!r}: target_m is the man's form of a non-construction target and must differ from it")
        for e in it.examples:
            if (e.source_m and e.source_m == e.source) or (e.result_m and e.result_m == e.result):
                raise CurriculumError(f"item {it.id!r}: a transform example's man's form must differ from its own ({e.source!r})")
        if it.refresh:
            if it.kind != "construction" or not 0 < it.refresh <= 5:
                raise CurriculumError(f"item {it.id!r}: refresh is a number of sentences, 1 to 5, for a construction")
        for form in FORMS:
            template, meaning = it.form_templates(form)
            has = bool(getattr(it, form) or getattr(it, form + "_meaning"))
            if not has:
                continue
            if it.kind != "construction" or it.agreement:
                raise CurriculumError(f"item {it.id!r}: {form} is for a construction without agreement placeholders")
            if not (getattr(it, form) and getattr(it, form + "_meaning")):
                raise CurriculumError(f"item {it.id!r}: {form} and {form}_meaning go together")
            if sorted(_ANY_SLOT_RE.findall(template)) != sorted(_ANY_SLOT_RE.findall(it.target)):
                raise CurriculumError(f"item {it.id!r}: {form} must use the construction's slots, as {it.target!r} does")
            if sorted(_slot_names(meaning)) != sorted(_slot_names(it.meaning)):
                raise CurriculumError(f"item {it.id!r}: {form}_meaning must use the meaning's slots, as {it.meaning!r} does")
            if _UNSPEAKABLE_RE.search(meaning):
                raise CurriculumError(f"item {it.id!r}: {form}_meaning is spoken verbatim, so it takes no brackets or 〜")
            if form == "negative" and cur.target_lang == "is" and not re.search(r"\bekki\b", template, re.IGNORECASE):
                raise CurriculumError(f"item {it.id!r}: an Icelandic negative contains «ekki»: {template!r}")
            if form == "question" and not template.rstrip().endswith("?"):
                raise CurriculumError(f"item {it.id!r}: a question ends with «?»: {template!r}")
        for alt in it.alternatives:
            if sorted(_ANY_SLOT_RE.findall(alt)) != sorted(_ANY_SLOT_RE.findall(it.target)):
                raise CurriculumError(f"item {it.id!r}: an alternative uses the item's slots, as {it.target!r} does: {alt!r}")
        if it.context and it.kind not in ("phrase", "vocab"):
            raise CurriculumError(f"item {it.id!r}: context is for a phrase or vocab item (a construction is recalled through a filled sentence)")
        if it.context and _UNSPEAKABLE_RE.search(it.context):
            raise CurriculumError(f"item {it.id!r}: context is spoken by the instructor, so it takes no brackets or 〜")
        if it.variant_of:
            if it.variant_of == it.id or it.variant_of not in ids:
                raise CurriculumError(f"item {it.id!r}: variant_of must name another item, not {it.variant_of!r}")
            if it.kind not in ("phrase", "vocab") or cur.by_id[it.variant_of].kind not in ("phrase", "vocab"):
                raise CurriculumError(f"item {it.id!r}: variant_of links phrase and vocab items (a construction's variety is its slot fills)")
            if cur.by_id[it.variant_of].variant_of:
                raise CurriculumError(f"item {it.id!r}: variant_of {it.variant_of!r} is itself a variant; name the form it is a variant of")
            if cur.by_id[it.variant_of].target == it.target:
                raise CurriculumError(f"item {it.id!r}: a variant must differ from {it.variant_of!r} in its words")
        for probe in it.information_probes:
            where = f"item {it.id!r}: information_probes"
            if it.kind != "construction":
                raise CurriculumError(f"{where} is for a construction")
            if not (isinstance(probe, dict) and set(probe) == {"kind", "answer", "meanings"}):
                raise CurriculumError(f"{where}: a probe is {{ kind, answer, meanings }}")
            if probe["kind"] not in PROBE_KINDS:
                raise CurriculumError(f"{where}: kind must be one of {PROBE_KINDS}, not {probe['kind']!r}")
            if not isinstance(probe["meanings"], dict) or not isinstance(probe["answer"], str):
                raise CurriculumError(f"{where}: a probe needs its answer and a meaning per language")
            slots = set(_slot_names(probe["answer"]))
            if not slots or not slots <= set(it.slots):
                raise CurriculumError(f"{where}: the answer holds the construction's slots (and only those): there must be something to listen for")
            if {"en", "ja"} - set(probe["meanings"]) or not all(isinstance(m, str) and m.strip() and set(_slot_names(m)) == slots for m in probe["meanings"].values()):
                raise CurriculumError(f"{where}: a meaning in en and ja, each holding the answer's slots")
        if it.addressee and (it.kind != "construction" or not set(it.addressee) <= {"plain", *it.forms}):
            raise CurriculumError(f"item {it.id!r}: addressee names a construction's templates whose subject is the person spoken to: plain or one of {it.forms}")
        if it.reflexive and (it.kind not in ("vocab", "phrase") or not it.tags):
            raise CurriculumError(f"item {it.id!r}: reflexive is for a slot fill (a vocab or phrase with a tag)")
        if it.exclude_fills:
            if it.kind != "construction":
                raise CurriculumError(f"item {it.id!r}: exclude_fills is for a construction")
            for ref in it.exclude_fills:
                if ref not in cur.by_id or not any(t in cur.by_id[ref].tags for t in it.slots.values()):
                    raise CurriculumError(f"item {it.id!r}: exclude_fills {ref!r} is not a fill with a tag of one of its slots")
        for ref in it.scene_verdicts - {PATTERN_SCENE}:
            if it.kind != "construction" or ref not in cur.by_id or not any(t in cur.by_id[ref].tags for t in it.slots.values()):
                raise CurriculumError(f"[scenes.{it.id}] {ref!r} is not a fill with a tag of one of its slots")
        if it.counts:
            _check_counts(cur, it)
        if it.said_of or it.said_of_meaning:
            _check_said_of(it)
        if it.subjects or it.subjects_base or it.subject_verbs or it.subjects_meaning:
            _check_subjects(it)
        if it.command and (it.kind != "phrase" or it.command not in COMMAND_KEYS):
            raise CurriculumError(f"item {it.id!r}: command names an instruction the lessons say ({', '.join(COMMAND_KEYS)}), on a phrase")
        if it.made_of:
            parts = [cur.by_id.get(ref) for ref in it.made_of]
            if not it.command or None in parts or any(p.made_of for p in parts):
                raise CurriculumError(f"item {it.id!r}: made_of names the items an instruction of several sentences is said from: {it.made_of}")
            if " ".join(p.target for p in parts) != it.target:
                raise CurriculumError(f"item {it.id!r}: its target is its made_of parts' targets joined by a space (#429, lesson 75)")
        elif it.command and len(_INSTRUCTION_SENTENCE.findall(it.target)) > 1:
            raise CurriculumError(f"item {it.id!r}: a taught instruction is one sentence; one of several names them in made_of (#429, lesson 75)")
        if it.instance_of or it.instance_fill or it.instance_form:
            c = cur.by_id.get(it.instance_of)
            if it.kind != "phrase" or c is None or c.kind != "construction":
                raise CurriculumError(f"item {it.id!r}: instance_of names the construction a phrase is an instance of, not {it.instance_of!r}")
            if sorted(it.instance_fill) != sorted(c.slots):
                raise CurriculumError(f"item {it.id!r}: instance_fill must name every slot of {c.id!r} ({sorted(c.slots)})")
            fills = {}
            for slot, ref in it.instance_fill.items():
                if ref not in ids or c.slots[slot] not in cur.by_id[ref].tags:
                    raise CurriculumError(f"item {it.id!r}: instance_fill {slot!r}={ref!r} is not a fill with tag {c.slots[slot]!r}")
                fills[slot] = cur.by_id[ref]
            if it.instance_form and it.instance_form not in c.forms:
                raise CurriculumError(f"item {it.id!r}: instance_form {it.instance_form!r} is not a form of {c.id!r} ({sorted(c.forms)})")
            made = cur.resolve_slots(c, fills, form=it.instance_form or None)[0]
            if made.strip().casefold() != it.target.strip().casefold():
                raise CurriculumError(f"item {it.id!r}: the pattern with these fills{' in the ' + it.instance_form + ' form' if it.instance_form else ''} says {made!r}, not {it.target!r}")
        if it.prompt_by:
            if it.prompt_by == it.id or it.prompt_by not in ids:
                raise CurriculumError(f"item {it.id!r}: prompt_by must name another item, not {it.prompt_by!r}")
            if cur.by_id[it.prompt_by].kind not in ("phrase", "vocab"):
                raise CurriculumError(f"item {it.id!r}: prompt_by {it.prompt_by!r} must be a phrase or vocab item (its target is spoken as the partner's line)")
            if it.kind == "construction" or it.target_m:
                raise CurriculumError(f"item {it.id!r}: prompt_by is for a plain phrase (no slots, no speaker-gender forms)")
        if it.partner_cue_speaker not in SPEAKERS:
            raise CurriculumError(f"item {it.id!r}: partner_cue_speaker must be one of {SPEAKERS}, not {it.partner_cue_speaker!r}")
        if it.slows_partner and it.kind != "phrase":
            raise CurriculumError(f"item {it.id!r}: slows_partner is for a phrase")
        if it.partner_cue_after and it.partner_cue_after not in ids:
            raise CurriculumError(f"item {it.id!r}: partner_cue_after references unknown item {it.partner_cue_after!r}")
        scene = {"partner_cue_setup": it.partner_cue_setup, "partner_cue_meaning": it.partner_cue_meaning, "partner_cue_situation": it.partner_cue_situation}
        if it.partner_cue and not all(scene.values()):
            missing = [k for k, v in scene.items() if not v]
            raise CurriculumError(f"item {it.id!r}: a partner_cue bridge needs its whole scene — missing {missing}")
        if not it.partner_cue and any(scene.values()):
            raise CurriculumError(f"item {it.id!r}: partner_cue_setup/meaning/situation without a partner_cue")
        if it.kind == "construction":
            slots = it.slot_names
            if not slots:
                raise CurriculumError(f"construction {it.id!r} has no {{slot}} in its target")
            for s in slots:
                if s in it.agreement:
                    # not a picked fill: its controlling slot must be able to drive it instead
                    rule = it.agreement[s]
                    controller = rule.get("from")
                    if not controller:
                        raise CurriculumError(f"construction {it.id!r}: agreement for {{{s}}} needs a 'from' slot")
                    if controller not in it.slots:
                        raise CurriculumError(f"construction {it.id!r}: agreement for {{{s}}} names unknown controlling slot {controller!r}")
                    candidates = cur.items_with_tag(it.slots[controller])
                    ungendered = [c.id for c in candidates if c.gender is None]
                    if ungendered:
                        raise CurriculumError(f"construction {it.id!r}: agreement controller slot {controller!r} has ungendered candidates {ungendered}")
                    if rule.get("fills"):
                        # the slot is also picked from its own pool; each fill carries the form for every gender its noun can take
                        if s not in it.slots:
                            raise CurriculumError(f"construction {it.id!r}: agreement for {{{s}}} takes the fill's forms, so {s!r} needs a tag in [slots]")
                        genders = {c.gender for c in candidates}
                        lacking = [f.id for f in cur.items_with_tag(it.slots[s]) if any(g != "masc" and g not in f.gender_forms for g in genders)]  # the stored form is the masculine one
                        if lacking:
                            raise CurriculumError(f"construction {it.id!r}: fills of {{{s}}} lack gender_forms (the stored form is the masculine one) for {sorted(genders)}: {lacking}")
                        continue
                    forms = {k: v for k, v in rule.items() if k not in ("from", "fills")}
                    missing = {c.gender for c in candidates} - set(forms)
                    if missing:
                        raise CurriculumError(f"construction {it.id!r}: agreement for {{{s}}} is missing forms for {sorted(missing)}")
                    continue
                if s not in it.slots:
                    raise CurriculumError(f"construction {it.id!r}: slot {s!r} has no tag in [slots]")
                forms = [f for slot, f in _FORM_SLOT_RE.findall(it.meaning) if slot == s]
                form_forms = [f for text in (it.negative_meaning, it.question_meaning) for slot, f in _FORM_SLOT_RE.findall(text) if slot == s]
                if "{" + s + "}" not in it.meaning and not forms:
                    raise CurriculumError(f"construction {it.id!r}: meaning must also contain {{{s}}}")
                for form in forms + form_forms:
                    lacking = [c.id for c in cur.items_with_tag(it.slots[s]) if form not in c.meaning_forms]
                    if lacking:
                        raise CurriculumError(f"construction {it.id!r}: {{{s}:{form}}} needs meaning_forms.{form} on {lacking}")
                if not cur.items_with_tag(it.slots[s]):
                    raise CurriculumError(f"construction {it.id!r}: no item carries tag {it.slots[s]!r}")
            for s, ref in it.example.items():
                if ref not in ids:
                    raise CurriculumError(f"construction {it.id!r}: example fill {ref!r} unknown")
            if it.situation_fill and not it.has_situation:
                raise CurriculumError(f"construction {it.id!r}: situation_fill without a situation")
            for s, ref in it.situation_fill.items():
                if s not in it.slots:
                    raise CurriculumError(f"construction {it.id!r}: situation_fill names unknown slot {s!r}")
                if ref not in ids:
                    raise CurriculumError(f"construction {it.id!r}: situation_fill {s!r} references unknown item {ref!r}")
                if it.slots[s] not in cur.by_id[ref].tags:
                    raise CurriculumError(f"construction {it.id!r}: situation_fill {ref!r} is not a valid fill for slot {s!r} (needs tag {it.slots[s]!r})")
        elif it.situation_fill:
            raise CurriculumError(f"item {it.id!r}: situation_fill is only for constructions")
        elif it.slot_names:
            raise CurriculumError(f"item {it.id!r} has {{slots}} but kind is {it.kind!r}, not construction")
        if it.kind == "transform" and len(it.examples) < 2:
            raise CurriculumError(f"transform {it.id!r} needs at least two examples")
    for d in cur.dialogues:
        for t in d.turns:
            if not t.expect and not t.expect_text:
                raise CurriculumError(f"dialogue {d.id!r}: each turn needs expect or expect_text")
            if not t.cue.strip():
                raise CurriculumError(f"dialogue {d.id!r}: a learner's turn needs a cue, the intent, which plays in every encounter (#210)")
            if t.expect_text and not t.expect_meaning:
                raise CurriculumError(f"dialogue {d.id!r}: expect_text needs expect_meaning")
            if t.expect and t.expect not in ids:
                raise CurriculumError(f"dialogue {d.id!r} expects unknown item {t.expect!r}")
            c = cur.by_id.get(t.expect) if t.expect else None
            if t.expect_fill:
                if c is None or c.kind != "construction":
                    raise CurriculumError(f"dialogue {d.id!r}: expect_fill needs a construction as expect")
                for s, ref in t.expect_fill.items():
                    if s not in c.slots:
                        raise CurriculumError(f"dialogue {d.id!r}: expect_fill names unknown slot {s!r} of {c.id!r}")
                    if ref not in ids or c.slots[s] not in cur.by_id[ref].tags:
                        raise CurriculumError(f"dialogue {d.id!r}: expect_fill {ref!r} is not a valid fill for {c.id!r}'s slot {s!r}")
            if c is not None and c.kind == "construction":
                # every spoken part must be a required item, so every slot must be bound
                unbound = sorted(set(c.slots) - set(t.expect_fill))
                if unbound:
                    raise CurriculumError(f"dialogue {d.id!r}: a turn expecting construction {c.id!r} must bind every slot in expect_fill — unbound {unbound}")
        for r in d.requires:
            if r not in ids:
                raise CurriculumError(f"dialogue {d.id!r} requires unknown item {r!r}")
    # one noun, one gender and one item per form (#270)
    seen: dict[tuple[str, str], str] = {}
    gender: dict[str, str | None] = {}
    for it in cur.items:
        if not it.noun:
            continue
        if (it.noun, it.form) in seen:
            raise CurriculumError(f"items {seen[(it.noun, it.form)]!r} and {it.id!r} are both the {it.form!r} form of noun {it.noun!r}")
        seen[(it.noun, it.form)] = it.id
        if gender.setdefault(it.noun, it.gender) != it.gender:
            raise CurriculumError(f"noun {it.noun!r}: its forms disagree about the gender ({gender[it.noun]!r} / {it.gender!r})")


# proper names spoken in dialogues that need no teaching item
_DIALOGUE_PROPER_NAMES = {"sóley"}
_DIALOGUE_WORD_RE = re.compile(r"[^\W\d]+", re.UNICODE)


def dialogue_sequencing_report(cur: Curriculum, gap_threshold: int = 100) -> list[dict]:
    """Words in a dialogue's partner/opener lines whose earliest teaching item sits more
    than ``gap_threshold`` items past what the dialogue requires, worst first.

    A diagnostic for authors (the concept may be taught too late, or only inside a fixed
    phrase), never an eligibility gate.
    """
    word_to_items: dict[str, list[tuple[int, str]]] = {}
    for it in cur.items:
        for w in _DIALOGUE_WORD_RE.findall(it.target):
            word_to_items.setdefault(w.lower(), []).append((it.order, it.id))
    for lst in word_to_items.values():
        lst.sort()

    findings = []
    for d in cur.dialogues:
        req_orders = [cur.by_id[i].order for i in d.required_items if i in cur.by_id]
        base = max(req_orders) if req_orders else 0
        lines = [t.opener for t in d.turns if t.opener] + [t.partner for t in d.turns if t.partner]
        used = {w.lower() for w in _DIALOGUE_WORD_RE.findall(" ".join(lines))} - _DIALOGUE_PROPER_NAMES
        for w in used:
            cands = word_to_items.get(w)
            if not cands:
                continue  # taught nowhere at all -- test_dialogue_lines_stay_within_taught_vocabulary catches this
            order, item_id = cands[0]
            gap = order - base
            if gap > gap_threshold:
                findings.append({"dialogue": d.id, "word": w, "item": item_id, "item_order": order, "dialogue_base": base, "gap": gap})
    findings.sort(key=lambda f: -f["gap"])
    return findings


def part_before_whole_report(cur: Curriculum) -> list[dict]:
    """Items the learner meets as "something new" after a phrase that already contains them
    (G13, lesson 13 feedback: «Hvenær?» came as a new item after «Hvenær leggjum við af
    stað?»). An item A is a part of item B when A's words occur in B's words in the same
    order, and A is taught after B (``A.order > B.order``) with no ``prereqs`` path from B
    to A. Worst first (the gap in items between them).

    A diagnostic for authors, never an eligibility gate: most parts are function words or
    question words taught late as items of their own, and moving them is a curriculum edit
    (list A in B's ``prereqs`` and put A before B), not something to apply wholesale."""
    words = {i.id: [w.lower() for w in _DIALOGUE_WORD_RE.findall(i.target)] for i in cur.items}

    def needs(item_id: str, seen: set[str] | None = None) -> set[str]:
        seen = set() if seen is None else seen
        for p in cur.by_id[item_id].prereqs:
            if p not in seen:
                seen.add(p)
                needs(p, seen)
        return seen

    findings = []
    for b in cur.items:
        wb = words[b.id]
        closure = None
        for a in cur.items:
            wa = words[a.id]
            if a.id == b.id or a.kind == "construction" or not wa or len(wa) >= len(wb) or a.order <= b.order:
                continue
            if not any(wb[k : k + len(wa)] == wa for k in range(len(wb) - len(wa) + 1)):
                continue
            closure = needs(b.id) if closure is None else closure
            if a.id not in closure:
                findings.append({"whole": b.id, "whole_order": b.order, "part": a.id, "part_order": a.order, "gap": a.order - b.order})
    findings.sort(key=lambda f: (-f["gap"], f["whole"], f["part"]))
    return findings


def frame_gap_report(cur: Curriculum, span: int = 50) -> dict[str, list[dict]]:
    """Vocab items the learner is asked to produce long before anything uses them (#80).

    A vocab item's ladder only climbs past ``meaning`` in a *context*: a construction with a
    slot that takes one of its tags (recombine), or a dialogue that requires it. Its first
    context is the earliest such construction, or the earliest point a requiring dialogue
    becomes playable (its latest required item). Returns ``{"late": [...], "none": [...]}``:
    items whose first context comes more than ``span`` items after them, worst first, and
    items with no context at all, in curriculum order. Each entry: ``{"item", "order",
    "context", "context_order", "gap"}`` (context fields ``None`` for "none").

    A diagnostic for authors, never an eligibility gate: hearing a word in a partner line
    before producing it is fine; repeated bare production with no use is what it flags.
    """
    frames: dict[str, tuple[int, str]] = {}  # tag -> earliest construction taking it
    for c in cur.items:
        if c.kind == "construction":
            for tag in c.slots.values():
                if tag not in frames or c.order < frames[tag][0]:
                    frames[tag] = (c.order, c.id)
    dialogue_at: dict[str, tuple[int, str]] = {}  # item -> earliest dialogue requiring it
    for d in cur.dialogues:
        req = [cur.by_id[i].order for i in d.required_items if i in cur.by_id]
        base = max(req, default=0)
        for i in d.required_items:
            if i not in dialogue_at or base < dialogue_at[i][0]:
                dialogue_at[i] = (base, f"dialogue {d.id}")
    late, none = [], []
    for it in cur.items:
        if it.kind != "vocab":
            continue
        options = [frames[t] for t in it.tags if t in frames] + ([dialogue_at[it.id]] if it.id in dialogue_at else [])
        if not options:
            none.append({"item": it.id, "order": it.order, "context": None, "context_order": None, "gap": None})
            continue
        order, context = min(options)
        gap = max(0, order - it.order)
        if gap > span:
            late.append({"item": it.id, "order": it.order, "context": context, "context_order": order, "gap": gap})
    late.sort(key=lambda f: (-f["gap"], f["order"]))
    none.sort(key=lambda f: f["order"])
    return {"late": late, "none": none}
