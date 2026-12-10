"""The written review asks in its own words (#312).

A plan's ``review`` question takes its prompt from the lesson exercise that practised the item. For a generated sentence that is the lesson's spoken cue
(«Put it together yourself. Say: …», «In a sentence. Say: …», «Use the pattern again. Say: …», «Your turn. Say: …»). Those cues tell the listener how the
exercise relates to the one before it; read the next morning one question at a time there is no exercise before, and the cue is noise or a false link.
So every prompt that is a lesson cue becomes the meaning in the review's own form («How do you say: …»); a situation, and any other prompt, is kept.

A situation is kept with the answer's meaning after it (#559): with no scene around it the next morning, «Your friend suggests a taxi. Say you'll go
by bus instead.» does not say which sentence to give. Where the instruction does not already hold the meaning's words, the review adds «Meaning:
We'll go by bus.». It is named the meaning, not the words: an item's ``meaning`` is what it says in the learner's language, and «Ég hef það gott.»
is «I'm doing well.», not literally so. An item that answers a partner's line is asked with that line in Icelandic instead, which is what tells
two close answers apart (#627).

An instruction is asked the other way (#666, the owner's choice of 2026-12-03): the learner needs to understand it when heard and never says it,
so the review shows its Icelandic, which the bot can play (``listen``), and the answer is what it means."""

from __future__ import annotations

import re

from .prompts import Prompts
from .text import norm_utterance

# the prompt keys that are the lesson's cues about how an exercise relates to the one before (and the hint / cloze lead-ins, which rely on audio)
LESSON_CUE_KEYS = ("recombine_new", "recombine", "recombine_again", "recombine_vocab_was", "recombine_vocab_again", "hinted", "cloze")  # «_was»: a cue no longer said, still in queued questions


def _templates(prompts: Prompts) -> list[re.Pattern]:
    out = []
    for key in LESSON_CUE_KEYS:
        val = prompts.data.get(key)
        for t in val if isinstance(val, list) else ([val] if val else []):
            if "{meaning}" not in t:
                continue
            before, after = t.split("{meaning}", 1)
            out.append(re.compile(rf"^{re.escape(before)}(?P<meaning>.+?){re.escape(after)}$", re.S))
    return out


def speaker_form(prompt: str, prompts: Prompts) -> tuple[str | None, str]:
    """``(gender, the rest)`` of a prompt that names the speaker's form («As a woman: …»), else ``(None, prompt)``."""
    for gender in ("f", "m"):
        template = prompts.data.get(f"speak_as_{gender}")
        if isinstance(template, str) and "{prompt}" in template:
            before, after = template.split("{prompt}", 1)
            if prompt.startswith(before) and prompt.endswith(after) and len(prompt) > len(before) + len(after):
                return gender, prompt[len(before) : len(prompt) - len(after)]
    return None, prompt


def lesson_cue_meaning(prompt: str, prompts: Prompts) -> str | None:
    """The meaning inside a prompt that is a lesson cue, else None; behind the speaker's form too («As a man: In a sentence. Say: …»)."""
    rest = speaker_form(prompt.strip(), prompts)[1]
    for pattern in _templates(prompts):
        m = pattern.match(rest.strip())
        if m:
            return m.group("meaning")
    return None


# a meaning's words that need not be in the instruction; its pronouns must («Say you'll go by bus.» does not say «We'll go by bus.»)
_ARTICLES = frozenset({"a", "an", "the"})


def _holds_meaning(situation: str, meaning: str, lang: str) -> bool:
    """Whether the situation already says the meaning: in English every word of the meaning but an article is in it; in another
    language (no spaces to split on) the meaning itself is."""
    if lang != "en":
        return meaning.strip().rstrip("。.!?！？") in situation
    words = lambda text: re.findall(r"[^\W\d_]+(?:'[a-z]+)?", text.casefold())
    said = set(words(situation))
    return all(w in said for w in words(meaning) if w not in _ARTICLES)


def partner_line(item, cur) -> str | None:
    """The partner's line the item answers (``prompt_by``: «Hvernig hefurðu það?» for «Ég hef það gott.»), else None."""
    by = getattr(item, "prompt_by", None)
    partner = cur.by_id.get(by) if cur is not None and by else None
    return partner.target if partner is not None else None


