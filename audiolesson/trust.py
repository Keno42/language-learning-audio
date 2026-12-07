"""Trust in a target-language line: whether Icelanders write its words side by side (the owner, 2026-11-28; G10, #631).

No fluent speaker has reviewed most of the course (G10). The owner's rule: a line whose every pair of neighbouring words is found in
texts Icelanders wrote counts as checked. The pairs are looked up by ``tools/attest_pairs.py`` in the corpora of the Árni Magnússon
Institute (Risamálheild and others: forums, blogs, subtitles, Wikipedia, news, books, parliament; about 2.5 billion words) and kept in
``<curriculum>/trust/pairs.json``, so ``validate``, the planner and the tests run offline.

A line is **trusted** when every pair is found, or when a native speaker confirmed it (``<curriculum>/trust/confirmed.toml``, #631:
travel phrases good Icelandic written texts lack, «Hvenær lokar safnið?»), **unusual** when one pair (or a word standing alone) is found in
no text, and **unknown** while one is not looked up yet. Pairs are taken inside a stretch of words: punctuation and digits end a stretch, so «Takk.
Þú …» and «klukkan 5 í dag» make no pair across them, and a word alone in its stretch («Vá!») is looked up as a word. A proper name (a
capital letter not at the start of a sentence: «Hekla», the persona's «Yuki») is no evidence either way: it ends a stretch as punctuation
does, so no pair with it is asked, and a word it leaves alone is looked up as a word. ``course_lines`` lists every line the course can say, the sentences its patterns make included, for the tool and the report.
"""

from __future__ import annotations

import json
import re
import tomllib
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

from .content import CurriculumError
from .text import WORD

FILE_NAME = "pairs.json"
CONFIRMED_NAME = "confirmed.toml"
ATTESTED_NAME = "attested.toml"
ATTESTED_BY = ("native", "learner")
TOOL_HINT = "python tools/attest_pairs.py <curriculum>"
_SOURCE = re.compile(r"#\d+")  # the issue that records a confirmation («#673»): the record names no person and no date
# a stretch of words ends at any character that is neither a letter nor white space: punctuation, a digit, a hyphen
_BREAK = re.compile(r"[^\w\s]|[\d_]")
_SENTENCE_END = re.compile(r"[.?!…:]\s*$")
_SPAN = re.compile(r"«([^»]+)»")


def table_path(curriculum_dir: str | Path) -> Path:
    return Path(curriculum_dir) / "trust" / FILE_NAME


@dataclass(frozen=True)
class Parts:
    """What a line is judged by: its pairs of neighbouring words and its words standing alone, lower-cased."""

    pairs: tuple[str, ...]
    words: tuple[str, ...]


def parts(text: str) -> Parts:
    """The pairs and lone words of ``text`` («Vá! Útsýnið er fallegt.» → pairs «útsýnið er», «er fallegt»; word «vá»)."""
    pairs: list[str] = []
    alone: list[str] = []
    run: list[str] = []
    named: list[bool] = []

    def close() -> None:
        # a proper name ends a stretch as punctuation does: the words on each side are judged without it, and a word left alone by it is
        # looked up as a word («Komdu, Yuki minn!»: «minn»), never passed over
        piece: list[str] = []
        for word, name in [*zip(run, named), ("", True)]:
            if not name:
                piece.append(word)
                continue
            if len(piece) == 1:
                alone.append(piece[0])
            pairs.extend(f"{a} {b}" for a, b in zip(piece, piece[1:]))
            piece = []
        run.clear()
        named.clear()

    pos = 0
    for m in WORD.finditer(text):
        between = text[pos:m.start()]
        if _BREAK.search(between):
            close()
        before = text[:m.start()]
        sentence_start = not before.strip() or bool(_SENTENCE_END.search(before))
        run.append(m.group(0).lower())
        named.append(m.group(0)[:1].isupper() and not sentence_start)
        pos = m.end()
    close()
    return Parts(tuple(pairs), tuple(alone))


@dataclass
class Verdict:
    status: str  # "trusted", "unusual" or "unknown"
    absent: list[str] = field(default_factory=list)  # pairs and lone words no text has
    missing: list[str] = field(default_factory=list)  # pairs and lone words not looked up yet


