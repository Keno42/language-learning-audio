"""#672: the cards that check whether the learner understands a partner's line worded as no lesson has said it (O2).

Each card is a partner line of a theme level the learner has played, in a wording not in the learner's ``heard_utterances``, with its
meaning and three meanings from other turns of the same theme to tap between. A line that says a number is left out (the pick-outs
hear numbers, #451), and so is one the trust check finds unusual (#631). The card says which of the line's words no item the learner
has met holds (names aside), for the misses to be read against them (H8).

The three other meanings are the theme's meanings ranked by a hash of the card's id and the meaning, first three: a meaning added to
the theme changes a card's choices only when it ranks above them, and an edit only where it touches them. A card's ``choices_key``
names its choices: the bot keeps the choices it showed with the tap, so a record reads the same whatever the curriculum becomes."""

from __future__ import annotations

import hashlib
import json
import re

from .content import Curriculum
from .learner import LearnerState
from .numbers import number_words
from .text import norm_utterance, words

CHOICES = 4  # the right meaning and three others


def _names(text: str) -> set[str]:
    """Capitalised words not at the start of a sentence: names («Anna»), never counted as unknown words."""
    found: set[str] = set()
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        found.update(w for w in words(sentence)[1:] if w[:1].isupper())
    return found


def _rank(card_id: str, meaning: str) -> str:
    return hashlib.sha256(f"{card_id}\0{meaning}".encode()).hexdigest()


def _meaning(line, known: str) -> str:
    return (line.meaning_ja if known == "ja" and line.meaning_ja else line.meaning).strip()


def listen_cards(themes, cur: Curriculum, learner: LearnerState, known: str = "en", usual=None) -> list[dict]:
    """The cards, in the themes' order. ``usual``: the trust check's test of a line (None: every line passes)."""
    met_words: set[str] = set()
    for it in cur.items:
        if learner.has_met(it.id):
            for text in (it.target, getattr(it, "target_m", "") or ""):
                met_words.update(words(text, lower=True))
    cards: list[dict] = []
    for theme in themes:
        played = min(learner.themes_done.get(theme.id, 0), len(theme.levels))
        # every partner meaning of the theme, for the other choices: distinct, in the course's order
        pool: list[str] = []
        for level in theme.levels:
            for t in level.turns:
                if t.who == "partner" and not t.repeat:
                    for line in t.lines():
                        m = _meaning(line, known)
                        if m and m not in pool:
                            pool.append(m)
        for n in range(played):
            for k, t in enumerate(theme.levels[n].turns):
                if t.who != "partner" or t.repeat or t.probes:
                    continue
                for v, line in enumerate(t.lines()):
                    if line.probes or not line.say or number_words(line.say) or norm_utterance(line.say) in learner.heard_utterances:
                        continue
                    if usual is not None and not usual(line.say):
                        continue
                    right = _meaning(line, known)
                    turn_meanings = {_meaning(x, known) for x in t.lines()}  # another wording of this turn is not a wrong answer
                    others = [m for m in pool if m not in turn_meanings]
                    if not right or len(others) < CHOICES - 1:
                        continue
                    card_id = f"listen:{theme.id}:{n + 1}:{k + 1}:{v}"
                    picked = sorted(others, key=lambda m: _rank(card_id, m))[: CHOICES - 1]
                    choices = sorted([right, *picked], key=lambda m: _rank(card_id + "#order", m))
                    cards.append({
                        "id": card_id,
                        "theme": theme.id,
                        "level": n + 1,
                        "turn": k + 1,
                        "say": line.say,
                        "meaning": right,
                        "choices": choices,
                        "answer": choices.index(right),
                        "choices_key": hashlib.sha256(json.dumps(choices, ensure_ascii=False).encode()).hexdigest()[:12],
                        "unknown_words": [w for w in dict.fromkeys(words(line.say)) if w.lower() not in met_words and w not in _names(line.say)],
                    })
    return cards