def with_literal(situation: str, item, prompts: Prompts, cur=None) -> str:
    """``situation`` as the written review asks it. An item that answers a partner's line gets that line after it, in the target language: it is
    the context that decides which of two close answers is wanted («Hvernig hefurðu það?» for «Ég hef það gott.», «Hvað segirðu gott?» for «Allt
    gott, takk.», both «how you're doing» in English; #627), and no meaning line. Any other gets the item's meaning after it, named as its meaning,
    unless the situation already says it (#559)."""
    partner = partner_line(item, cur)
    if partner:
        return prompts.get("review_partner", situation=situation.rstrip(), partner=partner)
    meaning = (getattr(item, "meaning", "") or "").strip()
    if not meaning or "{" in meaning or _holds_meaning(situation, meaning, prompts.lang):
        return situation
    return prompts.get("review_literal", situation=situation.rstrip(), meaning=meaning)


def _situations(item) -> list[str]:
    return [s for s in [item.situation, *(item.situations or []), getattr(item, "partner_cue_situation", "")] if isinstance(s, str) and s]


def literal_prompt(question: dict, cur, prompts: Prompts) -> str:
    """A question about one item whose prompt is one of the item's situations (behind the speaker's form, «As a woman: …») gets the literal
    meaning; any other prompt is kept."""
    prompt, items = question.get("prompt"), question.get("items") or []
    item = cur.by_id.get(items[0]) if cur is not None and len(items) == 1 else None
    if item is None or not isinstance(prompt, str):
        return prompt
    gender, rest = speaker_form(prompt.strip(), prompts)
    if rest.strip() not in [s.strip() for s in _situations(item)]:
        return prompt
    literal = with_literal(rest.strip(), item, prompts, cur)
    return prompts.get(f"speak_as_{gender}", prompt=literal) if gender else literal


def review_prompt(prompt: str, prompts: Prompts, target_lang: str) -> str:
    """The prompt as the review asks it: a lesson cue becomes the meaning in the review's form (the first «meaning» wording, so it is the same every time), anything else is kept.
    The speaker's form in front of it stays («As a man: How do you say: …»): the answer's words depend on it."""
    meaning = lesson_cue_meaning(prompt, prompts)
    if meaning is None:
        return prompt
    val = prompts.data["meaning"]
    template = val[0] if isinstance(val, list) else val
    gender = speaker_form(prompt.strip(), prompts)[0]
    reworded = template.format(meaning=meaning, language=prompts.language_name(target_lang))
    return prompts.get(f"speak_as_{gender}", prompt=reworded) if gender else reworded


def reword_review(review: list[dict], prompts: Prompts, target_lang: str, cur=None) -> list[dict]:
    """``review`` with every lesson-cue prompt in the review's own words, and with ``cur`` a situation with its meaning (new dicts; the
    input is not changed)."""
    out = [{**q, "prompt": review_prompt(q["prompt"], prompts, target_lang)} if isinstance(q.get("prompt"), str) else q for q in review]
    out = [{**q, "prompt": literal_prompt(q, cur, prompts)} if cur is not None and isinstance(q.get("prompt"), str) else q for q in out]
    return [{**q, "prompt": look_alike_prompt(q, cur, prompts)} if cur is not None and isinstance(q.get("prompt"), str) else q for q in out]


def look_alike_prompt(question: dict, cur, prompts: Prompts) -> str:
    """#657: a question whose answer is one item of a look-alike group, with literal words, gets them with the question: the English alone
    could ask for another of its group («I'm doing well.» and «I'm OK.»). Not when the partner's line it answers is shown in the question: that
    decides it (a situation's question shows it; a meaning's does not)."""
    prompt, items = question.get("prompt"), question.get("items") or []
    item = cur.by_id.get(items[0]) if len(items) == 1 else None
    if item is None or not item.look_alike or not item.literal or not isinstance(prompt, str):
        return prompt
    partner = partner_line(item, cur)
    if partner and prompts.get("review_partner", situation="", partner=partner).strip() in prompt:
        return prompt  # the partner's line shown with the question already decides which answer is wanted (#627)
    answer = question.get("answer").strip() if isinstance(question.get("answer"), str) else None
    if answer not in (item.target.strip(), (item.target_m or "").strip()):
        return prompt
    return prompts.get("review_look_alike", prompt=prompt, literal=item.literal)