@dataclass
class Trust:
    """The looked-up pairs and words: how many corpora have each (0: none); and the lines a native speaker confirmed, each with the issue
    that records it."""

    pairs: dict[str, int] = field(default_factory=dict)
    words: dict[str, int] = field(default_factory=dict)
    confirmed: dict[str, str] = field(default_factory=dict)  # a line as the course says it → its issue («#673»)
    # #700: the pairs and lone words of the patterns Icelanders used in conversation (``attested.toml``), each counted as found
    attested_pairs: frozenset[str] = frozenset()
    attested_words: frozenset[str] = frozenset()

    def verdict(self, text: str) -> Verdict:
        if text.strip() in self.confirmed:
            return Verdict("trusted")  # #631: a native speaker's yes counts for the line as written, whatever texts lack its pairs
        p = parts(text)
        absent: list[str] = []
        missing: list[str] = []
        for key, table, heard in [(k, self.pairs, self.attested_pairs) for k in p.pairs] + [(k, self.words, self.attested_words) for k in p.words]:
            if key in heard:
                continue  # #700: used in conversation by a native speaker, or understood by one: found
            n = table.get(key)
            if n is None:
                missing.append(key)
            elif n == 0:
                absent.append(key)
        status = "unusual" if absent else "unknown" if missing else "trusted"
        return Verdict(status, absent, missing)

    def usual(self, text: str) -> bool:
        """Not unusual: every pair found, or not looked up yet (a line the lookup has not reached is not held back)."""
        return self.verdict(text).status != "unusual"


def load(curriculum_dir: str | Path) -> Trust | None:
    """The table beside the curriculum with its record of confirmed lines, or None when it has no table (a curriculum file, or no lookup
    made yet: nothing is held back, so there is nothing to confirm)."""
    path = table_path(curriculum_dir)
    if not path.exists():
        return None
    raw = json.loads(path.read_text(encoding="utf-8"))
    pairs, words = attested_parts(load_attested(curriculum_dir))
    return Trust(pairs=dict(raw.get("pairs", {})), words=dict(raw.get("words", {})), confirmed=load_confirmed(curriculum_dir),
                 attested_pairs=pairs, attested_words=words)


def confirmed_path(curriculum_dir: str | Path) -> Path:
    return Path(curriculum_dir) / "trust" / CONFIRMED_NAME


def load_confirmed(curriculum_dir: str | Path) -> dict[str, str]:
    """The lines a native speaker confirmed (#631): ``[[confirmed]]`` tables of ``line``, as the course says it, and ``source``, the issue that
    records the confirmation. Nothing else is allowed in an entry, so the record keeps no name and no date. ``validate`` checks that each line
    is one the course says."""
    path = confirmed_path(curriculum_dir)
    if not path.exists():
        return {}
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise CurriculumError(f"{path}: {e}") from None
    entries = raw.get("confirmed", [])
    if set(raw) - {"confirmed"} or not isinstance(entries, list):
        raise CurriculumError(f"{path}: only [[confirmed]] tables, each a line and its source")
    out: dict[str, str] = {}
    for n, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or set(entry) != {"line", "source"}:
            keys = sorted(entry) if isinstance(entry, dict) else type(entry).__name__
            raise CurriculumError(f"{path}: entry {n} has {keys}; an entry is its line and its source, nothing else (no name, no date)")
        line, source = entry["line"], entry["source"]
        if not isinstance(line, str) or not isinstance(source, str) or not line.strip() or not _SOURCE.fullmatch(source.strip()):
            raise CurriculumError(f"{path}: entry {n} needs a line and the issue that records it as its source («#673»), got {line!r}, {source!r}")
        line, source = line.strip(), source.strip()
        if line in out:
            raise CurriculumError(f"{path}: «{line}» is confirmed twice")
        out[line] = source
    return out


def attested_path(curriculum_dir: str | Path) -> Path:
    return Path(curriculum_dir) / "trust" / ATTESTED_NAME


_PATTERN_WORDS = re.compile(r"^[^\W\d_]+(?:[ ’'][^\W\d_]+)*$")


def load_attested(curriculum_dir: str | Path) -> list[dict]:
    """#700: the patterns and idioms Icelanders used in the owner's conversations, ``[[attested]]`` tables of ``pattern``, ``by`` and ``source``.
    A pattern is a fragment in lower case, «…» where its words vary («komdu með …», «fara illa í mig»): never a sentence (no capital, no
    sentence-final punctuation), no name, no digit, so the record keeps the phrase and nothing of the conversation. ``by`` is «native» (a
    native speaker wrote it) or «learner» (the learner wrote it and a native speaker understood it); ``source`` the issue that records it."""
    path = attested_path(curriculum_dir)
    if not path.exists():
        return []
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise CurriculumError(f"{path}: {e}") from None
    entries = raw.get("attested", [])
    if set(raw) - {"attested"} or not isinstance(entries, list):
        raise CurriculumError(f"{path}: only [[attested]] tables, each a pattern, by and source")
    seen: set[str] = set()
    for n, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or set(entry) != {"pattern", "by", "source"}:
            keys = sorted(entry) if isinstance(entry, dict) else type(entry).__name__
            raise CurriculumError(f"{path}: entry {n} has {keys}; an entry is its pattern, by and source, nothing else")
        pattern, by, source = entry["pattern"], entry["by"], entry["source"]
        if by not in ATTESTED_BY or not isinstance(source, str) or not _SOURCE.fullmatch(source.strip()):
            raise CurriculumError(f"{path}: entry {n} needs by in {ATTESTED_BY} and the issue that records it as its source («#700»)")
        pieces = [p.strip() for p in str(pattern).split("…")]
        if not isinstance(pattern, str) or pattern != pattern.lower() or not any(pieces) or not all(not p or _PATTERN_WORDS.match(p) for p in pieces):
            raise CurriculumError(f"{path}: entry {n}, {pattern!r}: a pattern is lower-case words, «…» where they vary; no sentence, name, digit or punctuation")
        if pattern in seen:
            raise CurriculumError(f"{path}: «{pattern}» is recorded twice")
        seen.add(pattern)
    return entries


