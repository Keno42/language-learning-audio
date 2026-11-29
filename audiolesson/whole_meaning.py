"""#643 (the instruction language per learner): a part's taught sentence (``learned_wholes``, ``wholes_taught``) keeps the items it was made of, so
its meaning is read from the curriculum in the language the lesson is given in, not the one it was taught in.

A sentence taught through a line («Hvenær fer strætó?») means what the line means; one taught through a pattern means what the pattern means with
its fills («Þetta er {adj}.» with «hættulegt»: "This is dangerous."). A record kept before the fills were (``through``, ``answer``, ``meaning``
only) has them worked out from its answer: the fills whose sentence is the answer, word for word. A sentence the current curriculum no longer
makes keeps its stored meaning."""
from __future__ import annotations

from itertools import product

from .text import WORD, norm_utterance


def _words(text: str) -> set[str]:
    return {w.lower() for w in WORD.findall(text)}


def fills_of(cur, construction, answer: str) -> dict | None:
    """The fills, by slot, that make ``construction``'s sentence ``answer`` (in a woman's or a man's words), or None."""
    if not construction.slots:
        return {}
    said = norm_utterance(answer)
    words = _words(answer)
    options = []
    for slot, tag in construction.slots.items():
        fits = [it for it in cur.items_with_tag(tag, construction)
                if _words(it.target) <= words or (it.target_m and _words(it.target_m) <= words)
                or any(_words(f) <= words for f in it.gender_forms.values())]
        if not fits:
            return None
        options.append([(slot, it) for it in fits])
    for combo in product(*options):
        fills = dict(combo)
        try:
            if any(norm_utterance(cur.resolve_slots(construction, fills, speaker)[0]) == said for speaker in (None, "m")):
                return fills
        except (KeyError, ValueError):
            continue
    return None


def record(construction, fills: dict) -> dict:
    """The fills of a taught sentence as its record keeps them: slot -> item id ({} for a line)."""
    return {slot: it.id for slot, it in fills.items()} if construction.slots else {}


def meaning(cur, whole: dict) -> str:
    """``whole``'s meaning in ``cur``'s language (its stored one when the curriculum cannot make it)."""
    through = cur.by_id.get(whole.get("through", ""))
    if through is None:
        return whole.get("meaning", "")
    if not through.slots:
        return through.spoken_meaning
    ids = whole.get("fills")
    fills = ({s: cur.by_id[i] for s, i in ids.items() if i in cur.by_id} if isinstance(ids, dict) else None)
    if fills is None or set(fills) != set(through.slots):
        fills = fills_of(cur, through, whole.get("answer", ""))
    if not fills and through.slots:
        return whole.get("meaning", "")
    return cur.resolve_slots(through, fills)[1]


def localized(cur, wholes: dict[str, dict]) -> dict[str, dict]:
    """Every taught sentence with its meaning in ``cur``'s language and its fills kept."""
    out = {}
    for i, whole in wholes.items():
        through = cur.by_id.get(whole.get("through", ""))
        w = dict(whole)
        w["meaning"] = meaning(cur, whole)
        if through is not None and through.slots and not isinstance(whole.get("fills"), dict):
            fills = fills_of(cur, through, whole.get("answer", ""))
            if fills:
                w["fills"] = record(through, fills)
        out[i] = w
    return out
