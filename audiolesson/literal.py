"""#627: the items whose meaning holds a word their target does not say, or lacks one it says, so their literal words may need authoring
(``Item.literal``) or their English may say them (#624's rule).

An English meaning that says «is» / «I'm», «my» / «your» or «not» where the Icelandic has no form of «vera», no possessive and no «ekki»
names words the Icelandic lacks («Ég hef það gott.» "I'm doing well", «Ég sakna fjölskyldunnar.» "I miss my family"). The list is a
candidate list for authoring, not a check: an item whose words do match its meaning, said another way, is left as it is.
"""
from __future__ import annotations

import re

# (English words of the meaning, the Icelandic words that say them): a meaning word without one of its Icelandic words is not in the target
_RULES_IS_EN = (
    ({"i'm", "you're", "it's", "we're", "they're", "he's", "she's", "what's", "am", "is", "are", "isn't", "aren't"},
     r"\b(er|ert|ertu|erum|eruð|eru|var|varst|vorum|voru|vera|sé|séu)\b"),
    ({"my", "your", "our", "their", "his", "mine", "yours"},
     r"\b(minn|mín|mitt|mína|mínum|mínu|minni|mínar|mínir|þinn|þín|þitt|þína|þínum|þínu|þínar|okkar|ykkar|þeirra|hans|hennar|sinn|sín|sitt)\b"),
    ({"don't", "doesn't", "didn't", "can't", "won't", "not", "no"}, r"\b(ekki|enginn|engin|ekkert|engan|nei|aldrei)\b"),
)


# #662: «eiga að» ('to be to', what should be done) said in the target with no word of it in the meaning: «Hvar á ruslið að fara?» read
# "Where does the rubbish go?", and the learner built «Hvar fer ruslið?» from the English
_EIGA_AD = re.compile(r"\b(á|átt|eigum|eigið|eiga|ætti|ættir|ættum)\b(\s+\w+){0,2}\s+að\s+\w+")
_EIGA_AD_SAID = {"supposed", "should", "must", "ought", "have", "has", "meant"}


def missing_words(item) -> list[str]:
    """The words of ``item``'s meaning (its first rendering, brackets and slots left out) that its target does not say, and «eiga að» when the
    target says it and the meaning has no word for it."""
    meaning = re.sub(r"\{[^}]*\}|\([^)]*\)", "", item.meaning.split(" / ")[0]).lower()
    target = item.target.lower()
    if _EIGA_AD.search(target) and re.search(r"\bsupposed\b", meaning):  # «I'm supposed to», «Where is … supposed to» say «eiga að», not «vera»
        meaning = re.sub(r"\b(i'm|am|is|are|you're|we're|it's|he's|she's)\b", "", meaning)
    words = set(re.findall(r"[a-z']+", meaning))
    lack = [w for said, pattern in _RULES_IS_EN for w in sorted(words & said) if not re.search(pattern, target)]
    if _EIGA_AD.search(target) and not (words & _EIGA_AD_SAID or re.search(r"\b(am|is|are) to\b", meaning)):  # «when you are to speak»
        lack.append("eiga að")
    return lack


def candidates(cur) -> list[tuple[object, list[str]]]:
    """The phrases and words with no ``literal`` whose meaning holds words their target lacks (an Icelandic course taught in English)."""
    if (cur.target_lang, cur.known_lang) != ("is", "en"):
        return []
    out = []
    for it in cur.items:
        if it.kind in ("phrase", "vocab") and "{" not in it.target and not it.literal and (lack := missing_words(it)):
            out.append((it, lack))
    return out


def with_literal_words(cur, review: list[dict]) -> list[dict]:
    """#627: every written question carries ``literal``, worked out afresh: the item's authored literal words when its answer is that one item's
    target, else "" (a longer sentence's answer, or an item with none). Never a value the question came in with: a refined answer or a removed
    literal would leave it beside an answer it does not describe, and "" tells the bot to drop the one it stored."""
    out = []
    for q in review:
        items = q.get("items") or []
        it = cur.by_id.get(items[0]) if len(items) == 1 else None
        answer = q.get("answer").strip() if isinstance(q.get("answer"), str) else None
        words = it.literal if it is not None and it.literal and answer in (it.target.strip(), (it.target_m or "").strip()) else ""
        out.append({**q, "literal": words})
    return out