def attested_parts(entries: list[dict]) -> tuple[frozenset[str], frozenset[str]]:
    """The pairs and lone words of the patterns' fixed words (``parts``: «…» ends a stretch, so no pair crosses a slot)."""
    pairs: set[str] = set()
    words: set[str] = set()
    for entry in entries:
        p = parts(entry["pattern"])
        pairs.update(p.pairs)
        words.update(p.words)
    return frozenset(pairs), frozenset(words)


def save(curriculum_dir: str | Path, trust: Trust, about: dict) -> None:
    path = table_path(curriculum_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {**about, "pairs": dict(sorted(trust.pairs.items())), "words": dict(sorted(trust.words.items()))}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")


def spans(text: str) -> list[str]:
    """The target-language «spans» of a known-language text (a note, a reason, a lead); a «ja:…» span is the third language."""
    return [s for s in _SPAN.findall(text or "") if not s.startswith("ja:")]


def _filled_sentences(cur, c) -> Iterator[str]:
    """Every sentence pattern ``c`` makes: each combination of its slots' fills, in each form and each speaker's voice, its alternatives too."""
    from .exercises import _fills_repeat_a_word  # the builder's own rule: no two fills of a sentence share a word

    pools = [cur.items_with_tag(tag, c) for tag in c.slots.values()]
    authored = [dict(c.example), dict(c.situation_fill)]
    combos = [dict(zip(c.slots, combo)) for combo in product(*pools)]
    for ref in authored:  # an authored fill need not carry the slot's tag
        if ref and set(ref) == set(c.slots) and all(i in cur.by_id for i in ref.values()):
            combos.append({slot: cur.by_id[i] for slot, i in ref.items()})
    for fills in combos:
        if _fills_repeat_a_word(fills):
            continue
        for form in (None, *c.forms):
            if not cur.fits_form(c, fills, form):
                continue
            for speaker in (None, "m"):
                yield cur.resolve_slots(c, fills, speaker, form)[0]
        for speaker in (None, "m"):
            yield from cur.resolve_alternatives(c, fills, speaker)


def course_lines(cur, themes: Iterable = ()) -> list[tuple[str, str]]:
    """``(line, where)`` for every target-language line the course can say aloud, each line once: items and their alternatives, the
    sentences patterns make, authored dialogues, the themes' turns and their variants and listening lines, contrasts, and the «spans» of
    notes, reasons and leads. ``where`` names the first place the line comes from."""
    seen: dict[str, str] = {}

    def add(text: str, where: str) -> None:
        text = (text or "").strip()
        if text and "{" not in text and text not in seen:
            seen[text] = where

    for it in cur.items:
        if it.kind == "construction" and it.slots:
            for s in _filled_sentences(cur, it):
                add(s, f"pattern {it.id}")
        else:
            add(it.target, f"item {it.id}")
            add(it.target_m, f"item {it.id}")
            for a in it.alternatives:
                add(a, f"item {it.id}")
        add(it.partner_cue, f"item {it.id}")
        for v in list(it.said_of.values()) + list(it.subjects.values()) + [it.subjects_base]:
            add(v, f"item {it.id}")
        for e in it.examples:
            for s in (e.source, e.result, e.source_m, e.result_m):
                add(s, f"item {it.id}")
        for s in spans(it.form_reason):
            add(s, f"item {it.id} (reason)")
    for d in cur.dialogues:
        for t in d.turns:
            for s in (t.opener, t.partner, t.expect_text, t.expect_text_m):
                add(s or "", f"dialogue {d.id}")
    for n in cur.notes:
        for s in spans(n.text) + spans(n.text_plain):
            add(s, f"note {n.id}")
    for c in cur.contrasts:
        for s in spans(c.lead):
            add(s, f"contrast {c.id}")
        for ln in c.lines:
            add(ln.target, f"contrast {c.id}")
            add(ln.answer, f"contrast {c.id}")
    for th in themes:
        for n, lv in enumerate(th.levels, 1):
            for t in lv.turns:
                where = f"theme {th.id}:{n}"
                add(t.say_m, where)
                for ln in t.lines() + t.listen_lines():
                    add(ln.say, where)
    return sorted(seen.items(), key=lambda kv: kv[1])