# an instruction's meaning names it an instruction and gives its own words (#583, pinned by tests/test_commands.py): what the review takes as its answer
_INSTRUCTION_WORDS = (re.compile(r'the instruction "(?P<words>.+)"', re.S), re.compile(r"指示の「(?P<words>.+)」", re.S))


def instruction_words(item) -> str:
    """An instruction's own words in the learner's language, from its meaning ('the instruction "Repeat"' → «Repeat», «指示の「繰り返してください」» →
    «繰り返してください»); the meaning as it is when it has neither form."""
    meaning = (getattr(item, "meaning", "") or "").strip()
    for pattern in _INSTRUCTION_WORDS:
        m = pattern.fullmatch(meaning)
        if m:
            return m.group("words").strip()
    return meaning


def instruction_question(item, prompts: Prompts) -> dict:
    """#666: the written review's question about an instruction: its Icelandic shown and played (``listen``), its meaning the answer. It is never
    asked from its meaning, so nothing else goes with the answer (no other right lines, no literal words)."""
    return {"prompt": prompts.get("review_instruction", line=item.target), "answer": instruction_words(item), "listen": item.target, "also": [], "literal": ""}


def ask_instructions_by_meaning(review: list[dict], cur, prompts: Prompts) -> list[dict]:
    """``review`` with every question whose items are all instructions asked for what it means (``instruction_question``): the instruction whose
    line is the question's answer, else its first («Segðu hverja setningu.» for the question that also names «Segðu.», its part). Any other
    question is kept as it is (new dicts for the ones changed; the input is not changed)."""
    out = []
    for q in review:
        items = [cur.by_id.get(i) for i in q.get("items") or []]
        if not items or not all(it is not None and it.command for it in items):
            out.append(q)
            continue
        answer = norm_utterance(q["answer"]) if isinstance(q.get("answer"), str) else None
        item = next((it for it in items if norm_utterance(it.target) == answer), items[0])
        out.append({**q, **instruction_question(item, prompts)})
    return out


def lesson_cue_count(review: list[dict], prompts: Prompts) -> int:
    """The daily read's row: review prompts that still carry a lesson cue (0 expected)."""
    return sum(1 for q in review if isinstance(q.get("prompt"), str) and lesson_cue_meaning(q["prompt"], prompts) is not None)


def restore_transform_sources(review: list[dict], cur, prompts: Prompts) -> tuple[list[dict], list[dict]]:
    """Repair legacy instruction-only questions using a unique authored input for their saved answer.

    Already complete questions are left alone. Missing or ambiguous matches are reported for
    inspection; never choose another example's input or change the saved answer.
    """
    out, report = [], []
    for original in review:
        q = dict(original)
        out.append(q)
        prompt, answer = q.get("prompt"), q.get("answer")
        if q.get("bonus") or not isinstance(prompt, str) or not isinstance(answer, str):
            continue
        sources: set[str] = set()
        matched_instruction = False
        for item_id in q.get("items", []):
            item = cur.by_id.get(item_id)
            if item is None or item.kind != "transform":
                continue
            for example in item.examples:
                genders = ("f", "m") if example.source_m or example.result_m else (None,)
                for gender in genders:
                    instruction = item.instruction
                    if example.result_m:
                        instruction = prompts.get(f"speak_as_{gender}", prompt=instruction)
                    if prompt.strip() != instruction.strip():
                        continue
                    matched_instruction = True
                    result = example.result_m if gender == "m" and example.result_m else example.result
                    if norm_utterance(answer) == norm_utterance(result):
                        source = example.source_m if gender == "m" and example.source_m else example.source
                        sources.add(source)
        if not matched_instruction:
            continue
        if len(sources) == 1:
            q["prompt"] = f"{prompt.rstrip()}\n{next(iter(sources))}"
            report.append({"items": q["items"], "kind": "transform_source_restored"})
        else:
            report.append({"items": q["items"], "kind": "transform_source_unresolved", "matches": len(sources)})
    return out, report
