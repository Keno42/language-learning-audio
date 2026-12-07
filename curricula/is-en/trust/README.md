# Word pairs looked up in Icelandic texts, and lines a native speaker confirmed

`pairs.json` says, for each pair of neighbouring words the course says (`pairs`) and each word that stands alone in a line (`words`),
how many corpora of present-day Icelandic have it; 0 means none. It is made by `tools/attest_pairs.py`. `confirmed.toml` lists the lines a
native speaker confirmed, and `attested.toml` the patterns Icelanders used in conversation. Both are read offline by `audiolesson/trust.py` (the trust check; the owner's rule of 2026-11-28: a line whose
every pair is found in texts Icelanders wrote counts as checked, and so does a line a native speaker confirmed, #631).

## Lines a native speaker confirmed

Travel phrases are rare in written texts, so a good line can have a pair no corpus has («Hvenær er útritun?»: «er útritun»). A teacher's
yes to such a line goes in `confirmed.toml`, one `[[confirmed]]` table a line: `line`, exactly as the course says it, and `source`, the
issue that records the confirmation («#673»). Nothing else goes in an entry: no name, no date. The yes is for that line as written, not
for its pairs: another line with the same pair is still judged by the texts. `validate` fails on a confirmed line the course does not say,
so a line reworded later needs its entry corrected or dropped.

## Patterns heard in conversation

`attested.toml` records the patterns and idioms Icelanders used in the owner's conversations with a native speaker (#700). Each entry is a
fragment, never a sentence: lower case, «…» where its words vary («komdu með …», «kaupa í matinn»), with no name, no number and no date,
and `by`, «native» (a native speaker wrote it) or «learner» (the learner wrote it and a native speaker understood it), and `source`, the
issue. The pairs and lone words of a pattern's fixed words count as found: the trust check does not flag them, whatever the corpora say.
Nothing else reads the file.

## Where the counts come from

The corpora of the Árni Magnússon Institute for Icelandic Studies (Stofnun Árna Magnússonar í íslenskum fræðum), searched through their
public Korp service at https://malheildir.arnastofnun.is:

- Risamálheild, the Icelandic Gigaword Corpus: forums and blogs, news, books, journals, parliament and Wikipedia;
- Mörkuð íslensk málheild (the Tagged Icelandic Corpus): blogs, transcribed speech, e-mail, web texts, newspapers and books;
- the Icelandic side of the parallel corpora: subtitles.

A pair is looked up in everyday writing first (the forums, blogs, speech and subtitles above), then, when none of those has it, in every
corpus listed, and a pair with a number word once more with the number in digits, as texts write ages, prices and times («ertu átján» is
found as «Ertu 18 ára?»). Old texts, laws and court rulings are not searched. Only whether a corpus has the pair is asked (the search stops at its
first hit), so a count is a number of corpora, not of occurrences.

## What is kept, and what is not

Only the counts. No sentence or excerpt of any corpus is copied into this repository. The lookup sends the course's own words to the
service, one request at a time with a pause; please keep it so (`--pause`).

## How a line is cut

`audiolesson.trust.parts`: the line's words, lower-cased; punctuation, a digit or a hyphen ends a stretch, so no pair crosses it; a word
alone in its stretch is looked up as a word; a word with a capital letter that does not start a sentence is a proper name (the persona's
«Yuki», «Hekla»): it ends a stretch too, so it is in no pair, and a word it leaves alone is looked up as a word.
