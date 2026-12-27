# Evidence of older lessons (archive of LEARNING-DESIGN §5)

This file holds §5.1–§5.83 (lessons 1–94), moved from `docs/LEARNING-DESIGN.md` §5 since 2026-10-15 with only their
references fixed. Older subsections move here as new ones are written (LEARNING-DESIGN §10 "Documents"), under their
own numbers, so a reference such as "§5.14" in any document finds it here. These are a dated record: a statement about what was built or open holds for its
lesson. Where things stand now is in LEARNING-DESIGN §4, §7 and §8.

### 5.1 Owner reviews of real lessons

| lesson | finding | led to |
|---|---|---|
| L3 | A grammar note named too many dimensions at once and closed with "back to the lesson" ("this *is* the lesson"). Long runs of isolated recall. | #34, #44 |
| L4 | `connect` produced «Ha?» → [English "and then"] → «Ég skil.»: two recalls, not a conversation. The same pair was replayed all lesson. | #48, #55 |
| L6 | The same prompts were replayed. «vegabréf» was drilled seven times as a bare word, with no frame to use it in. Asides were used up early. | #77–#87, #80 |
| L8 | Too many asides, some repeated. The voice's gender didn't match the gender in the English instruction. Numbers 1–4: masculine and neuter forms couldn't be told apart in the prompts. | One cap on all notes; #113 and the speaker-gender changes |
| L12 | Covered in §5.6. | #147, #148–#155 |

The early findings were mostly about form (prompts, pauses, coherence). From L6 on they are
about the shape of learning: words with no use, the same material every day, no context.

### 5.2 Report history (lessons 1–11)

- Reports exist for 8 of 11 lessons (3, 4, 6, 7, 8, 9, 10, 11).
- Lines marked not recalled, per lesson: L3 4, L4 4, L6 6, L7 3, and **none from L8 to L11**.
  By then the pace had dropped from 6 to 3–5. At the same time the bot started asking about
  every new item of the previous lesson before generating the next one. The data can't
  separate the two causes.
- **Longer phrases failed far more often.** Of the items introduced in L3–L7, 9 of 24 with
  three or more words failed at least once (fyrirgefðu, verði þér að góðu, gangi þér vel,
  eigðu góðan dag, hvað þýðir þetta?…). Of those with one or two words, 2 of 27 did. The
  numbers are small, but it is the clearest pattern in the data.
- **«迷った» (hesitated) has never been reported**: zero in the whole learner file. Since
  per-lesson outcomes were first stored (L8), every confirmed outcome is 言えた. A scale that
  only ever reads 言えた cannot tell easy from shaky (H10, §6.2).
- **New items per lesson are not the pace.** From L1 to L11 there were 8, 8, 14, 11, 11, 9,
  7, 9, 5, 6 and 8 new items, at paces of 6, 6, 6, 5, 6, 6, 5, 4, 3, 4 and 5. The extra arcs
  add up to half the pace again, and more when the fillers run out (H9, §7 G4).
- In L6 and L8, most of the due reviews did not fit into the lesson (34 of 42, 21 of 34).

### 5.3 The first feedback form (lesson 12)

- Load: "about right". Friction: "repetitive".
- Usable now: 2 of the 9 new items (Hvar er …?, safnið). Bring back sooner: none.
- The learner confirmed all four "same situation twice" candidates. All four were well-known
  review items: já, nei, Hvað kostar þetta?, Ekkert að þakka.
- Note: "I didn't hear «kaupa miða» nor «fara á safnið» during the lesson." Both were
  introduced in the first minute, practised three times within the first three minutes, and
  never came back, not even in the closing block. That was fixed in #147.
- **How the signal was misread.** The "same situation twice" candidate came from an
  automated audit (#130), and a lever to cap situation repeats had already been built on it
  (#141). When the learner confirmed the four candidates, that was read as a reason to turn
  the lever on. The owner then explained what was actually wrong: well-known items came back
  at all (§5.4), and the lesson had no context. Situations themselves are welcome. The lever
  was removed (#148). A candidate is a prompt for the learner's judgement, not a diagnosis
  of the cause (§6.2).

### 5.4 Recurrences: what simulation missed

- #94 found «Góðan daginn» in 30 of 30 simulated lessons, and PR #116 fixed it in
  simulation. In the real learner's path, with the trip ordering, real reports and later
  fillers, já, nei and hæ were still practised in every lesson from L1–L2 to L11. Their
  interval stayed at 7.2 days because early practice never moves the schedule. Replaying
  L12, they came 3–4 times each (#151).
- The same replay, after #147: each new item was practised in a burst of 5–8 recalls within
  five to eight minutes of its introduction. The next practice came 18–20 minutes later, in
  the closing block. Reviews came in urgency order, with no shared scene.

### 5.5 The GPT Voice pilots (#129)

- The repair phrases came out spontaneously.
- The most common clerk lines («Hvað má bjóða þér?», «Viltu poka?», «Viltu kvittun?») were
  not understood. That is the strongest evidence behind O2 and #134.
- The voice partner did not follow the script, turned into a teacher, and **produced
  transcripts that did not match what was said**. Nothing an LLM writes about a session
  counts as evidence.

### 5.6 What the requests after lesson 12 had in common

Within one day the owner raised several points:

- situation repeats shouldn't be capped;
- lessons lack context, and related items (já/nei, 1–5) aren't connected;
- «Sjáumst» should be extended with «á morgun»;
- já, nei and hæ keep coming back although reported 言えた;
- build patterns early (Má ég / Takk fyrir / Ég vil + fillings) to fill the time;
- only plausible scenes;
- numbers before languages the learner doesn't speak;
- no pause stretching;
- more trip scenes;
- colour words.

Answered one by one, they produced four issues and four PRs in a day, plus one in the bot. Read together, most
of them are one finding: **a lesson is assembled from an item count and an urgency queue,
not around anything the learner will do.** That is the gap behind H4 and #149. The
exceptions are content priorities (numbers, languages, colours, scenes) and two principles
(H7, and no pause stretching), which are recorded in §9.

### 5.7 The learner's answers (after lesson 12)

- **Why «迷った» is never used:** "Rather than hesitating to recall the right answer, I say
  'it's probably this!' without spending time, and I'm either right or wrong." The learner
  commits fast. The rating is binary in practice, and that suits an audio course whose
  answer pause is meant to be a natural one (O1). The scale works as designed; there is no
  "slow but right" category for this learner to report.
- **Short lesson or new material:** "Even somewhat new expressions: I want to get my ear used
  to them. In the end, language learning is time." With a caveat: long stretches of not
  understanding are hard. An occasional reminder that not everything has to be memorised
  would help. For example, when the previous review had many 言えなかった, say so in the
  lesson as reassurance.
- So spare time should become more to hear, not an early end. Hearing is meaning-focused
  input, the thinnest of the four strands (§4). It should come with a scene that carries
  the meaning (H8) and a word that full recall isn't expected (O5).

### 5.8 The first weekly read (lessons 7–12, the evening after lesson 12)

The first `/lesson-week` (site_update_notifier#59), read with §1's last checklist.

- **This week is the baseline.** No lesson in it was generated with #147, #148, #153, #154 or
  #157 (lesson 11 used language-learning-audio `f272343`, lesson 12 `8d8dfaa`). There is no
  prediction to check yet. The next reads compare with what follows.
- **Amount.** New items per lesson 7, 9, 5, 6, 8, 9, against paces 5, 4, 3, 4, 5, 6;
  lengths 28–31 minutes. The pace recovered from 3 to 6 over the week.
- **Next-day recall of new lines.** From lesson 9 on, every new item was answered: **19 of 19
  recalled** (lessons 9–11, five to eight new items each). In lesson 7 one new item failed
  (the other six have no stored answer), lesson 8 has no stored answers (per-item outcomes
  weren't stored before lesson 9), and lesson 12's await the next review. The report now
  tells these apart (site_update_notifier#62).
  - At five to eight new items, next-day recall is not what limits the learner: H9 shows no
    sign of overload. One of the two forms called the lesson light.
  - Two cautions. It may be a ceiling: the learner commits to an answer at once (§5.7), so
    the scale is lenient or the items are easy at this pace. And the pace had just been cut
    to 3–5 after the failures in lessons 3–7, so the items may be easier because there are
    fewer of them.
  - It doesn't say the pace should rise. The complaint is repetition and lack of context, not
    load (§5.3, §5.6). It does fit the learner's wish for more to hear (§5.7).
- **Long phrases.** Not recalled: 2 of 13 one-to-two-word items against 5 of 13 with three
  words or more. The earlier read (§5.2) counted every new item of lessons 3–7 and found 9 of
  24 against 2 of 27. The direction holds and the gap is smaller. All the failures are from
  lessons 3–7, the heavy early lessons (14, 11 and 11 new items), and there has been one
  since lesson 8, so phrase length and early load can't be told apart (G9). Too small to
  act on.
- **Scenario readiness.** Tier A, ten scenes: none ready, six practising, four untaught
  (café, public pool, essential signs, place names). Tier B, four scenes with cards: all
  untaught. Not alarming yet: the cards are shown three a day, a scene is ready only when
  every card was rated 言えた at its latest review, and most cards haven't been seen. The
  trip ordering began with lesson 12. This reading becomes informative after about two
  weeks (some thirty-five cards at three a day). If no scene is ready after three weeks,
  find out why.
- **Feedback.** Two forms: load "light" once and "about right" once; "repetitive" once; the
  note about two new items never heard (fixed in #147).
- **What the instrument couldn't show.** How often a well-known item came back, and how long
  a new item waited, were not in the report. It now has them (site_update_notifier#62). On
  the real lesson 12: isolated recall 64% of practice time, partner exchanges 10%; four
  reviewed items came back four times each (Allt gott, fimm, Góðan daginn, Takk); a new item
  (matseðilinn) waited 20 minutes between its early practice and the closing recall.

### 5.9 After the first lessons on the new version (reading cards, review length)

- **A reading card taught a rule with no example.** «Góða nótt · Sjáumst» stated the rule for
  *au*, but no listed word has one (the owner noticed it in the review). It was a data error
  that nothing could have caught: letters cards had no way to say which letters they teach.
  Fixed in language-learning-audio (split into ó and au cards; `validate` now checks that every
  rule has an example and every word a rule). Lesson for §11: a content check that only the
  learner can trigger is a missing check.
- **Review length (#133's "cards under three minutes").** The owner's estimate: the reading cards
  alone took under three minutes; the whole review took **six minutes or more**. Not timed
  (a felt duration), one day, and it includes scenario cards, which are spoken aloud. It is a
  lead for O5: about a fifth of the 30-minute lesson again, and the feedback must stay nearly
  effortless (§2). The bot doesn't record how long a review takes, so the next weekly reads
  can't say whether this is typical. Open question for the owner: is six minutes fine?

### 5.10 Lesson 13: the first lesson on the new version (replay of its export)

Lesson 13 was generated with bot `72be512` / LLA `9ef0933`, `--minutes 30`, no other lever, from
the trip profile. Figures are from the export's `script.json`, `plan.json` and
`learner.before.json`; the learner's remarks are from the feedback form.

- **The learner's words:** "the new expressions have no relation to each other, they are just
  lined up at random, so it is an Anki game." Also: the lesson was too short (about 24
  minutes); the failures of the last review got about one review each while every new
  expression, easy or hard, was repeated a great many times; «Hvenær?» came after
  «Hvenær leggjum við af stað?»; an English situation was given although the Icelandic
  question was already known; a line explained what the learner had just said. The form's
  "sooner" list named «Hvenær leggjum við af stað?», «hálka» and «matvörubúðin».
- **Length:** 1417 s = 23.6 minutes of the 30 requested (79%). `fit_max` is 1.0, so pauses only
  shrink, and nothing refills the lesson when the queue of useful items runs out (§5.7 asks for
  the time to go to hearing more).
- **Nine new items in five unrelated topics:** a shop, where one is from, asking the time,
  asking when one sets off, the weather and road ice. `pace` was 5 (§7, G4: the number of new
  items is not the pace). Each new item had 8–12 appearances and 77–199 s of the lesson.
- **Last review's failures had one or two:** the four items marked 言えなかった in lesson 12 got
  «kaupa miða» 2 appearances (21 s), «matseðilinn» 3 (25 s), «Get ég fengið …?» 4 (41 s) and
  «Má ég borga með korti?» 2 (24 s), against 8–12 appearances and 77–199 s for each new item.
  The same shape as lesson 12's "unheard" items, which had one early appearance each (§5.3).
  Practice follows the introduction and the stage ladder, not what the learner failed.
- **One scene text, said many times:** "Someone asks where you're from. Tell them you're from
  Japan." is narrated in at least seven exercises of the one lesson, and "You've said you're
  from Japan. Ask where she is from." in at least five. They are the authored `situation`
  texts of the items, played whenever the `situation` stage comes up. Neither is a lesson's
  theme; both stay English and in full however often they have been heard (the learner notes
  the same for the Icelandic question that is already known).
- **Sequencing:** «Hvenær?» is introduced at 597 s, the phrase «Hvenær leggjum við af stað?»
  at 303 s. The phrase's item has no `prereqs` entry for the word, though `hvenaer` is its
  first word. A data gap, not a planner choice.
- **Failures are forgotten after the next lesson (the learner's impression: "only the last
  review's 言えなかった come back").** In the model a confirmed failure sets the item back to
  tomorrow, with a lower ease (`learner.report`). From the next lesson on, every scheduled
  practice is *presumed* success again and the interval grows; nothing requires a confirmed
  recall before it does. Examples from `learner.before.json`: «Fyrirgefðu» failed in lessons 3
  and 4, and then had eight lessons of presumed success (17 successes, **0 confirmed recalls**),
  and is next due in eight days; «Hvað sagðirðu?» failed in 6 and 7 (18 successes, 1 confirmed
  recall); «Eigðu góðan dag.», «Gangi þér vel» and «Verði þér að góðu» failed in lessons 3–4 and
  have not been confirmed since either. None of the four appears in lesson 13. The Discord
  review asks about items due in its own queue and always the last lesson's new items, so an
  older failure is rarely asked again (G7). Confirmed evidence (§9, "Evidence") for these
  items is a failure and then silence.
- **What this says about H4:** the learner describes in their own words what the document
  calls G2: the lesson is a list of items, not an exchange they would have. It comes after a
  round of local fixes (§5.9) and the other remarks (allocation, scaffolds, order) have
  the same shape: each is a symptom of lessons built from items. It makes H4 the cause to
  fix first; the local patches are not the work.

Not yet measured: next-day recall of lesson 13's nine new items (the review comes with the next
`/lesson`), the length of the review (PR site_update_notifier#64 starts recording it), and what
fraction of the lesson's time the theme exchange would take.

### 5.11 Lesson 13 replayed after the fix-up batch (#162–#168)

Lesson 13 was bad enough that the changes after it were made as one batch, checked by replaying
lesson 13's export and continuing to lessons 14 and 15 before the learner's next lesson. They
are not separate experiments: the weekly read judges the batch as one change. The replay uses
the export's `learner.before.json` and arguments (the old code reproduces the real lesson: 128
exercises, 23.6 min). For lessons 14 and 15 it assumes every new item was recalled the next day,
and each open item with three or more words failed once more.

The batch also includes #170, which the weekly read judges with it: today's items come back by
time (not by exercise count); a short item is said alone at most three times and practised in
sentences (a pattern with a slot, else a known phrase that contains it); a lesson with nothing
else left lets the cap lapse; (until #218 b1) close variants of known items came in beyond the pace; a variant
is introduced as a form of one the learner has; `context` («Say: good, as in: This is good.») for
the 24 words of lessons 13–15; the same situation is narrated in full at most twice; asides are
about practised items only; and `max_listening_dialogues` is 4, not 2.

| | lesson 13 | lesson 14 | lesson 15 |
|---|---|---|---|
| length, before → after (min) | 23.6 → 28.6 | 28.9 → 29.3 | 26.7 → 28.3 |
| longest gap between introductions (min) | 4.9 → 4.7 | 7.4 → 2.7 | 9.1 → 2.8 |
| failed items practised (each) | – → 4–10 times, spread | → 4–8 | → 4–6 |
| most appearances of one new item | 12 → 12 | 12 → 10 | 10 → 8 |
| the same English situation, most narrations | 8 → 8 | 8 → 7 | 7 → 10 |

Fixed: the length, the failed items, the part before the whole, the recap of what the learner just
said. Not fixed in lesson 13: the repetition the learner named. Counted per new item of one or two
words, how often it was said **alone** against inside a sentence:

| item | alone | in a sentence | distinct sentences |
|---|---|---|---|
| Hvenær? | 9 | 0 | 0 |
| Klukkan hvað? | 9 | 1 | 0 |
| hálka | 7 | 4 | 1 |
| kalt | 6 | 4 | 2 |
| matvörubúðin | 6 | 4 | 1 |

«hálka» had seven recalls within about two minutes of its introduction, all at the same stage: today's
items are still reactivated by exercise counts (3, 5, 8, 13 exercises), the shape #162 removed for
open items. The owner, reading this: practising a word **alone** is what grates most; in a sentence it
is much better. A sentence may come five times or more, and the same word in slightly different
sentences might not be noticed even at ten. The same complaint came after lesson 6 («vegabréf»
drilled seven times as a bare word, §5.1), so it is a pattern, not one remark (G14).

### 5.12 Lesson 14: the first lesson heard on the batch (the baseline)

Lesson 14 was generated with LLA `175c76a`: #162–#174, not yet #175–#177. It is the first lesson
the learner heard on the post-lesson-13 batch. The figures are from its export, which a replay
reproduces exactly (145 exercises, 29.3 min); the lesson-13 column is the real lesson 13. This is the
reference for the next weekly read, which judges the batch as one change (§5.11).

| | lesson 13 | lesson 14 |
|---|---|---|
| length | 23.6 min | **29.3 min** |
| new items | 9 | 8 (one a cheap trip construction moved forward, «Klukkan er {hour}.») |
| a short new item said alone, most | 10 («Hvenær?») | **3** («peysu»: 3 alone, 5 in «Áttu peysu?») |
| most narrations of one English situation | 8 | 3 |
| «Quick review» announcements | 6 | 1 |
| longest gap between introductions | 4.9 min | 3.0 min |
| most appearances of one new item | 12 | 9 |
| generated sentences (plain / negative / question) | 21 (all plain) | 31 (27 / 4 / 0; the negative was taught in this lesson) |
| fitted open items | – | 5, practised ≥ 4 times each |
| listening dialogues | 0 | 2 |

- **The feedback form:** load «light» → **«about right»**; friction «repetitive, other» → «other»; "sooner":
  «Sérðu norðurljósin?», «Tekurðu kort?». The lesson-13 complaints (an Anki game, too short, failures
  barely reviewed, a part after its whole, English for a known question, a recap of what was just said)
  are not repeated.
- **The notes name three things, from two causes:**
  - «How do you say: It's {hour} o'clock.»: a mixed-review cue narrated a construction's raw template.
    A regression from #170 (#178).
  - «Say: A sweater, as in: Do you have a sweater?» at the close, after «Áttu peysu?» had been said five
    times. And a listening dialogue that told the learner «Það kostar fimm þúsund krónur.» and «Gætirðu
    talað hægar?», lines they can say. Both judge "can the learner say this?" per item from `knows()`,
    not per sentence from what they can produce (#179). It is the same shape as §5.10's «English for a
    known question».
- **Next-day review of lesson 13's nine new items:** 6 言えた, **3 迷った** («matvörubúðin», «Hvenær leggjum
  við af stað?», «Það er {weather}.»), 0 言えなかった. This is the first time «迷った» has been used at all
  (H10, §5.7).
- **Open items (#162):** the four failures of lesson 12 were asked the next day and recalled, so they
  are closed. The nine older ones («Fyrirgefðu», «Eigðu góðan dag», «Gangi þér vel»…) are still open:
  lesson 13 predates #162 and site_update_notifier#65, so they were neither practised nor asked. From
  lesson 14 on they are. How many close is a question for the next read.
- **Still open, structurally:**
  - the lesson's coherence (H4, #149 1b-ii: the theme exchange);
  - generative supply for this learner (G15). In replays of lessons 14–16 the learner meets one new
    construction a lesson at most. The core patterns the owner chose («Má ég …?», «Ég ætla að …»,
    «Viltu …?», `refresh`) are not reached on the trip ordering (#180).

### 5.13 Lesson 15: the first themed lesson the learner heard

Lesson 15 was generated with LLA `a82cbdc` (everything up to #195: the theme exchange and its variants,
parts against utterances, identical sentences counted). Its export reproduces exactly with
`tools/replay_lesson.py` (146 exercises, 29.1 min); the rows marked "transcript" are counted from the two
exported transcripts. Lesson 14 was generated before #186, so **this is the first lesson the learner heard
with a theme** (the supermarket, level 1, played twice).

| | lesson 14 | lesson 15 |
|---|---|---|
| length | 29.3 min | 29.1 min |
| new items | 8 | 9 |
| a short new item said alone, most | 3 | 3 («Varlega!» 3 alone + 3 in scenes, allowed for an utterance) |
| a part said alone after a sentence holding it (transcript) | 12 | 1 («skyr», held only by a theme line) |
| most times one sentence is said (transcript) | 10 | 9 |
| most narrations of one English situation | 3 | 2 |
| longest gap between introductions | 3.0 min | 3.5 min |
| generated sentences (plain / negative / question) | 31 (27 / 4 / 0) | 34 (19 / 11 / 4) |
| fitted open items | 5 | 5, practised ≥ 4 times each |
| theme | – | supermarket 1, twice (early assisted, late with the partner's line as the cue; since #210 the cue plays in both) |

- **The feedback form:** load «about right» (again); **friction: nothing ticked, the first time ever**;
  "sooner": «Er heitur pottur hérna?», «fallegt». Nothing in it describes the lesson as unrelated items.
- **The notes name two things:**
  - «heiti potturinn» / «heitur pottur»: the learner wanted the endings explained. Both forms came in
    the same lesson, two and a half minutes apart, and the only note on them is cultural (#198; the
    owner decided on a grammar note that pronounces the endings slowly, piece by piece).
  - «Now something you haven't heard yet» before each of «Klukkan er ekki þrjú / tvö / fjögur»: the
    novelty is announced per sentence, not per pattern, so every step of a substitution run is
    announced (#197; the owner also dropped «Klukkan er ekki …»).
- **Next-day review of lesson 14's eight new items:** 7 言えた, **1 迷った** («Sérðu norðurljósin?»), 0
  言えなかった. «迷った» comes back after lesson 14 (H10).
- **Open items:** the nine older ones from §5.12 are all still open. Not because the learner failed
  them: they were never asked. `plan.json` has never carried `open_items` / `open_not_fitted`, so the
  bot's check (site_update_notifier#65) never received its input (#199). One side effect in this lesson:
  «Gjörðu svo vel.», open, was framed as an unknown line («Try it.») in the theme exchange three minutes
  after the learner had said it.
- **A stale review question:** the review before this lesson asked «How do you say: It's {hour}
  o'clock.». The narration was fixed in #184, but the bot keeps the wording a question had when it was
  first queued (lesson 14) (site_update_notifier#73).
- **What this lesson says about the bets:**
  - H4: the first themed lesson is also the first with no friction ticked. One lesson is a lead, not a
    result (§6.2): read it again after three to five themed lessons.
  - The repetition rules hold on the real path, and "repetitive" stays absent; a new fixed phrase is
    still said about nine times identically (#192, open; the lever is #149 step 2).

### 5.14 Lessons 16–18, and the owner's remark on lesson 19

Lessons 16, 17 and 18 were generated with LLA `dc98102` (#207 and everything before it): the first lessons built
with step 2a–2c (§8). Each export reproduces exactly with `tools/replay_lesson.py`. The rows are the same measures
as §5.13's: rebuilt on its own revision, lesson 15 gives §5.13's figures (most times one sentence is said 9, most
narrations of one English situation 2, a part said alone after a sentence holding it 1). Lesson 19's feedback form
did not open at first: the lesson lists «miða» twice in `new_items` and Discord refuses a select with duplicate values
(#217, site_update_notifier#78). For it there was only the owner's remark at first; the form was sent later (§5.15).

| | lesson 16 | lesson 17 | lesson 18 |
|---|---|---|---|
| length | 28.6 min | 29.1 min | 29.1 min |
| new items | 8 | 8 | 8 |
| a short new item said alone, most | 3 | 3 | 3 |
| a part said alone after a sentence holding it | 6 | 2 | 4 |
| most times one sentence is said | 7 | 9 | 9 («Get ég fengið kvittun?») |
| most narrations of one English situation | 5 | 3 | 4 |
| longest gap between introductions | 3.4 min | 2.9 min | 2.8 min |
| generated sentences (plain / negative / question) | 45 (25 / 10 / 10) | 47 (27 / 10 / 10) | 40 (22 / 10 / 8) |
| fitted / waiting open items; fewest practices of a fitted one | 5 / 5; 6 | 5 / 2; 5 | 5 / 2; 6 |
| theme, played twice | tour 1 | museum 1 | supermarket 1 (replayed after its rest) |
| next-day review of the lesson's new items | 7 言えた, 1 言えなかった («eldfjall») | 6 言えた, 1 迷った, 1 言えなかった | 8 言えた of 8 (§5.15) |
| feedback form: load; friction | right; unclear, pacing, other | right; unclear | **light**; repetitive, other |

- **Two rows got worse than lesson 15** (1 → 6, 2 → 5), for one reason. «heiti potturinn» (4 of the 6) and
  «sturtan» (the 5 narrations of «The shower, as in: The shower isn't working.») failed lesson 15's review and
  are open. Their frames are not met, so an open part is practised as bare meaning recalls with the same
  narration (#215).
- **Next-day review of lesson 15's nine new items** (before lesson 16): 5 言えた, 4 言えなかった: «Ég ætla að …»,
  «sturtan», and both «heiti potturinn» and «Er heitur pottur hérna?», two forms of one word introduced in one
  lesson (#198, H5). The pace went from 6 to 5 (4 of 9 failed, over 20%).
- **What the learner wrote, grouped by cause:**
  - The guidance disappears on a later play. Lesson 16: after a partner's line, silences with no guidance on
    what to answer. Lesson 18: in the supermarket, the checkout starts right after asking about skyr, and
    the instructions are gone. One switch removes the intent, the setting change and the scaffold
    together (#210).
  - A construction's question and negative are asked before they are heard (lesson 16, «ég ætla að …»; #211).
  - Pronunciation: «eldfjall» and «jökull» worry the learner (lesson 16), who ticked them for "sooner".
    «eldfjall» failed the next day. Single words get no slow model (#212), "sooner" is stored but never acted
    on (G1), and these words are only ever said alone (#215).
  - Numbers. Lesson 17: a review question asked for a number 1–4 with no gender or scene. Lessons 16–18's plans
    ask numbers only in sentences, so the question most likely came from an entry queued in an early lesson
    that keeps its first wording (site_update_notifier#73). The same shape nearly came back through #206's
    first versions, a variant «þrjá» drilled bare, caught in review (§9 "One admission rule for a part").
    Also: only 1–5 after 18 lessons, while partner lines say «sex hundruð» and «tuttugu» (#213).
  - «Get ég fengið kvittun?» many times in a short time (lesson 18): a known pattern with a known part,
    introduced as a new phrase and taken through the whole ladder, 8 exercises in 8.5 minutes (#192, #206).
  - «pacing» (lesson 16) has no note of its own: ask (§1, step 6).
- **Lesson 19 (the owner, in chat): «too easy».** The pace has been 5 since lesson 16. `suggest_pace` raises it
  only when at most 10% of the last lesson's new items failed, counting a «迷った» as half a failure. With
  eight items that means all eight recalled. Lesson 16's items gave 1 failure (88% success, above the
  80–85% band H9 aims at) and lesson 17's gave 1.5 (one failure and one «迷った», 81%, inside it). The load
  rating is not an input, so the drift to «light» changed nothing. Owner's decision: a three-lesson window, and the
  load rating counts (#218; §9 "Pace", not built yet).
- **Changes merged since lesson 15, against their predictions (§1, step 3):**
  - #196, a theme in every lesson: held (tour, museum, a supermarket replay after its rest). Keep.
  - #201, new material for the theme's next level: the next levels lacked 0, 0 and 1 item, and the one was taken,
    so the theme chose 1 of the 24 new items and the rest came from the trip order. Kept, but barely tested; more
    theme data (§8) is what makes it bite.
  - #202, a part comes with its frame: not met for parts whose frame isn't known. The nature words came in
    bare (3 alone, 0 in sentences), and open parts are practised bare (above). Keep; the gap is #215.
  - #203, the generated sentence said fewest: no generated sentence was asked twice in lessons 16–18, as in
    lesson 15 before it. Kept, but barely tested: the case it fixes did not come up. The most-said sentence (9)
    is a fixed phrase, #192's concern.
  - #204 and #207, at most three new items of one set: held (3, 3, 0). Keep.
  - #205, open items asked: it worked. Of §5.12's nine, four closed in the review before lesson 16 (asked as
    lesson 15's ordinary questions: «Fyrirgefðu», «Gangi þér vel», «Hvað þýðir þetta?», «Verði þér að góðu») and four
    more in the next, through #205's open items; «Hvernig segir maður þetta …?» is still open. Another failure
    took the same path: «Fara heim» (lesson 7) failed before lesson 16 and closed two reviews later through #205.
    Lesson 15's four failures are all still open after
    three reviews: G11, and #220 (later checks get no slots).
  - #214 and #206 were merged after lesson 18: no lesson yet.

### 5.15 Lesson 19

Lesson 19 was generated with LLA `dc98102`, like lessons 16–18, so no merged change was heard yet (§1, step 3). Its
export reproduces exactly (163 exercises, 29.2 min). Lesson 18's next-day review (§5.14's table) let
the pace rise from 5 to 6. The feedback form opened once the bot's dedup (site_update_notifier#80) was in.

| | lesson 19 |
|---|---|
| length | 29.2 min |
| new items | 9 listed, 8 distinct («miða» embedded at 5:30, introduced again at 14:14, #217) |
| new components, weighted (#218) | 5 (sundföt, ótrúlegt, sótt, taka mynd, reyna) |
| a short new item said alone, most | 3 |
| a part said alone after a sentence holding it | 1 |
| most times one sentence is said | 10 («Einn miða, takk.»; #206's cap of 9 came after) |
| most narrations of one English situation | 3 |
| longest gap between introductions | 3.1 min |
| generated sentences (plain / negative / question) | 48 (27 / 11 / 10) |
| fitted / waiting open items; fewest practices of a fitted one | 5 / 2; 6 |
| theme, played twice | cafe 1 |
| next-day review of the lesson's new items | 8/8 recalled (§5.16) |
| feedback form: load; friction | **light**; other |

- **«Light» again, at a higher pace.** The item count was 8 every time. Counting new word forms (in no item met
  before) instead, lessons 16–19 had 7, 9, 4 and 6, against loads «right», «right», «light», «light»; the owner read
  lesson 19 as five new words, «taka mynd» being one. The pace's unit becomes weighted new *components* (§9
  "Pace", #218). Recounted, lessons 16–19 come to 8, 8, 5 and 5 (recounted by the planner's `component_cost` on the exports, #218 b3: 8, 9, 5, 5: «norðurljós» has its own vocab item, so it costs 1, and «farið» counts as a word, the form having no item of its own). The count was chosen on principle (a pattern is
  one learning step, like a chunk, which is also the owner's reading of «taka mynd»), not to fit four lessons: the
  other counts separate «right» from «light» too (a pattern as 1 plus its new words: 9 and 8.5 against 7 and 5–6;
  no weight for patterns: 7 and 7.5 against 4 and 5).
- **What the learner wrote, by cause:**
  - «How do you say: Sleep.» → «sofa» in the review: the imperative reading. The curriculum's `meaning_spoken` is
    «to sleep», and lessons 14–19's plans ask «sofa» only in sentences, so this is an early lesson's queued
    wording (site_update_notifier#73, the third case).
  - «miða» and the clock with 1–5: easy, yet repeated. «miða» is in 29 of the lesson's lines (taught twice, #217;
    «Einn miða, takk.» 10 times, #192/#206), and the clock can only cycle five hours («Klukkan eitt» 6 times),
    because the learner knows no other numbers (#213). Nothing learns from a 言えた that an item is easy for this learner (#220).
  - «Hvernig segir maður þetta á íslensku?»: long marked for review, never checked, and practised every lesson.
    It failed twice by lesson 15 and has had no confirmed outcome since. It is listed in every plan's `open_items`
    with a question, but the review never asked it, so it never closes. Owner: every open item is asked at the
    next review, like the new items' check (#220).
  - Numbers 1–5 only, the fourth remark. Owner: a number × noun track, with a fixed share of practice a lesson
    that covers 1–99 across prices, tickets, people and time, and that also makes the common nouns stick (#213).

### 5.16 Lesson 20: the first lesson on #229, #230, #231, #233 and #235

Lesson 20 was generated with LLA `5e99829`. It is the first lesson heard with these changes:
- the pace from three lessons and the load rating (#229);
- the pattern instance (#192, #231);
- the cue in every play (#210, #230);
- no form as filler (#233);
- weighted new components (#235).

Lesson 19's next-day review: all 8 new items recalled.

| | lesson 20 |
|---|---|
| length | 28.7 min, 146 exercises |
| new items; new components, weighted (#218) | 11; 9 of a target of 9 (3 of the items cost 0) |
| theme, played twice | tour 1, a replay |
| generated sentences | 36 exercises |
| feedback form: load; friction | **light**; pacing, repetitive, unclear, other |

What the learner wrote, by what the lesson did:

- **"From about 17 minutes, endless easy, random repetition; boring."** The target was reached by 14:50.
  - From 15:43 to 19:00 came 21 generated sentences in a row from known patterns: «Ég tala ekki ensku / japönsku /
    dönsku», «Það kostar … krónur» ×3, «Hvað kostar …?» ×3, «Hvar er …?» ×3, «klukkan …» ×3.
  - From 19:05 to 23:00 came one-shot reviews of known items.
  - None of it served a target expression or a scene.
- **"Expressions I reported as said in the review come back many times: «eldfjall», «Hvernig segir maður þetta á
  íslensku?», «sturtan»."** These had a one-day interval and were due that day. The audio asked them again hours after
  the morning's Discord review had (G7: the audio's learner model and the Discord review queue each schedule on their own). In the same stretch, items due only the next day («hraun»,
  «strönd», «norðurljós») filled time too.
- **"«Eigðu góðan dag» was announced as new, but it isn't."** The pattern «Eigðu {adj} {time}.» was introduced as a
  new pattern with that phrase, which the learner already knew. The pattern costs 1 by the rule, but it was presented
  as new rather than as a pattern of a phrase the learner knows.
- **"«hjálpina» 'for help' and «matinn» 'for food' feel half-taught; better the full sentence."** They are the fillers
  of «Takk fyrir {thing}.», drilled as words, with a gloss that only makes sense inside the sentence. The expressions
  the traveller needs are «Takk fyrir hjálpina.» and «Takk fyrir matinn.».
- **"Told to just listen, then told to say it, about the bus and getting off, which never came up, and nothing
  introduces them afterwards."** The bus dialogue (`straeto`) opened with "a conversation to listen to… you don't need
  to remember them". It then asked for «Fer þessi strætó í miðbæinn?» and «Hvar á ég að fara út?» with "Try it."
  (#183), although both were new to the learner, and nothing afterwards taught them.
- **"Sometimes no pause between the instructor's line and the example."** For example: "You can put other words in
  the same place." → the sentence; "You know this:" → the line; "Now the whole conversation, without pauses." → the
  first line.
- **"The review asked «the hot tub, as in where is the hot tub?» although I learned «Hvar er heiti potturinn?»."** The
  Discord review asked the part, not the whole the learner had learned.

**Reading.** The load is «light» again, now with the target met. The remarks share one cause. The lesson's time and
choices come from mechanisms: generation supply, the spacing schedule, part and whole, tried turns. Each is right by
its own rule, and none asks whether it helps a target expression come out or trains the ear. The owner's answer is the
concept in §3 and §9 "Good enough overall". The next work follows from it (§8).

### 5.17 Lesson 21: the first lesson on #247, #250, #251 and #252

Lesson 21 was generated with LLA `c5cbcb7`. It is the first lesson heard with the changes made after lesson 20:
- spare time serves the scene and the ear, and the morning's review is not asked again (#247);
- a listening scene asks only for taught lines (#250);
- a beat after every framing line (#251);
- the second-half rotation: pick out information, catch an unknown word (#252).

Lesson 20's next-day review: 8 of 10 new items recalled. The two not recalled are «hjálpina» and «matinn», the two
parts asked bare.

| | lesson 21 |
|---|---|
| length | 29.3 min, 126 exercises |
| new items; new components, weighted | 13; 10 of a target of 10 (4 of the items cost 0) |
| target reached | 20:11 |
| theme, played twice | supermarket 2; heard again: museum 1, café 1 |
| generated sentences | 24 exercises, longest run 2 |
| second half | 8 pick-outs, 1 unknown word caught |
| daily-read rows | unserved after the target 0 s; asked after the morning's review 0; untaught lines asked 0 |
| feedback form: load; friction | **right**; other |
| marked under-practised | 4 of 13: «án sykurs», «Er þetta sæti laust?», «til að taka með», «kaffihúsið» |

What the learner wrote, by what the lesson and the review did:

- **The review, "for the help → «hjálpina»: shouldn't it be «fyrir hjálpina»?", and the same for «matinn».** The parts
  of «Takk fyrir {thing}.» were asked bare, and the learner answered with what they would say. Both items failed.
- **The review, "day → «dag»; «dagur» would also fit".** «dag» is the accusative part of «Eigðu góðan dag.», asked bare
  as "Day."; its form is only right inside the whole.
- **The review, "«two adults» and «two adults, please» both come".** The part `tvo_fullordna` and the construction
  `partei_takk`, whose situation fills it with that part, were in the same review. «Eigðu góðan dag.» was asked twice
  too, through `eigdu_godan_dag` and `eigdu_godur`.
- **The review, "«Það er svo kalt í dag!» two days running".** This is a scene card. The card queue brings a card
  answered well back after one day (site_update_notifier#95).
- **The lesson, "a price or a time is said, then I'm asked for the number: just parroting, too obvious".** The 8
  pick-outs were «Það kostar N krónur.» and «Klukkan er N.». The line is a known frame plus the answer, and the answer
  is said back in Icelandic.

**Reading.**
- **What did not come back.** None of lesson 20's remarks returned: no boring stretch, nothing untaught asked, no
  missing pause, no re-asking of the morning's review. The load is «right». For each of §8's built "Now" items this is
  the first of the three feedbacks its "done" needs.
- **One cause behind the review remarks.** Four of the five review remarks share the cause #239 names: a part taught
  and asked outside its target expression. The review is where it shows most, every morning. The next review's plan
  repeats it:
  - «hjálpina», «matinn» and «kaffihúsið» are asked bare, and «kaffihúsið» in three more sentences;
  - «hraun», «strönd», «norðurljós» and «samloku» are asked bare (#215).
- **The pick-outs.** They have the shape of concept 2 but not its work. Nothing has to be found when the answer is the
  only new thing in the line. The line must hold more than the answer: the learner finds one piece among others.
- **The under-practised items.** All four had no recall of their own for 7–12 minutes of the second half
  («kaffihúsið» only inside generated sentences) while the rotation played. One lesson, below the heavy share: watch
  it; no change yet.

### 5.18 Lesson 22: the first lesson on #254–#260

Lesson 22 was generated with LLA `923553b`, with the bot's queue pass (site_update_notifier#96/#97) and the 3-day first
showing of a scene card (#95/#98). It is the first lesson heard with:
- a part introduced inside its whole and asked through it (#254, #256), and the review's questions refined (#258);
- a home for every part (#257);
- pick-outs from a scene's line with two pieces of information (#255);
- an aside read a sentence at a time (#260).

**Lesson 21's next-day review.** 4 of the 11 new items asked were recalled; 2 were not asked. By question, about 5 of
10 failed:
- «Ég vil frekar te.» and «Ég ætla að fá mjólk án sykurs.», each a question carrying several items since #239;
- «Er þetta sæti laust?», «Þetta er allt.» and «Til að taka með, takk.».

Lesson 20's was 8 of 10. The pace held at 10: over three lessons the failures are 7 of 33, inside the 15–25% band.

| | lesson 22 |
|---|---|
| length | 27.7 min, 135 exercises |
| new items; new components, weighted | 13; 12 of a target of 10 |
| target reached | 15:31 |
| second half | 2 pick-outs (both two-piece lines), 3 unknown words caught, 4 scenes heard again |
| daily-read rows | unserved after the target 54 s; longest generated run 3; longest run of one kind 4; echo pick-outs 0 |
| uses of each new item before the closing | 4.2 on average (lesson 20: 6.3; lesson 21: 5.8) |
| feedback form: load; friction | **right**; other |
| marked under-practised | «Gleðilega hátíð!» |

What the learner wrote, by what the lesson did:

- **"I was made to say «the toilet is what?», which is odd."** «klósettið» ("The toilet.") was introduced and asked
  bare at 05:34, before «Hvar er klósettið?» at 06:20 (#262). #254's whole-first introduction only looks at a
  construction whose authored example names the part. «klósettið»'s whole is a phrase.
- **"In the conversations, expressions I learned long ago were not mine to say; I was told the answer, maybe ten
  times."**
  - The rotation played four scenes the learner has done as heard plays (#218 b1).
  - In a heard play every learner line is "«Here you would say:» → the line", with no pause. That was 12 lines the
    learner can say.
  - Each play opened with "it has a few new expressions in it", and none were new (#263).
- **The owner, on the transcript: «köku» ("a piece of cake") was introduced bare, with no hint of its case.** The
  ordinary form is «kaka»; «Ég ætla að fá köku.» should come first (#262).
- **The owner: "One word was new. Say it, and ask what it means." makes guessing the word the task.** "He said
  *something* is closed: ask what it is" would be clear (#248).

**Reading.**
- **What did not come back.** None of lesson 21's remarks returned: no echo pick-outs, no review remark about parts
  asked bare or twice, no boring stretch, nothing untaught asked, no missing pause. The load is «right» for the second
  lesson running. For the work built after lesson 21 this is the first of the three feedbacks.
- **One cause behind the new remarks.** Both follow the shape of #239: a mechanism that puts a line outside the
  learner's own use.
  - A part introduced before its whole («klósettið», «köku»): the whole-first rule is too narrow.
  - A known line withheld in a scene heard again: the heard play was built for the ear, not for the lines the learner
    owns.
- **Watch, no change yet.**
  - Lesson 21's next-day recall fell to 4 of 11.
  - Lesson 22 gave each new item fewer uses before the closing (4.2).
  - Possible causes: the second half taking time from today's items, the review now asking whole sentences (harder
    than parts), or 13 café items close to each other.
  - It is one lesson. Lesson 22's next-day review will tell; if it is low again, this becomes a "Now" item.

### 5.19 Lesson 23: the first lesson on #262–#276

Lesson 23 was generated with LLA `bc8e5fa`. It is the first lesson heard with:
- one line-role rule for every play mode (#263, #267);
- a part taken out of the line that holds it, and the line kept across lessons for the review (#266, #268, #269);
- a catch task cued by the understood meaning (#271);
- conversation timing: a beat after the partner's line, known replies paused as single exercises (#272, #274);
- scene units every 4–5 minutes through the lesson (#273, #275);
- the noun pilot: a form named against its basic word, a pilot noun recalled in its sentence, the tour frame «Mig langar
  að sjá {…}.» (#270, #276).

**Lesson 22's next-day review.** 10 of its 13 new items were recalled. «Hvað heitir þetta fjall?» and «Gleðileg jól!» were
hesitated; «Gleðilega hátíð!» failed. Lesson 21's was 4 of 11. §8's 60% rule (revisit #235's zero cost below about
60%) does not fire: the pace unit stays as it is.

| | lesson 23 |
|---|---|
| length | 28.4 min, 125 exercises |
| new items; new components, weighted | 13; 11 of a target of 10 |
| target reached | 19:06 |
| longest stretch without a scene | 4.2 min (lesson 22, before #275: 12–16 min on the replays) |
| scene units | 3 unknown words caught after the target; pick-outs and scenes heard again through the lesson |
| uses of each new item before the closing | 4.8 on average (lesson 22: 4.2) |
| bare recalls of a pilot noun | «sturtan», «eldfjall» (no sentence exists yet for either) |
| feedback form: load; friction | **right**; other |

The rebuilt lesson 23 on main is identical to the export (125 exercises, 28.4 min), so the replay is the real path.

What the learner wrote, by what the lesson did:

- **"«A supermarket: the shelves, the dairy fridge, the till.» makes no sense read aloud."** A theme's `setting` is a written
  synopsis. It was spoken 10 times: as the scene line of each conversation and as the lead-in of every scene unit from
  another theme, which #275 made more frequent (#278).
- **"«Say: Akureyri. → Akureyri», «Say: Reykjavík. → Reykjavík» in the review are far too obvious."** When an item's
  meaning is its target, the cue says the answer. The lesson's own recall does the same, and the predicted lesson 24 has
  both again in the audio (#277).
- **"When I ask Speaker B what a word means, the Instructor answers in English and Speaker B only repeats the line."**
  The narrator answers a question put to the partner (#279).
- **"«nýtt ár», «flugið», «hættulegt» were hard to make out."** The phrase got a slow model, the hard word did not (#212).
- **"«Er þetta hættulegt?» came as a second new expression after «Þetta er hættulegt.»; the negative was light."** It is
  the `question` form of «Þetta er {adj}.», but the data has it as its own phrase, with a full ladder (#280).
- **"«þúsund» and «krónur» were each stressed on their own: redundant."** Each was taken out of «þúsund krónur» in its
  own exercise, 90 s apart (#280).
- **"«Say: Here.» is ambiguous: hér or hérna?"** «hérna» was asked bare although it came in «Það er hérna.»: the
  sentence rule of #276 covers only the pilot nouns (#277).

**Reading.**
- **What did not come back.** None of lesson 22's remarks returned: no part introduced before its whole, no known line
  withheld in a scene heard again, no "guess the word" catch task, no long stretch of drills. The load is «right» for
  the third lesson running. For #262, #263 and #248's catch task this is the first of the three feedbacks.
- **One cause behind three remarks.** A rule built for one path, missing in another: the sentence rule exists for pilot
  nouns only (hérna, lundi in lesson 24), nothing stops a question whose cue is its answer, and a written synopsis is
  spoken. The fixes widen a rule that exists (#277) or replace data meant for the eye (#278), not new mechanisms.
- **Recall recovered.** 10 of 13, with 4.8 uses per new item before the closing. The "watch" of §5.18 closes.

### 5.20 Lesson 24: the first lesson on #277–#293, after the speech-synthesis outage

Lesson 24 was generated with LLA `7976fa2`. It is the first lesson heard with:
- a part asked through its sentence, and no question whose cue is its answer (#277);
- a spoken scene line (#278), a catch task that reports the partner's answer (#279), light introductions (#280);
- the partner speaking word by word after «Gætirðu talað hægar?» (#261);
- no sentence asked twice within a minute (#273's spacing half);
- «Use it in a sentence.» only when true, and a new part applied in another sentence right after its retrieval (#287);
- a slow, split model for hard words (#212), and a frame brought forward for a stranded noun (#270).

**The bot's generations failed from 2026-10-12.** The free endpoint behind edge-tts refused connections from the bot's
location (403; upstream rany2/edge-tts#490 reports it from 2026-10-10). Every generation failed until Azure Speech's official API, with the
same voices, became the fallback (#296, #297, #299, #300). The key reached the bot through sealed repository secrets
(site_update_notifier#119). A failed generation is now retried without a second review (site_update_notifier#110, #116).

**Lesson 23's next-day review.** 10 of its 13 new items were recalled; «Gleðilegt nýtt ár!», «hérna» and «Ég er hér í
viku.» were hesitated, none failed. That is above §8's 60% rule for the second lesson running: the pace unit stays.

| | lesson 24 |
|---|---|
| length | 28.3 min, 116 exercises |
| new items; new components, weighted | 10; 11 |
| target reached | 19:12 |
| longest stretch without a scene | 5.5 min |
| a sentence asked again within a minute | 2 |
| trivial questions; bare nouns in the lesson's recall | 0; 0 |
| new words given the split model | none (no hard word among the new items) |
| speech segments touching with no pause between | 66 (43 English cue → Icelandic) |
| feedback form: load; friction | **right**; pacing, other |
| review queue | «確認待ち 146件» |

The rebuilt lesson 24 on main is identical to the export (116 exercises, 28.3 min), so the replay is the real path.

What the learner wrote, by what the lesson did:

- **"Some utterances came too fast, with no pause before them."** Two speech segments touched 66 times, and after the
  renderer's trim they play about 0.12 s apart: «Repeat.» → «Mig langar í kaffi.», «It starts with:» → «Ég». Nothing in
  the script decides what happens at a change of voice (#301).
- **"The explanation of verð að / vil / mig langar að had so little gap around the English that it was confusing."**
  The note cut one English sentence around five Icelandic fragments: 18 changes of voice in 30 seconds, none with a gap
  (#301).
- **"The word-by-word slow speech was very good. The ordinary introduction's slow model should work the same way."**
  The partner's reply after «Gætirðu talað hægar?» (#261) is the first merged change named and praised in a feedback.
  The introductions still stretch whole sentences at `slow_rate`, 11 times (#302).
- **(The owner, on the pick-outs.)** «When does it close?» after the opening-hours line is good, but here the
  information is what one goes to find, so the question belongs before the line (#303).

**Reading.**
- **What did not come back.** None of lesson 23's remarks returned: no setting read aloud, no obvious name question,
  no narrator answering for the partner. Load «right» for the fourth lesson running.
- **One cause behind both pacing remarks.** The script has no rule at a change of voice. It is one rule for all
  exercises (#301), not a pause added to each.
- **Gaps, not stretched sounds (H8).** The praised reply and the remarked introduction differ only in that: the same
  words at natural speed with gaps between them, against a stretched line. This supports H8's segmentation reading and
  #261's design; #302 applies it to the introductions.
- **The review queue is unread.** 146 due, with #109's cap able to defer only well-known entries. Which part is growing
  is unknown until site_update_notifier#123 shows it; #220's intake side is decided from that.

### 5.21 Lesson 25: the first lesson on #301–#308

Lesson 25 was generated with LLA `58e1b7a`. It is the first lesson heard with:
- a gap at every change of voice (#301);
- the «Slowly» model said word by word (#302);
- the pick-out naming what to listen for before the line (#303);
- the second-half guard (#294);
- ease learned from long-gap recalls (#298).

It is also the first export with the review backlog's breakdown (site_update_notifier#125).

**Lesson 24's next-day review.** All 10 of its new items were recalled. That is the third lesson running above §8's
60% rule.

**Retention by gap**, all of it so far, since the bot began reporting gaps (site_update_notifier#118):
- 3–6 days: 2 of 2;
- 7–13 days: 3 of 3;
- 14+ days: none yet.

| | lesson 25 |
|---|---|
| length | 28.5 min, 132 exercises |
| new items; new components, weighted | 9; 10 |
| target reached | 16:00 |
| longest stretch without a scene | 4.3 min |
| a sentence asked again within a minute | 1 |
| speech segments touching at a change of voice | **0** (64 gaps placed; lesson 24: 66 touching) |
| lines said word by word; pick-outs cued before the line | 11; 3 |
| new words given the split model | none (no hard word among the new items) |
| feedback form: load; friction | **right**; other |
| review queue | 151 due of 199: answered 言えた once 109, 言えた twice or more 18, 迷った/言えなかった 13, new-item check 9, never asked 2 |

The rebuilt lesson 25 on main is identical to the export (132 exercises, 28.5 min).

What the learner wrote, by what the lesson and the review did:

- **"Only one expression with úlpu came up, so I'm not sure it will stick. Widen it, to size or price."**
  - The lesson asked «Ég þarf úlpu.» in 8 exercises, always the same sentence.
  - «Ég þarf {thing}.» is known (lesson 22), but the item is not linked to it, so the planner sees a fixed sentence, not
    the pattern with a new filler. «úlpa» was never met as a word.
  - About 29 pattern instances in the curriculum are unlinked like this one (#311).
- **"In the review, the same scenes and readings come up again and again. I want new ones."**
  - The bot's cards put due cards first; unseen ones only fill the seats that are left.
  - A reading card's first 言えた brings it back the next day; a scene card's waits 3 days (site_update_notifier#95).
  - Fix filed as site_update_notifier#132.
- **"The review says «Put it together…». It needn't ask the way the lesson does."**
  - 17 of the 52 review questions carry a lesson cue: «In a sentence» 11, «Put it together» 3, «Use the pattern again» 2,
    «Your turn» 1.
  - These are instructions for a moment in the audio, copied into a written card (#312).

**Reading.**
- **What did not come back.** No remark on pacing, gaps or the slow models. This is the first of the three feedbacks
  §8 asks for after #301, #302 and #303. Load «right» for the fifth lesson running.
- **A word needs other frames, as a pattern needs other fillings (H6).**
  - The úlpu remark is not about «úlpu». A new word that arrives inside a known pattern is heard in one sentence only,
    because nothing tells the planner that the sentence is a pattern with a filler.
  - The fix is the link and the frames (#311), not more practice of the sentence. (Size and price were the owner's
    example of such connections, not a requirement: #326, 2026-10-14.)
- **The written review has no rules of its own.** Both review remarks have the same root:
  - it takes the lesson's wording, which is a cue for a moment in the audio (H3: the cue should resemble use);
  - it serves due cards before unseen ones, with no variety rule (H12).
  - #312 and site_update_notifier#132 give it its own wording and a seat for something new.
- **The backlog is the answered-once questions, not the intake.**
  - Only 2 of 151 were never asked; 109 were answered 言えた once, mostly the next-day check of a new item.
  - The ok ladder brings them back the next day, and the bound defers only entries with two confirmations.
  - This decides #220's open branch: site_update_notifier#133 (a first 言えた waits 3 days; the bound also defers
    answered-once entries). #220's ranking by lesson time saved remains the longer-term rule.

### 5.22 Lesson 26: the first lesson on #311–#332

Lesson 26 was generated with LLA `0eb8905`, the bot at site_update_notifier `c685d2d`. It is the first lesson heard with:
- a pattern-linked phrase with a new word taught in other frames (#311: #316, #318);
- the written review in its own words (#312: #314);
- the review backlog's first 言えた waiting 3 days (site_update_notifier#133: site_update_notifier#134), and a new card every
  review (site_update_notifier#132: site_update_notifier#135);
- the endings said piece by piece in a note (#323), new material grouped by scene (#327: #329), a hard item practised
  through its connections (#326: #330, #332), and a recall at a real gap extending the interval (#220: #331);
- no «Áttu leigubíl?» on the word's own sentence path (#334).

**Lesson 25's next-day review.** All 9 of its new items were recalled: the fourth lesson running above §8's 60% rule.

**Retention by gap**, all of it so far (site_update_notifier#118):
- 3–6 days: 3 of 3;
- 7–13 days: 5 of 5;
- 14+ days: none yet.

| | lesson 26 |
|---|---|
| length | 28.9 min, 119 exercises |
| new items; new components, weighted | 11; 10 |
| theme (level); new items inside the played scene | museum (1), a replay; 0 of 10 (the 11 less a variant of a known item) |
| target reached | 18.7 min |
| longest stretch without a scene | 4.8 min |
| a sentence asked again within a minute | **6** (lesson 25: 1) |
| speech segments touching at a change of voice | 0 (78 gaps placed) |
| new words given the split model | none (the rule flagged none, see below) |
| feedback form: load; friction | **right**; other |
| «sooner» | «Vegurinn er lokaður.», «Get ég fengið reikninginn?» |
| review queue | **114 due** of 207 (lesson 25: 151): answered 言えた once 75, twice or more 14, 迷った/言えなかった 13, new-item check 10, never asked 2 |

The rebuilt lesson 26 on main is identical to the export apart from pronunciation-note lines (119 exercises, 28.9 min).
The lesson-26 preview's findings (#333) were still in it: «Showing the address: To this hotel, please.» read as a cue
7 times, «Má ég sofa?», and «Get ég fengið reikninginn?» played as «a sentence from a pattern you know» two minutes after
it was taught. «Áttu leigubíl?» was not (#334).

What the learner wrote, by what the lesson did:

- **"reikninginn, vegurinn and lokaður were hard to remember, and I wasn't sure how to say them."**
  - None of the three got the slow, split model. `sounds.hard_sounds` flags one-word vocab items with ll, tt, fj or ý;
    «reikninginn» has none of those, and «vegurinn», «lokaður» are words inside phrases, which the rule never reads.
  - What they heard was the phrase word by word (#302), which places the words but doesn't model a long one.
  - #337: a word reported hard gets its split model again; the rule reads inside phrases and adds the sounds this
    learner has stumbled on («ei», «ng», «ð», «g» between vowels).
- **"The 'listen for yy' exercise flows oddly."** The learner wrote the target format themselves: «Listen and answer.»,
  the line, a pause, «the answer is», the answer and its meaning, «Now listen again.», the line.
  - The pick-out says «Listen.» but wants an answer, and the model answer and the replay come unannounced. The other
    exercises mark their turns; this one doesn't.
  - #335, wording only.
- **"«Ég elska» had many foods, which was good, but the bus only went to the town centre."** (The destinations they
  listed are examples.)
  - «Ég elska {food}.» is a construction, said with 7 foods. The transport set is all fixed phrases: «Fer þessi strætó í
    miðbæinn?» was said 8–9 times identically, and «Fer þessi strætó á flugvöllinn?» is a separate item for later.
  - #336: where a scene's line varies in use, author it as a pattern with the scene's fillers.
- **The owner, after lesson 26: "The 'ask what the missing word means' practice with sestu, kjötsúpa keeps repeating.
  Shouldn't the course's other new words take this form?"**
  - The catch task asked «sestu», «kjötsúpa» and «þarftu» in every lesson from 23 to 26, and the replay keeps them in
    27 and 28. The pick-outs «When do we leave?» and «When does it close?» come in every lesson from 25.
  - Only 8 partner lines carry a gloss, three of them qualify, and the rotation's memory lasts one lesson.
  - #339, with the owner's decision (2026-10-15): a word is caught about once, and some of the new words that come
    after are introduced through the catch (§9 "Conversation"). The pick-outs rotate across lessons.

**Reading.**
- **What did not come back.** No remark on gaps, the slow models, the review's wording, repeated review cards or the
  backlog; load «right» for the sixth lesson running. The changes heard first in lesson 24 have their three feedbacks (§8).
- **The «úlpu» shape, a third time.** Lesson 25's úlpu (#311), the preview's «Get ég fengið leigubíl?» (#333) and now
  the bus have one cause: a line the learner will need in several versions is authored as a fixed phrase, so the planner
  can only repeat it. #311 linked phrases to patterns that exist; #336 is the case where no pattern was written. The
  learner's own contrast, «Ég elska» against the bus, is H6 seen from the learner's side.
- **H13's first real test is a miss of the rule, not of the model.** The words the learner found hard were never
  flagged, so the slow model was not heard. The rule was built from earlier remarks (ll, tt, fj, ý) and is narrower than
  what this learner finds hard.
- **The backlog fell from 151 to 114 due** in one day of site_update_notifier#133, toward §8's «about 100».
- **Repetition across lessons is the theme of this round.** The bus phrase within a lesson (#336) and the same catch
  words and pick-outs in every lesson (#339) are one complaint at two scales: where variety was expected, the material
  had one version. The within-lesson rows (`asked_again_within_spacing`, the caps) could not see the second, because no
  row compares lessons; #339 adds one.
- **Watch:** 6 sentences asked again within a minute (lesson 25: 1). It is a soft preference, read as a trend; the
  transport phrases' repetition is where it comes from, which #336 addresses.
- **#327 on the real path:** the museum level was a replay, so none of the 10 new items came from the played scene. The
  replay rows for lessons 27–28 read 0 of 12 and 5 of 12, and no day's new material shares a topic: part 1 groups what
  the order offers, and part 2 (theme levels) and the scene line are what supply the rest.

### 5.23 Lesson 33: the first feedback on #365–#371

Lesson 33 was generated with LLA `fad041f`, the bot at site_update_notifier `2fc64d2`. Lessons 27–32 have no subsection:
their findings went into issues and PRs directly (#339, #337, #335, #336, #327). Lesson 33 is the first feedback on:
- small talk, the getting-to-know-you scene (#371), whose level 1 it played;
- the played level's goal said after the opening (#369) and the closing in the order of its turns (#370);
- a level played in the lesson that teaches its lines (#365).

| | lesson 33 |
|---|---|
| length | 29.2 min, 122 exercises |
| new items; new components, weighted (target) | 9; 8 (7) |
| theme (level); today's new items said as a turn of the played exchange | small talk (1); «Ég heiti Yuki.», «Hvað heitir þú?» |
| target reached | 18.7 min |
| longest stretch without a scene | 4.1 min |
| a sentence asked again within a minute | 0 |
| most narrations of one situation | 2 |
| hard items with no connection to practise them through, asked 3+ times | «Ég er með ofnæmi fyrir hnetum.» (open), said 6 times |
| feedback form: load; friction | **right**; other |
| «sooner» | «hringja heim» (hard to say) |
| review queue | **115 due** of 276: answered once 78, 迷った/言えなかった 22, new 8, never asked 3, 言えた twice or more 3, open 1 |
| retention by gap | 3–6 days 7 of 9; 7–13 days 10 of 10; 14+ days 4 of 4 |

What the learner wrote, by what the lesson did:

- **"In the review there was a question where it was unclear whether «svangur» or «svöng» was the answer."** The audio
  names the form before every gendered answer, and so did the lesson's own review questions. The bot's queue lost it:
  its wording refresh took a stored «As a woman: …» question for stale and wrote it again without the form, and a
  question kept as a whole sentence never had one. **Answered, in review:** every review question names the form its answer expects
  (#375; the owner: a voice that doesn't match is fine, the instruction must say which answer is expected).
- **"Choosing the right case after «með» and «án» is hard."** The four units («með sykri», «án sykurs», «með mjólk», «án
  mjólkur») were taught whole, and nothing said why the word changes; the practice after a milestone asked parts bare
  and could pair two «með». **Answered, in review:** a milestone names the two cases with the forms side by side, and the practice
  after any milestone contrasts its two examples, in sentences (#377).
- **No remark on the scene, its goal or the closing,** and no «repetitive» tick: the first of the three feedbacks for
  #365, #369, #370 and #371.

### 5.24 Lesson 34: the first feedback on #379–#384

Lesson 34 was generated with LLA `1c9ec29`, the bot at site_update_notifier `edc9128`. It is the first feedback on:
- the clothes shop (#372), whose level 1 it played;
- the allergy line's pattern «Ég er með ofnæmi fyrir {…}.» (#380): «hnetum» and «fiski» came in as its fillers;
- a phrase reported hard said whole, word by word and whole again (#337): «hringja heim», lesson 33's «sooner» item.

| | lesson 34 |
|---|---|
| length | 28.3 min, 117 exercises |
| new items; new components, weighted (target) | 12; 7.5 (7) |
| theme (level); today's new items said as a turn of the played exchange | the clothes shop (1); «húfu», «Það er of dýrt.», «Er afsláttur?» |
| target reached | 18.6 min |
| longest stretch without a scene | 5.0 min |
| a sentence asked again within a minute | 0 |
| most narrations of one situation | 3 |
| hard items with no connection to practise them through, asked 3+ times | none (lesson 33: «Ég er með ofnæmi fyrir hnetum.», 6 times) |
| feedback form: load; friction | **right**; other |
| «sooner» | none |
| review queue | **109 due** of 286: answered once 73, 迷った/言えなかった 22, new 10, never asked 3, 言えた twice or more 1 |
| retention by gap | 3–6 days 8 of 10; 7–13 days 13 of 13; 14+ days 4 of 4 |

What the learner wrote, by what the lesson did:

- **"The way «á þetta hótel» was taught was redundant."** «You know this: «Á þetta hótel, takk.» — This word is in it —
  In another sentence.» and then the same sentence: the only pattern that takes the part is the one the phrase was made
  from. **Answered, in review:** the other sentence is never the phrase the part is taken out of; with none, the part is
  taken out of the phrase as for «krónur» (#386).
- **"When «svangur» was the answer, it did not say to answer as a man."** The lesson named the form; the bot's stored
  question «Ég er svangur.» was kept with its pattern alone («Ég er {state}.»), so nothing told which form it expects.
  **Answered, in review:** the fillers of a pattern a question names decide its form too (#385); the bot rewrites its
  stored questions when its `REFINE_VERSION` is raised after the submodule carries it.
- **"Right after being told «hnetum» could be swapped, no swap came."** The pattern's introduction from a known example
  said «you can say it with other words», and the same sentence followed: no other filler was known yet. **Answered, in
  review:** the swap is promised only when one follows, else «You will meet them later.» (#388).
- **"After a pick-out and the line heard again, the switch to the next question always feels a little abrupt."** The
  pick-out ended on the partner's line, and the next drill's cue came after the usual gap. **Answered, in review:** a
  pick-out or catch that a drill follows ends with «Back to speaking.» (#387).
- **The shared cause of three:** a framing line said for the general case, without looking at what follows: «In
  another sentence» before the same sentence, «other words» before none, and a change of task with no line at all. The
  review's missing form is lesson 33's remark again, on the questions the bot had stored (§5.23).
- **No remark on the clothes shop, the allergy pattern's sentences or the slow «hringja heim»,** and no «repetitive»
  tick.

### 5.25 Lesson 35: the first feedback on #386, #387 and #394/#405

Lesson 35 was generated with LLA `abc1af2` (main with #392–#406), the bot at site_update_notifier `b8a0917`. It is the
first feedback on an embed's «other sentence» never being its own phrase (#386: «In another sentence» before «Ég verð að
borga með korti.»), «Back to speaking.» after a pick-out (#387, 4 times) and a transform's pair and instruction (#394, #405:
one transform, its instruction in full). The town's slower reply (#393) comes in lesson 38 on the replay.

| | lesson 35 |
|---|---|
| length | 29.5 min, 132 exercises |
| new items; new components, weighted (target) | 6; 7 (7) |
| theme (level); today's new items said as a turn of the played exchange | the clothes shop (2); «Má ég máta þetta?», «Hvar er mátunarklefinn?» |
| target reached | 15.2 min |
| longest stretch without a scene | 4.3 min |
| a sentence asked again within a minute | **2** (lesson 34: 0) |
| most narrations of one situation | **5**: the clothes shop's scene line (lesson 34: 3) |
| feedback form: load; friction | **light**; other |
| «sooner» | «Hvar er mátunarklefinn?», «Ég er södd.», «Ég er þyrst.» (to say) |

What the learner wrote, by what the lesson did:

- **"«Let's go back over today's new material», and then only part of it is covered."** The closing asked three of the
  six new items: the others had been said as often as a lesson allows. On the replay, lessons 35–37 all leave items out.
  **Answered, in review:** the announcement says «some of today's new material» when the built closing leaves a new item
  out (`meta.closing_left`, #407). The course-wide check of promising lines (#397) had listed the announcement as a line
  that promises nothing: the cause is the family of lesson 34, and the check's hole is closed with it.
- **"«latte» needs no slow, split pronunciation."** The sound rule reads letters (`tt`), so it split a loanword the learner
  already says; on the replay it would split «Tókýó» in lesson 37. **Answered, in review:** a loanword or a name said much
  as in English or Japanese is `sounds_familiar`, outside the rule (#407).
- **"«Hún er tólf» should do too" (the owner, outside the form).** It does: «hún» stands for «klukkan». Other answers
  existed only for fixed phrases. **Answered, in review:** a pattern's `alternatives` take its slots, the clock offers «Hún
  er {hour}.» after its sentence, and a note says why «hún» (#407). On the replay of lessons 35–40 the clock is asked once
  (lesson 37), so the note carries most of the answer.
- **No twenty-point remark, for the first time in the ledger** (lessons 24–35), and no remark on the fifteen changes merged
  the day before. Load «light» after three «right»: the target rises only after two in a row (§9 "Pace").
- **Done** (three feedbacks without their family): the town's first levels and the played level's goal and closing
  (#365, #369, #370, #371), the scene-matched rest (#329), the first contrast note (#323) and the hard items' connections
  (#330, #332).

### 5.26 Lesson 36: the first feedback on #407

Lesson 36 was generated with LLA `05490fe` (main with #407 and #408), the bot at site_update_notifier `535ddaa`. It is the
first feedback on the closing's announcement and the aside on «hún» (#407, the aside after a pick-out answered «klukkan
tíu»; the closing asked every new item, so it said «today's new material»), and on the dative place forms in their frames
(#368): «Ég er að leita að bankanum.», then «This word is in it: bankanum — You know it as: bankinn — This form comes after
leita að», then the sentence asked; «hótelinu» the same way. The lesson rebuilt from its export is identical.

| | lesson 36 |
|---|---|
| length | 29.5 min, 111 exercises |
| new items; new components, weighted (target) | 9; 8 (8: raised from 7 on recall, 2 of 27 new items failed over three lessons) |
| theme (level); today's new items said as a turn of the played exchange | the town (2); «bankanum», «Ég er að leita að …», «Er hægt að ganga þangað?» |
| target reached | 16.7 min |
| longest stretch without a scene | 4.1 min |
| a sentence asked again within a minute | 0 |
| most narrations of one situation | 4 |
| feedback form: load; friction | **light** (the second in a row); other |
| «sooner» | none |

What the learner wrote, by what the lesson did:

- **"A pick-out opens with «You want to know …», so I start building the question; only then comes «Listen and
  answer»."** All eight pick-outs opened with the need and named the task last («You want to know: When does the bank
  open? Listen and answer.»); elsewhere a cue that opens with what the learner wants is a speaking task («You want
  breakfast before the tour. Say: …»). **Answered, in review:** the cue says the action first, «Listen, then answer:
  When does it close?», «Listen for the price, then say it.» (#409: #411).
- **"«Your turn» sounded unnatural."** «Now the same form with another word. Your turn.», then the cue itself («In
  Icelandic, say: That isn't a waterfall.»): the turn given a line before its task. **Answered, in review:** «Your turn.»
  goes from the form model (#411). The cause of the two: a cue's first words do not say what the learner is to do.
- **"The same kind of situation is sometimes practised twice in a row (looking for something warm)."** Two pick-outs of
  the clothes shop's first level, 23 seconds apart, each with the scene line «You're in a clothes shop, looking for
  something warm.» and the same need; #273's spacing covers situations, not a theme's scene line. **Open:** #273,
  reopened.
- **No remark on the dative forms, the aside on «hún» or the closing.** Load «light» a second time: the target had already
  risen to 8 on recall; lesson 37's export shows what the rule did with the two answers.
- **The replay's pace:** the replay recomputes the pace and target every lesson without storing them, as `generate` does;
  on a replay that stores them, the played exchange stops holding new items in lesson 41 rather than 40 (#410).

---

### 5.27 Lesson 37: the first feedback on #411

Lesson 37 was generated with LLA `4261704` (main with #411–#414), the bot at site_update_notifier `0555fd5`; rebuilt from its
export it is identical. It is the first feedback on the cue that says the action first (#411: eight pick-outs, each opening
«Listen…»; the form model without «Your turn.») and on a loanword with no slow split («Tókýó», #407). Small talk 4 played with
a heard turn (#414) comes in lesson 40 on the replay.

| | lesson 37 |
|---|---|
| length | 29.1 min, 120 exercises |
| new items; new components, weighted (target) | 9; 8 (8) |
| theme (level); today's new items said as a turn of the played exchange | small talk (2); «Ég bý í Tókýó.», «Hvað gerir þú?», «Ég er kennari.» |
| target reached | 18.8 min |
| longest stretch without a scene | 4.1 min |
| a sentence asked again within a minute | 1 |
| most narrations of one situation | 4 |
| feedback form: load; friction | **light** (the third in a row); other |
| «sooner» | none |

What the learner wrote, by what the lesson did:

- **"The listening question always asks the time, and the time never changes; the other pick-outs have no variety
  either."** All eight pick-outs came from turns heard in the last three lessons, each one line with fixed values («Við
  stoppum hérna í tuttugu mínútur og förum svo klukkan hálf þrjú.» → «klukkan hálf þrjú»); the line's other piece
  («tuttugu mínútur») was never asked, its words not yet taught. The rotation worked on the turn; within it the line was
  drawn at random from one. On the replay of lessons 37–44, from lesson 38 4 to 10 pick-outs a lesson repeat a line and answer
  heard in the three lessons before. **Answered, in review:** each pick-out turn has lines with other values the learner can say,
  and within a turn the answer's value heard least recently comes first, then its line; on the replay of lessons
  37–44, a pick-out repeating a question and value of the three lessons before: 9 in all (main 56), and a line and
  answer: 5 (main 51); a turn never gives the same value on two draws in a row. The rest is turns with two to four values drawn
  every lesson (#339, reopened: #417).
- **"The «could you speak more slowly» dialogue has come back so often that I know it."** `tungumal`, played whole in
  lesson 37, its eighth play, every four lessons since it was played whole. **Open:** #416.
- **"After a conversation, the way back to speaking practice is sometimes unclear."** The café's first level heard again,
  then at once «Say: What do you do for a living?»; four such exits in lesson 37. #387 marked the way back after a pick-out
  only. **Open:** #415.
- **No remark on the cue's wording** (#409's remark, «You want to know …» read as a speaking task) or on «Tókýó».
  Load «light» a third time in a row.

### 5.28 Lesson 38: the first feedback on #417

Lesson 38 was generated with LLA `ef59bdd` (main with #417 and #418), the bot at site_update_notifier `edbf4c8`; rebuilt from its
export it says the same (the transcript's written pronunciation notes aside). It is the first feedback on pick-out lines with other
values (#417: ten pick-outs, drawn across values).

| | lesson 38 |
|---|---|
| length | 29.9 min, 109 exercises |
| new items; new components, weighted (target) | 9; 8 (8) |
| theme (level); today's new items said as a turn of the played exchange | the town (3); «Ég er týnd.», «Hvar er veitingastaðurinn?», «Til hægri?», «Hvað er langt þangað?», «Geturðu sýnt mér á kortinu?» |
| target reached | 14.5 min |
| longest stretch without a scene | 4.5 min |
| a sentence asked again within a minute | 1 |
| most narrations of one situation | 4 |
| feedback form: load; friction | **light** (the fourth in a row); other |
| «sooner» | none |

What the learner wrote, by what the lesson did:

- **"In the conversations I say «Nei, takk.» and «Takk.» so many times: I am made to say them too often."** Seven asks of
  four set replies, five of them in the supermarket's and café's levels heard again, two in the town's two plays; on the replay
  of lessons 38–44, 34. Every sayable line was asked (#263). **Answered (#422):** in an exchange played again, a named set reply
  the learner plainly knows is voiced, not asked, and the opening says so; on the replay, 34 asks fall to 5, each in the first
  play of the day's exchange. A limited exception to "sayable → asked" (§9).
- **"In the closing part that covers today's new material, a listening question started: it felt nested."** At 28:42 a
  clothes-shop pick-out inside the closing, put there by the rule that breaks long runs. **Open:** #421.
- **"«Mér finnst gaman að hringja heim» (I like calling home): does it mean I like talking to my parents?"** The meaning
  leaves open whom one calls. **Open:** #209 (the authored line and its meaning, with a fluent speaker).
- **No remark on the pick-outs' answers** (lesson 37's remark that the time never changed). Load «light» a fourth time.

### 5.29 Lesson 39: the first feedback on #422

Lesson 39 was generated with LLA `5b822c2` (main with #422), the bot at site_update_notifier `68036e1`; rebuilt from its export it
says the same (the written notes aside). It is the first feedback on set replies voiced in exchanges played again (#422: four
voiced, «Takk.», «Já, takk.» twice and «Takk kærlega.», none asked there) and the second on #417's pick-outs (ten, with one catch).

| | lesson 39 |
|---|---|
| length | 30.1 min, 115 exercises |
| new items; new components, weighted (target) | 5; 9 (9) |
| theme (level); today's new items said as a turn of the played exchange | small talk (3); «Ert þú íslensk?», «Ég er japönsk.», «Ég er í vinnuferð.», «Ég vinn hjá litlu fyrirtæki.» |
| target reached | 15.6 min |
| longest stretch without a scene | 4.5 min |
| a sentence asked again within a minute | 0 |
| most narrations of one situation | 7 |
| feedback form: load; friction | **light** (the fifth in a row); other |
| «sooner» | «Ég vinn hjá litlu fyrirtæki.», reason: hard to hear |

What the learner wrote, by what the lesson did:

- **"At the end of a conversation part, where I expect more of the same kind of question, a question of another kind comes
  abruptly."** At 25:13 small talk 3 ends «Gaman að heyra það.» and at 26:06 «The directions are getting long. Hand over your
  map…» follows; 11 of the lesson's 12 conversations were followed by a drill with no line between. Lesson 37's remark again
  (#415). **Answered (#425):** a conversation that a drill follows ends with «That's the end of the conversation.», built into
  the lesson's time (about 30 minutes on the replay).
- **"In the written review, every audio-check message I have not dismissed follows the review's progress."** The 🔊 reply held
  only `reading.mp3`; Discord's preview of the review message shows the card on screen now. **Answered
  (site_update_notifier#176):** each reply names its card and the text spoken, fixed when 🔊 is pressed; to be confirmed on Discord.
- **«Ég vinn hjá litlu fyrirtæki.» was hard to hear.** Its next practice opens with the retry cue of #424 («Let's try to say this
  sentence in Icelandic again: …»), its first real case.
- **No remark on set replies** (#422's first feedback) **or on the pick-outs.** Load «light» a fifth time.

### 5.30 Lesson 40: the first feedback on #424, #425 and site_update_notifier#176

Lesson 40 was generated with LLA `2d9c671` (main with #424 and #425), the bot at site_update_notifier `379104c` (with #176);
rebuilt from its export it is identical (102 exercises, 29.5 minutes). It is the first feedback on the line that ends a
conversation (#425: «That's the end of the conversation.» eight times), on the retry cue (#424: «Ég vinn hjá litlu
fyrirtæki.», reported hard after lesson 39) and on the review's 🔊 replies named by card (site_update_notifier#176), and the
second on set replies voiced in exchanges played again (#422). Small talk's fourth level was the day's exchange. The owner's
notes on the transcript, sent with the feedback, count as remarks of this round.

| | lesson 40 |
|---|---|
| length | 29.5 min, 102 exercises |
| new items; new components, weighted (target) | 8; 11 (10) |
| theme (level); today's new items said as a turn of the played exchange | small talk (4); «Hvað ertu gömul?», «Ég er tuttugu ára.», «Ég er giftur.» |
| target reached | 17.6 min |
| longest stretch without a scene | 4.2 min |
| a sentence asked again within a minute | 2 |
| most narrations of one situation | 8 |
| feedback form: load; friction | **right** (after five «light»); other |
| «sooner» | none |

What the learner wrote, and what the owner found in the transcript and asked for, by what the lesson did:

- **"Is it normal in Iceland to ask someone's age out of the blue, or to introduce yourself as single and living alone?"**
  Small talk 4 opened «Someone sits down next to you and says hello.», then «Ask how old she is.», and the partner went on
  «Ég er einhleyp og bý ein. En þú?». The scene check reads generated sentences; nothing read an authored level's order.
  **Answered (#433):** the level opens with «Ég á afmæli í dag!», so the age has a reason, and the partner's line
  before «Ég er gift.» is her own marriage, in words the learner knows: «Ég er gift. En þú?».
- **The owner: a cue its answer does not answer, and a partner's reply in the wrong form.** «She asks if you're here with
  your family. Say you're married.» («Ég er gift» does not say whether you came with your family), and «Velkomin!», the
  woman's form, said twice in `kynning` to the learner's line in a man's voice. **Answered (#433):** the cue asks
  whether you're married; «Velkomin!» after the learner's own line becomes «Frábært!». A `validate` rule for gendered partner
  replies is not built.
- **The owner: a conversation played from its middle opens on a line that needs what came before.** In lesson 40 a catch on
  small talk's closing line followed with no scene named; on the replay of the export, a hard item's scene line opens on «Nú
  já! Hvar vinnur þú?» with nothing for «Oh, I see!» to answer. **Answered (#433):** every listening task opens with
  its scene line, and a scene line cut from the middle leads in with the learner's line its partner answers.
- **The owner: «Thank her.» → «Takk.» and «Say: no, thanks.» → «Nei, takk.» are still asked as tasks** in the authored
  dialogues (exercises 12 and 28), and familiar dialogues are still played whole. #422 voiced known set replies in theme
  exchanges only; lesson 38's remark recurs in another play mode. **Answered after the lesson:** authored dialogues voice them
  too (#430), and a fixed dialogue played whole four times is not played whole again (#431). #416 keeps what is left.
- **The owner: a listening question asks what the conversation just said.** The tour's first level, heard again at 22:52,
  says «Hér stoppum við í tuttugu mínútur.»; the pick-out at 23:27 asks «How long do we stop?». **Open:** #339, with #273.
- **The owner asked for optional help apart from the review's outcomes:** pronunciation or grammar help on the expressions the
  learner chooses, with no failure and no extra practice (pronunciation: «einhleyp», «afsláttur»). Nothing is explained where it
  is not needed: «tuttugu» is comfortable, and the age pattern is plain. **In review (site_update_notifier#180):** a request button
  on the feedback form, for pronunciation and grammar, outcome and load unchanged; the same during the review's recall check,
  and kinds for listening and use, are left.
- **The owner's ideas, as issues:** the learner's own name and age in lessons and the review (#428); instructions moved to
  Icelandic gradually, from two commands (#429).
- **No remark on the way back from a conversation** (#425's first feedback; lessons 37 and 39 remarked it) **or on the
  review's 🔊 replies** (site_update_notifier#176). Lesson 40's closing held no listening task (#421; on the replay, lesson 44
  does). Load «right» after five «light»; the ledger does not count the lesson settled (one twenty-point remark, four new
  families).

### 5.31 Lesson 41: the first feedback on #430, #432, #433 and #435–#437

Lesson 41 was generated with LLA `2df0e37` (main with #430–#437), the bot at site_update_notifier `c72150b` (with #180 and #183);
rebuilt from its export it is identical (127 exercises, 29.5 minutes). It is the first feedback on known replies voiced in an
authored dialogue (#430), the batch for lessons 41–50 (#432: arranging to meet), every listening task naming its scene (#433), the
closing as one block (#435, #437) and no pick-out on an answer just heard (#436).

| | lesson 41 |
|---|---|
| length | 29.5 min, 127 exercises |
| new items; new components, weighted (target) | 10; 10 (10) |
| theme (level); today's new items said as a turn of the played exchange | arranging to meet (1); «Ég fer á morgun.», «Það hentar vel.» |
| target reached | 16.1 min (3.8 min after it serving neither a target expression nor a scene) |
| longest stretch without a scene | 4.2 min |
| a sentence asked again within a minute | 1 |
| most narrations of one situation | 4 |
| feedback form: load; friction | **light** (after «right» in lesson 40); other |
| «sooner» | «lögreglustöðin», reason: hard to hear |

What the learner wrote, by what the lesson did:

- **"The four combinations of kem/fer and í kvöld/á morgun are mere substitutions: as learning, the four together feel very
  light."** `á morgun`, `í kvöld`, «Ég fer {time}.» and «Ég kem {time}.» cost 3 weighted components (1 + 0 + 1 + 1), and got 19
  exercises and 20 model answers on four sentences («Ég fer á morgun.» 6, «Ég fer í kvöld.» 4, «Ég kem á morgun.» 5, «Ég kem í
  kvöld.» 5): each item ran its own ladder although one sentence practises two of them, and two time words make only four
  sentences. **Open:** #439 (practice shared across the items a sentence says; not a change of the components' weights).
- **"The guide that simple replies are played, not asked, is repeated too often."** «Short replies like yes, no and thanks are
  played for you.» at 02:00, 17:38 and 21:13, about 19 s. Not a recurrence of lesson 38's remark: the replies voiced stay voiced.
  **Answered, in review (#440):** the guide once a lesson, then «The conversation again.».
- **The closing held nothing but today's new material** (nine recalls), and no pick-out asked an answer heard in the five minutes
  before (nine pick-outs and catches). The stretch before the closing was 17 recalls of known material, with no listening task
  (#437 found none to give there): the 3.8 minutes after the target that serve neither a target expression nor a scene.
- **«lögreglustöðin» hard to hear:** a «sooner» report; listening help apart from the review is site_update_notifier#179's.
  Load «light» after one «right»: H9's rule does not raise the pace on one rating.

### 5.32 Lesson 42: the first feedback on #440 and #448

Lesson 42 was generated with LLA `90122e1` (main with #442, #447 and #448), the bot at site_update_notifier `b74ccf3`; rebuilt
from its export it is the same (129 exercises, 29.4 minutes; the written notes aside). It is the first feedback on the voiced-reply
guide said once a lesson (#440: once, then «The conversation again.» three times) and on the goal narrowed to the lines the exchange
asks (#448: «Say you'll come this evening and say see you this evening. Listen for how to say you can't tomorrow.»). #442 had no
pattern taught with its filler to share practice across, and #447 had no report with its reason yet.

| | lesson 42 |
|---|---|
| length | 29.4 min, 129 exercises |
| new items; new components, weighted (target) | 10; 9 (9, lowered from 10: 53 items due against about 64 review slots) |
| theme (level); today's new items said as a turn of the played exchange | arranging to meet (2); none (2 of 10 in the played scene) |
| target reached | 19.3 min |
| longest stretch without a scene | 4.4 min |
| a sentence asked again within a minute | 1 |
| most narrations of one situation | 4 |
| confirmed recall by gap, 3–6 / 7–13 / 14+ days | 28/30 · 39/43 · 9/9 |
| feedback form: load; friction | **light** (a second time, after lesson 41); other |
| «sooner» | «regnhlíf», reason: hard to say |

What the learner wrote, by what the lesson did:

- **"Still odd to talk about marriage and age with another customer at a café, out of the blue."** Small talk 4 heard again at 24:40:
  «Someone sits down next to you and says hello.», a stranger's birthday, her age, then «Ég er ekki gift. En þú?». #433 had made
  «En þú?» ask the right thing, and the birthday gave the age a reason; nothing gave marriage one, and the scene line named no one
  the learner knew. A recurrence of lesson 40's remark (§5.30), so the lesson is not settled. **Answered, in review (#458, a data PR):**
  a coffee with Anna, the friend made at the guesthouse, said by the level's own scene line; her birthday leads to «Til hamingju! Hvað
  ertu gömul?», her remark on your ring to «Takk! Ég er gift.», and the level ends on «Skál!». On the replay of the export the
  level is heard whole in lessons 44 and 46, every line with its reason.
- **«regnhlíf», hard to say:** the request was saved and nothing could model it: no authored split, none of the sound rules, a single
  word. The replay shows two earlier requests dropped the same way, «vatnsglas» and «versla». **Answered, in review (#459, #457):** a
  one-word item reported hard is its own word, and «regnhlíf» is split («regn · hlíf»); on the replay lesson 43 plays it.
- **The owner's review of the export.**
  - A catch line answered something never heard: «You're in town.» → «Frábært. En pósthúsið?» (07:33). Open in #427.
  - The day's new material was not what the played exchange lets the learner do: directions, the umbrella and being late around an
    exchange about this evening (#327). On the replay from current main, today's new items said as a turn are 0, 3, 1, 0, 0, 2 in lessons
    42–47.
  - Easy substitutions still take many answers: «Ertu með regnhlíf?» 9 model answers, «Ég er sein/seinn.» 5 + 5 (#439, read again after #442).
- Load «light» a second time. Two «light» ratings raise the target by H9's rule when the window's failures are at most 25% and the
  review backlog is small (fewer due than half the review slots). The failures hold (2 of 29); the backlog does not: on the replay
  with lesson 42 rated «light», 47 items are due against about 64 slots before lesson 43, so its target stays at 9.

### 5.33 Lesson 43: the first feedback on #455, #458 and #459

Lesson 43 was generated with LLA `a466b6e` (main with #455 and #458–#460), the bot at site_update_notifier `42d9676`; rebuilt from its
export with the trip profile it is the same (115 exercises, 29.4 minutes; the written notes aside). It is the first feedback on the
«Listen.» way in (#455: once), a level's own scene line (#458: the coach ride's) and a word asked for always modelled (#459: «vatnsglas»
and «versla», dropped before, modelled). «Takk og bless!» (#450) is among its new items.

| | lesson 43 |
|---|---|
| length | 29.4 min, 115 exercises |
| new items; new components, weighted (target) | 11; 9 (9) |
| theme (level); today's new items said as a turn of the played exchange | small talk (5, the coach ride); «Ég bý í Ósaka.», «Hvar býrð þú?», «læknir» |
| longest stretch without a scene | 4.2 min |
| pick-outs heard in the last three lessons | 10 of 11 |
| feedback form: load; friction | **right** (after «light» in 41 and 42); other, unclear |
| «sooner» | «bílastæðið», «langt í burtu»; reasons: hard to hear, hard to remember |

What the learner wrote, by what the lesson did (the learner's remarks; the reviewer's measurements and diagnoses after them, labelled):

- **"«Same change» is said again and again with gaps in between; that it means «turn ég into hún» is too high-context."**
  *Reviewer:* «Say it about her:» in full twice (15:19, 16:18), then «Same change:» six times between other tasks, once more than four
  minutes after the last transform. The builder said it whenever the transform asked last had the same instruction (#405): G12 again,
  information cut that the learner needed. **Answered, in review (#463, #461):** «Same change:» only right after the same transform.
- **"The audio of «Ask where she lives.» is broken and cuts off midway."** *Reviewer:* the transcript has the full text three times
  (04:11, 23:15, 24:02), one cached clip; the export holds no audio. **Open (#462):** the clip is checked on the server, regenerated if
  cut off; a guard only once the failure is known.
- **"«hef komið» and «hingað» were never explained; one place asks only the answer, with no translation."** *Reviewer:* the coach ride
  asks «Hefurðu komið hingað áður?», translated in the first play, not in the late one (24:02); its reply «Ég hef verið hér áður.» is
  known, so the level is ready, and nothing asks whether the question is understood. **Answered in part, in review (#464, a data PR):**
  one note sets «komið hingað» against «verið hér», after the coach ride; the general check is #327's, with #265.
- *Reviewer:* the scene coherence improves to three of today's new items said as a turn; the replay from current main reads 1, 0, 0 in
  lessons 44–46 (#327). Ten of eleven pick-outs had been heard in the three lessons before (#339, with #451).
- Load «right» after two «light», with no remark on repetition: evidence against changing the components' weights (#439, kept for
  selective cases). One «right» does not settle the pace.

### 5.34 Lesson 44: the first feedback on #464 and #466

Lesson 44 was generated with LLA `122b7a1` (main with #463, #464, #466 and #467), the bot at site_update_notifier `1a85272`; rebuilt from
its export with the trip profile it is identical (106 exercises, 29.5 minutes). It is the first feedback on the aside that sets «komið
hingað» against «verið hér» (#464, before the coach ride's question) and on the guard against cut-off clips (#466, #467: «Ask where she
lives.» three times). No transform was asked, so «Same change:» (#463) is not heard yet. The owner's notes on the transcript, and on
lesson 45 as generated from this export, count as remarks of this round.

| | lesson 44 |
|---|---|
| length | 29.5 min, 106 exercises |
| new items; new components, weighted (target) | 11; 10 (9) |
| theme (level); today's new items said as a turn of the played exchange | arranging to meet (3, the late call); «Ég kem eftir tíu mínútur.» |
| target reached | 17.5 min |
| longest stretch without a scene | 4.4 min |
| a sentence asked again within a minute | 2 |
| pick-outs heard in the last three lessons | 4 of 4 |
| feedback form: load; friction | **right** (a second time); other |
| «sooner» | «á horninu», «hinum megin við götuna», «alltaf», «stundum», «aldrei»; reason: hard to remember |

What the learner wrote, and what the owner found and asked for, by what the lesson did:

- **"When the part that says a hard word piece by piece began, it did not say which word («regnhlíf»)."** The slow model opened
  «This word is hard to say.» and went to the pieces. The owner's flow: the word asked from its meaning, the answer, then the
  breakdown. **Answered (#468):** «Do you remember how to say this? An umbrella.», an answer pause, «regnhlíf», «Let's break down the
  pronunciation. Repeat each part.», the pieces and natural speed.
- **"The four-word expression new as one («hinum megin við götuna») was not practised enough"**, and the owner asked why it was not
  practised piece by piece. *Replay:* introduced at 03:48, then asked twice; its rungs after the first were dropped, because the bare cap
  counted its own sentence as said alone and no other sentence holds it; and a part introduced inside its sentence had no build-up.
  **Answered (#469):** a part that one frame alone holds keeps its four rungs (5 asks in all on the replay), and a part of three words
  or more is built up from its end. Cost: on the replay generated sentences go 18 → 7 and situations 19 → 10 in lesson 44; lesson 45 as
  generated from main after this round reviews 27 of its 53 due items (19 carried over), against 47 before it, the three build-ups and
  the café's new phrase included. The review backlog (§5.32) grows by them.
- **The owner: «Ask if she …» is answered «Ert þú …», not «Er hún …».** 53 cues asked a person with no one named after «ask», and the
  same wording served a real third-person question («Ask what her name is.» → «Hvað heitir hún?»). **Answered (#470):** «Ask her if
  she's Icelandic.», «Ask the receptionist if …», «Ask what the girl is called.»; `validate` fails a cue that asks a person with no one
  named.
- **The owner on the scenes:** the café server warned of nuts unprompted and answered an allergy with «Ekkert mál» (**answered, #471:**
  the learner asks «Get ég fengið köku án hnetna?» and says why); the late call opened with the theme's «Anna … wants to meet again.»,
  so the cue had to say that the meeting was arranged and that you were late (**answered, #475:** its own scene line).
- **The owner on lesson 45 as generated:** a conversation followed by another had no end line and the next opened «Now a short
  conversation.» (**answered, #473:** «Now another short conversation.»; #415's rule kept); a scene line opened with the learner's
  «Já, ég hef verið hér áður.» before any question (**answered, #472:** #427's lead-in comes after the question it answers); and
  «In a sentence.» named nothing once every part is asked through a sentence (**answered, #474:** the plain meaning cue).
- **The owner: «Ég er …», «Ég er ekki …», «Ertu …» bring nothing extra**, no gender and no other case. A task for later, recorded on
  #439 with #270.
- Load «right» a second time. The ledger counts the lesson settled: its twenty-point remarks are of two new families (`part-ladder`,
  `cue-addressee`). The owner classed #468 and #469 as bug fixes, not behaviour changes; with #470, #472–#474 lesson 45 will be the
  first built with six behaviour PRs, past the advisory two (§9 "Governance").

### 5.35 Lesson 45: the first feedback on #469, #471, #474 and #475

Lesson 45 was generated with LLA `fc0b69c` (main with #468–#476), the bot at site_update_notifier `f18c7c6`; rebuilt from its export with
the trip profile it is identical (117 exercises, 29.0 minutes). It is the first feedback on a part's rungs kept and a long part built up
from its end (#469: «við hliðina á bankanum», «fyrir framan hótelið»), the café's new request (#471, played twice), a part's generated
sentence cued by its meaning (#474: nine times, «Use it in a sentence.» once) and the late call's own scene line (#475). #468, #470,
#472 and #473 had nothing to play. It is the first lesson built with six behaviour PRs (§9 "Governance"; the owner classed #468 and #469 as
bug fixes).

| | lesson 45 |
|---|---|
| length | 29.0 min, 117 exercises |
| new items; new components, weighted (target) | 12; 9 (9) |
| theme (level); today's new items said as a turn of the played exchange | café (4); «Get ég fengið köku án hnetna?» |
| target reached | 21.2 min |
| due reviews asked / carried over | 19 / 23 of 48 |
| longest stretch without a scene | 4.3 min |
| a sentence asked again within a minute | 0 |
| feedback form: load; friction | **light** (after «right» in 43 and 44); none |
| «sooner» | «við hliðina á bankanum», «hinum megin við götuna»; reasons: hard to remember, hard to say |

What the learner wrote, and what the owner found and asked for, by what the lesson did:

- **No remark, load «light».** *Reviewer:* the lesson asked 19 of its 48 due reviews and carried 23 over (the written review's queue
  has 128 due), while today's new sentences came back four to six times: «Get ég fengið köku án hnetna?» 6, the two long parts 4 each
  after their introduction. The pace rule lowers the next target (9 → 8) after such a lesson; inside it, every new item kept its four
  rungs. **Answered, in review (#478):** when the due reviews cannot fit, each new item gives up its second rung; on the replay 34 of 48
  reviewed, 10 carried over, each new item asked at most once less.
- **«við hliðina á bankanum» and «hinum megin við götuna», hard to remember and to say**, after #469 gave them four rungs and a
  build-up: more asks in one lesson did not make them stick. The «say» reason owes the sentence's retry from its meaning, word by
  word (#424), in lesson 46: its first real case for a part. Read next-day recall before adding practice.
- **The owner: after «Það tekur svona tíu mínútur.» the time is «svona tíu mínútur», not «tíu mínútur».** The pick-out's answer was the
  bare value; «svona» was not a word the learner knew, and the answer would have been most of the line. **Answered, in review (#477, a
  data PR):** «svona tíu mínútur» is a duration filler of its own, and the town's duration lines answer with it.
- No remark on the build-ups, the café scene or the cues (#469, #471, #474, #475, first heard). The ledger counts the lesson settled.

### 5.36 Lesson 46: the first feedback on #478 and #480

Lesson 46 was generated with LLA `1cf6716` (main with #477–#480), the bot at site_update_notifier `15e4975`; rebuilt from its export with
the trip profile it is identical (132 exercises, 29.9 minutes). It is the first feedback on the due reviews keeping their time when they
cannot fit (#478) and on a part reported hard tried as its sentence, then built up from its end (#480: «hinum megin við götuna», «við
hliðina á bankanum»). «svona tíu mínútur» (#477) was introduced as a new item and asked twice from its meaning; no pick-out played on it.
It is the first lesson built with two behaviour PRs (#478, #480).

| | lesson 46 |
|---|---|
| length | 29.9 min, 132 exercises |
| new items; new components, weighted (target) | 10; 8 (8) |
| theme (level); today's new items said as a turn of the played exchange | town (4); 0 |
| target reached | 19.2 min |
| items reviewed / due | 42 / 64 (lesson 45: 19 / 48); each new item gave up its middle rung (#478) |
| recall confirmed by gap, 3–6 / 7–13 / 14+ days | 29/31, 42/46, 9/9 |
| written review's queue | 130 due |
| longest stretch without a scene | 4.2 min |
| a sentence asked again within a minute | 0 |
| feedback form: load; friction | **light** (after «light» in 45); other (the note below) |
| «sooner» | «Til að taka með, takk.», «Mér finnst leiðinlegt að …»; reason: hard to remember |

What the learner wrote, by what the lesson did:

- **The grammar note on «heitur pottur» / «heiti potturinn» is careful, but recognising it by ear takes effort: «ur», «pottur», «inn»,
  «urinn», «potturinn» play in a row at one even gap.** *Reviewer:* the note's text is fine; its pieces (#198: #323) were five fragments
  at a 0.4 s gap, with no task and no word of what each group builds, while every other piece-by-piece model in a lesson asks the learner
  to repeat each part and ends on the whole at natural speed (`_slow_model`). **Answered, in review (#481):** a note's pieces follow
  that convention, and each group is led by what it builds («First a hot tub, from its end.»); the note is 32 s longer, and the replay
  loses two exercises.
- **Two older lines, hard to remember:** «Til að taka með, takk.» (last asked in lesson 34) and «Mér finnst leiðinlegt að …» (lessons 39
  and 41). Both were recalled at a long gap for the first time; the «sooner» report already brings them back at half their interval.
- **Another learner (15-minute lessons), after their lesson 26: the same conversation comes lesson after lesson, «skyr» in the fridge and
  «… costs 500 kr» every time; they ask for other things.** It reached us through the feedback sync (site_update_notifier#197). Their
  records: the supermarket's first level was heard again in 19 of their lessons 11–30, and its price pick-out, about skyr and milk only,
  in 8 of 11 lessons from 20. A level heard again (#218 b1) rests only within a lesson, and a path with few levels done draws the same
  ones every lesson; the owner's path, with 27 levels, does not show it. **Open (#483):** a level heard again rests across lessons, and
  the supermarket's lines name other things (#336).
- **No remark on the reviews (#478) or on the two long parts (#480).** The lesson reviewed 42 items, rated «light». Both long parts were
  tried as their sentence and built up from their end (02:50, 04:07) and asked again at 06:27 and 28:01. Their next-day recall is the
  read. The ledger does not count the lesson settled: the other learner's remark is a twenty-point part (#483).

### 5.37 Lesson 47: the first lesson built with #481

Lesson 47 was generated with LLA `127f73d` (main with #481 and #482), the bot at site_update_notifier `1459026`; rebuilt from its export with
the trip profile it is identical (125 exercises, 29.9 minutes). It is the first lesson built with #481 (a grammar note's pieces led and
repeated); neither note with pieces played, so #481 has had no feedback yet. It is the first lesson whose feedback arrived through the
feedback sync (site_update_notifier#197), with no manual export.

| | lesson 47 |
|---|---|
| length | 29.9 min, 125 exercises |
| new items; new components, weighted (target) | 6; 8 (8) |
| theme (level); today's new items said as a turn of the played exchange | town (5); 0 |
| target reached | 18.6 min |
| items reviewed / due | 57 / 73 (lesson 46: 42 / 64); the capacity estimate did not trigger the rung reduction (#478) |
| written review's queue | 125 due |
| longest stretch without a scene | 4.2 min |
| a sentence asked again within a minute | 0 |
| feedback form: load; friction | **light** (the third in a row); other (the remark below) |
| «sooner» | none |

What the learner wrote, by what the lesson did:

- **«kem» / «að koma» and «rigning» / «rignir» are hard to tell apart from the English.** *Reviewer:* the cues gave two answers one
  meaning. «It's raining.» asked for «Það rignir.» in lesson 46 and for the weather pattern's «Það er rigning.» in lesson 47 (`rigning`
  glossed «raining»); «Shout that you're coming.» asked for «Ég er að koma!» and «I'm coming now.» / «I'm coming later.» for «Ég kem …».
  No check read the meanings against each other (the meaning-gloss family, after «hringja heim» in lesson 38). **Answered (#484, merged):**
  `validate` fails for a cue meaning, written or spoken, in any of the file's languages, that two different sentences share. It found nine
  on `main`, and each is told apart: «It's rainy.», «I'll come later.» (and no «Ég kem núna.»), «Do you have an umbrella with you?», «私は寒い
  です。», «私は暑いです。», «…を見てみたいです。», and the six dative place forms spoken «the airport, as after to or for». On the replay of
  the export the lesson keeps its length and asks «It's rainy.» and «I'll come later.».
- **No remark on the reviews.** The lesson reviewed 57 of 73 due, rated «light». The capacity estimate did not trigger the rung
  reduction (#478, `reviews_starved` false); why the other 16 were not reviewed is not established. The written review's queue is 125 due.

### 5.38 Lesson 48: the first feedback on #484

Lesson 48 was generated with LLA `588c646` (main with #484), the bot at site_update_notifier `4f970b6`; rebuilt from its export with the trip
profile it is identical (123 exercises, 30.0 minutes). It is the first feedback on two answers never sharing a cue meaning (#484): «I'll come
soon.» asked for «Ég kem fljótlega.» and «Tell her it's raining.» for «Það rignir.», with no remark. #486 (the levels heard again take turns)
and #487 (the supermarket's other items) were merged after it was built.

| | lesson 48 |
|---|---|
| length | 30.0 min, 123 exercises |
| new items; new components, weighted | 9; 7 |
| theme (level); today's new items said as a turn of the played exchange | weather (1); «Hvernig verður veðrið á morgun?» |
| target reached | 20.2 min |
| items reviewed / due | 42 / 47 (lesson 47: 57 / 73); the capacity estimate did not trigger the rung reduction (#478) |
| written review's queue | 125 due |
| longest stretch without a scene | 4.3 min |
| a sentence asked again within a minute | 0 |
| feedback form: load; friction | **light** (the fourth in a row); other (the remark below) |
| «sooner» | «Hvernig verður veðrið á morgun?»; reasons: hard to remember, to hear and to say |
| help asked | how «ð» sounds in it, when it is heard and when it fades, and how it links to its neighbours |

What the learner wrote, by what the lesson did:

- **The goal at the start runs together and is hard to follow.** *Reviewer:* the goal was one narration of three sentences,
  «Today's goal: Ask about tomorrow's weather and say you need an umbrella. Listen for how to say the weather is good today.», the second
  and third each naming a part of the exchange. A note's prose is said sentence by sentence with a beat between them (#259); the goal,
  said in every lesson with a theme, was not. **Answered, in review (#488):** the goal is said sentence by sentence, a beat between them,
  in both languages; the narrowed goal said again keeps them. The replay is otherwise identical.
- **«Hvernig verður veðrið á morgun?», hard to remember, hear and say**, with a help request on «ð». It was introduced built up from its end
  and said as a turn of the played exchange, the first lesson since 45 to say a new item as one. The «sooner» report brings it back at
  half its interval, and the help request is answered by the bot's explanation. Read its next-day recall before adding practice.

### 5.39 Lesson 49: the first lesson built with #486 and #488

Lesson 49 was generated with LLA `9bace0d` (main with #486–#489), the bot at site_update_notifier `4347129`. Rebuilt from its export with the
trip profile it is identical (107 exercises, 29.5 minutes). It is the first lesson built with:
- the levels heard again taking turns (#486);
- the supermarket's third level, for lamb, and its other price lines (#487, data);
- the goal said sentence by sentence (#488).

The learner state held no record of when a level was last heard before this lesson, so #486's turns read from lesson 50 on. Lesson 49 heard
small talk 5 and town 4 again, as lesson 47 had. The goal, one sentence after «Today's goal:», drew no remark. No note with pieces played (#481).

| | lesson 49 |
|---|---|
| length | 29.5 min, 107 exercises |
| new items; new components, weighted (target) | 12; 7 (7) |
| theme (level); today's new items said as a turn of the played exchange | supermarket (3); 0 |
| target reached | 21.2 min |
| items reviewed / due | 27 / 43 (lesson 48: 42 / 47); the capacity estimate did not trigger the rung reduction (#478) |
| recall confirmed by gap, 3–6 / 7–13 / 14+ days | 32/34, 44/49, 11/12 |
| written review's queue | 125 due |
| longest stretch without a scene | 4.2 min |
| a sentence asked again within a minute | 2 |
| feedback form: load; friction | **light** (the fifth in a row); other (the note below) |
| «sooner» | «í fyrramálið»; no reason given |

What the learner wrote, by what the lesson did:

- **«fyrramálið» could have had syllable-by-syllable practice; the fine pronunciation practice of numbers was not needed; numbers asked
  the same way as other words feels wrong.**
  - *Reviewer, the numbers:* once the trip ordering ran out (181 of its 182 items met), the course order reached the numbers module.
    Lessons 47–49 introduced nine numbers as words: 40 and 50; 13, 14, 15 and 16; «fimmtán hundruð», «tvö þúsund» and «þrjú þúsund krónur».
    Each got the introduction, «Say: …» recalls and recombination («Ertu fimmtíu ára?»). Number exercises went from 5–13 a lesson in
    41–46 to 19, 19 and 22.
  - *Reviewer, the easy items:* the new items with no new word (component cost 0) took 308 s together: «Veðrið er gott í dag.» 105 s,
    «í dag» 63 s, the two prices 62 and 57 s, «fimmtán» 21 s. Each item with a new word took 58–88 s.
  - *Reviewer, the hard word:* «fyrramálið», a four-syllable compound inside a two-word item, took 58 s, word by word with no split. The
    hard-word rule reads one-word items only.
  - *The owner, on the cause:* a plain number needs no word's practice, «you learnt 50, now use 50 in another sentence» included. What is
    hard to retain, a hard concept, an idiom or a compound earns repetition from several sides. The forms of 1–4, and of the numbers ending
    in 1–4 («tuttugu og einn / ein / eitt»), are the reverse: their practice is short. The learner has each form through one frame
    (counting, prices and hours, tickets, living alone). No exercise asks for the form a noun's gender and case choose, and the feminine
    «tvær», «þrjár», «fjórar» have not come.
  - *The owner's lead of lessons 44/45 is the same cause:* substitutions that teach no gender or case. Lesson 41's «only substitution» is
    too. Ranked «later» then, it is now the first item of «Now».
  - **Open (#439, rewritten):** practice follows what is hard in an item, not its kind, in steps. Step 1 is numbers: plain ones introduced
    in the expression that needs them, with no ladder of their own; the forms of 1–4 practised as the choice a noun's gender and case make.
    Then adjective gender, then case through #270's frames, then the hard side (a compound inside a phrase split by its parts). #451 now
    keeps the larger numbers to the ear. No local fix was made for «fyrramálið» (owner).
- **«Hvernig verður veðrið á morgun?» was played slowly twice** (the owner, after the lesson). Lesson 48's report gave three reasons: hard
  to remember, to hear and to say. «say» owed the slow model and «hear» the listening support, and each played its own exercise (03:16 and
  04:00). Both said the sentence, word by word and at natural speed. **Answered, in review (#490):** a slow model that already plays the line
  by ear settles the listening support too. On the replay of the export the lesson drops the second exercise and fits two others (109
  exercises, 29.3 minutes). A single word reported both ways keeps both, since its listening support finds it in a sentence.
- **No remark on the reviews.** The lesson reviewed 27 of its 43 due items, rated «light». The capacity estimate did not trigger the rung
  reduction (#478), while the items with no new word took five minutes.
- **Another learner's lessons 29 and 30** were built before #486 and #487, rated «light», with no remark. Their lesson 31, built with
  `588c646`, has no feedback yet.

### 5.40 Lesson 50: the first lesson built with #490 and #492–#496

Lesson 50 was generated with LLA `ffaac54` (main with #490–#496), the bot at site_update_notifier `5479f96`. Rebuilt from its export with the trip
profile it is identical (120 exercises, 29.7 minutes). Before it was played, the owner reviewed a draft of it from main `13f3a71` and the lesson-49
record; the remarks are lesson 49's round in the ledger, and three were answered before the lesson was built (#494, #495, #496).

| | lesson 50 |
|---|---|
| length | 29.7 min, 120 exercises |
| new items; new components, weighted (target) | 6; 7 (7) |
| theme (level); today's new items said as a turn of the played exchange | clothes (3); 4 of 6 («jakka», «Þetta er of lítið.», «Áttu þetta í stærra?», «Áttu þetta í öðrum lit?») |
| target reached | 18.3 min |
| items reviewed / due | 61 / 58, 46 of them due (lesson 49: 27 / 43, 26 due) |
| written review's queue | 126 due |
| pick-outs whose line was heard in the three lessons before | 8 of 8 |
| feedback form: load; friction | **light** (the sixth in a row); none |
| «sooner» | «Áttu þetta í stærra?», «Áttu þetta í öðrum lit?»; reason: hard to say |

What the lesson played, by change, and what the learner wrote:

- **No remark.** The form carried no note.
- **Played:** «í fyrramálið», reported after lesson 49, was asked from its meaning and broken down as fyrr · a · mál · ið (#496). The number
  choice set «Þrjá miða, takk.» against «Það kostar þrjú þúsund krónur.», naming the accusative: «þrír» becomes «þrjá» (#493, #495). «Þetta
  reddast» was cued with the full café (#494). No new number came, so #492 had nothing to change. No line was reported both ways, so #490 did
  not act.
- **The scene:** four of the six new items were said as turns of the played exchange, after one in lesson 48 and none in 49, against the
  criterion of two (#327).
- **The pace.** The target fell from 9 to 7 over lessons 45–50 while every lesson was rated «light». The rule of §9 "Pace" is doing what it
  says: a lesson whose due reviews do not fit lowers the pace (lesson 49 asked 26 of its 43 due), and «light» raises it only with a small
  backlog. Lesson 50 asked 46 of 58 due, with the time #492 freed. Read whether the pace rises once the reviews fit, before any change to the
  rule.
- **The listening.** All eight pick-outs had been heard in the three lessons before (#339, the owner's remark on the draft). The time freed in
  lesson 49's replay went partly to pick-outs, so the pool's sameness weighs more now.
- **Another learner** sent no new feedback.

### 5.41 Lesson 51: the first lesson built with #498 and #499

Lesson 51 was generated with LLA `1ed8830` (main with #498 and #499), the bot at site_update_notifier `f5bf9e1`. Rebuilt from its export with the
trip profile it is identical (122 exercises, 29.8 minutes).

| | lesson 51 |
|---|---|
| length | 29.8 min, 122 exercises |
| new items; new components, weighted (target) | 11; 9 (8) |
| theme (level) | supermarket (3), played again |
| target reached | 17.3 min |
| items reviewed / due | 40 / 40: 35 of the 40 due, and 5 not due; one more due item practised in another exercise, 4 not practised (lesson 50: 46 of 58 due) |
| written review's queue | 132 due |
| pick-outs whose line was heard in the three lessons before | 5 of 6 |
| feedback form: load; friction | **light** (the seventh in a row); other |
| «sooner» | none |

What the lesson played, by change, and what the learner wrote:

- **Played without a remark:** the number choice «Einn miða, takk.» / «Eina pylsu með öllu.» (#493); «Ég vil herbergi fyrir tvær nætur.»
  brought forward for the feminine side of 2 (#498); a gendered word said of him and of her, «Hann er týndur.» / «Hún er týnd.» (#499); «átján»
  introduced plainly in «Ég er átján ára.» (#492).
- **The prices.** «fimm þúsund krónur» and «tíu þúsund krónur», every word known (component cost 0), were announced «Something new.» and «A
  new expression.» and asked four times each. The owner: being treated as new expressions feels wrong. #492 had made them light but still
  new; lesson 49's «tvö / þrjú þúsund krónur» came the same way. Four of the eleven new items were numbers (17, 18, 5,000, 10,000).
  **Answered, in review (#502):** a plain number made only of known words is asked as a use of them («Made of words you know.»), the model
  after it, once more later, and not in the closing. On the replay each is asked twice instead of four times.
- **A cue that leaves its answer open.** The written review asked «Your neighbour complains about the snow. Say you think it's beautiful.» for
  «Mér finnst snjórinn fallegur.»; «Mér finnst það fallegt.» answers it too. Eight situations said «it» for what their answer names.
  **Answered, in review (#500):** each instruction names it, and `validate` lists any that does not.
- **«Sjáumst í dag!»**, asked for agreeing in the morning to meet after lunch: the learner asked whether it is natural. One says «Sjáumst á
  eftir!». **Answered, in review (#501, data):** «í dag» is no fill of «Sjáumst {time}!».
- **The clip of «lin»** in the split vett · lin · ga is broken. The owner's run of `tools/cut_off_clips.py` on the server's cache found it at
  0.06 s against an estimate of 1.18 s: the margins the trimmer keeps around a clip with no sound. The service had answered silence, and the
  cut-off check (#462) left out lines of one or two words. **Answered, in review (#503):** a clip shorter than 0.15 s looks cut off whatever its
  words. The cached clip is renamed by hand on the server for the next render to synthesize it again.
- **The pace.** The target rose from 7 to 8 before lesson 51 was built, by §9 "Pace": lesson 50 left 12 of its 58 due reviews unasked, under
  the quarter that lowers the pace, and the last two lessons were rated «light» (the recorded reason). Lesson 51 asked 35 of its 40 due items;
  four («ein króna», «jakka», «Mér finnst snjórinn fallegur», «Þetta er of lítið») were not practised at all, yet the lesson recorded no due
  review as not fitted (`due_not_fitted` empty), so the rule will read lesson 51 as fitting every due item. Why the four were left, and the
  record with them, is not established. Lessons 52 and 53 are read before any change to the rule.
- **The listening.** Five of the six pick-outs had been heard in the three lessons before (#339; lesson 50: 8 of 8).
- **Another learner** sent no new feedback.

### 5.42 Lesson 52: the first lesson built with #502–#512

Lesson 52 was generated with LLA `dbe39f1` (main with #502–#513), the bot at site_update_notifier `4e01489`. Rebuilt from its export with the
trip profile it is identical (113 exercises, 30.2 minutes).

| | lesson 52 |
|---|---|
| length | 30.2 min, 113 exercises |
| new items; new components, weighted (target) | 9; 8 (8) |
| theme (level) | bus (1), new (#511) |
| target reached | 15.2 min |
| items reviewed / due | 36 / 45: 30 of the 45 due, and 6 not due. Of the 15 others, 14 had been asked by the learner's own written review that morning (#238: the audio does not ask them again), and one, «ein króna», is no longer in the course |
| written review's queue | 130 due |
| pick-outs whose line was heard in the three lessons before | 11 of 16 |
| feedback form: load; friction | **light** (the eighth in a row); other |
| «sooner» | none |

What the lesson played, by change, and what the learner wrote:

- **The long run, first played:** «Endurtaktu.» introduced, then said before «Repeat.» in the day's introductions (#507); the bus at the stop,
  «Númer sex …» and «Sex hundruð og þrjátíu krónur» heard (#511); «Það eru mínus þrjár gráður.» introduced whole, «mínus» and «gráður» never
  asked bare (#512); «korter í fjögur» in a partner's listening line (#509); «þrjár» met in the temperature, not by course order (#508). The
  hot-dog stand and family tickets (#510) and the tour desk (#513) did not play.
- **Played without a remark:** the number choice «Tvo miða, takk.» / «Það kostar tvö þúsund krónur.» (#493); «Hann er japanskur.» / «Hún er
  japönsk.» (#499); the weather opener the reply agrees with, «Það er kalt í dag!» (#506); «Say you think the snow is beautiful.» (#500).
  «Made of words you know» (#502) did not play: no plain number was new.
- **The endings.** «Getting used to the changing endings, «nafninu», «bókun», is hard.» Both came new inside the hotel's lines, «Á nafninu
  Yuki.» and «Ég er með bókun.», modelled and split word by word, with no word on their form: «nafninu» is «nafn» with «-inu», «the name»
  after «á»; «bókun» has no ending at all. The family (a form without why it is so, form-why) was answered for the number choice in lesson
  50 (#495) and recurs here, a twenty-point part. The course names why a form changes only for a known noun's other form (#270), and «nafn»
  was not known. **Open:** #439 step 3, case through #270's frames, covers a new noun met in a form other than its nominative.
- **«mínus þrjár gráður», always three.** The owner, after the lesson: far too often, always three. The sentence came new for weather 2 (#512)
  and was heard 19 times and said 9, all with «þrjár» (the introduction, two clozes, a hint, three meaning recalls, two situations); on the
  replay the learner says it again in lesson 54 (a situation) and 56 (a meaning recall, and the number choice of 3, whose only feminine line
  it is). The value is fixed in a line the learner says, the cause of the «þúsund» remark after lesson 51 (the
  family one-version), and its pattern, which would vary it, comes only once the sentence is known, with 2–4 only. #451 step 3 rotates the
  numbers the learner hears, not the ones they say. **Open:** #451 step 3b, a number line the learner says is practised over the values they
  know once introduced.
- **The pace and the due reviews.** §5.41 left open why lesson 51 left four due items unpractised and recorded none as not fitted. Read on
  lessons 51 and 52: three of lesson 51's four, and 14 of lesson 52's 15, had been asked by the written review the same morning, and the
  fourth each time is «ein króna», gone from the course after lesson 29 yet still counted due. Both lessons asked every due item they could,
  so `due_not_fitted` empty is right; `due_at_start` counts items the lesson cannot ask, so the rule's quarter is read against a larger
  number than the lesson had. Lesson 51's new items in the written review: 8 recalled, «vettlinga» hesitated, «fyrir tvær nætur» not
  recalled (lesson 52 asked it three times, a hard item with no other sentence to practise it through, #326).
- **The numbers.** «þúsund» 16 times, «tíu» 2, «fimm» 4. Every «þúsund» is in an older line with a fixed value: the number choice's «Það
  kostar tvö þúsund krónur.», «þúsund krónur» reviewed, and the scenes heard again with their pick-outs (the café's «Tvö þúsund krónur,
  takk.», the clothes shop's «átta þúsund» and «fjögur þúsund», the supermarket's lamb at «tvö þúsund»). That is #451 step 3's work.
- **The listening.** Eleven of the sixteen pick-outs had been heard in the three lessons before (#339; lesson 51: 5 of 6).
- **Another learner** sent no new feedback.

### 5.43 Lesson 53: the first lesson built with #515 and #516

Lesson 53 was generated with LLA `ffeb41c` (main with #515 and #516), the bot at site_update_notifier `5e82b83`. Rebuilt from its export with the
trip profile it is identical (110 exercises, 29.4 minutes).

| | lesson 53 |
|---|---|
| length | 29.4 min, 110 exercises |
| new items; new components, weighted (target) | 14; 8 (8) |
| theme (level) | hotel (1), new (#511); its lines taught in lesson 52 |
| target reached | 22.9 min |
| items reviewed / due | 52 due: one, «ein króna», is gone from the course and 6 had been asked by the written review that morning, so the lesson could ask 45. It practised 25 of them; 20 did not fit (`reviews_starved`). `reviewed_items` is 29: 27 due and 2 not due |
| conversations | 9, seven in the first thirteen minutes, 8.4 minutes: three fixed dialogues whole, five exchanges of two levels, one level heard again |
| pick-outs whose line was heard in the three lessons before | 2 of 4 |
| written review's queue | 123 due |
| feedback form: load; friction | **right** (the first after eight «light»); other |
| «sooner» | «Hvenær er útritun?», «Aðeins eitt, takk.», «trefil», «buxur», all hard to hear; a question on how «Aðeins eitt» is linked |

What the lesson played, by change, and what the learner wrote:

- **The long run:** «Hlustaðu.» introduced and said before «Listen.» (#507); the hotel desk as the day's exchange (#511); four pick-outs
  with four values, none of them «þúsund», «fimm» or «tíu» (#515: «klukkan sjö», «númer þrjú hundruð og fjögur», «sex hundruð og fimmtíu
  krónur», «þrjár mínútur»); price answers of 600, 400, 1,200, 5,000, 10,000 and 800 krónur. The number choice and «Það eru mínus … gráður.»
  over its values (#516) did not play. No remark on any of them.
- **«The same conversations repeat a lot.»** Three fixed dialogues were played whole for the fifth, sixth and seventh time («tynd»,
  «kynning», «veitingastadur»): the limit of four complete plays (#431) had not been reached by any, since the plays that grow a dialogue
  turn by turn do not count, and it never applied while an item was failed or reported hard. The hotel desk was heard three times (its two
  plays and an exchange cut from it for «Á nafninu Yuki.», failed in the review) and the clothes shop's third level twice (one exchange for
  each of «Áttu þetta í stærra?» and «Áttu þetta í öðrum lit?», reported after lesson 50). The cause is the one of lessons 37, 38, 40 and 46
  (known-repeat): a conversation is the vehicle for repeating a line. Meanwhile 20 of the 45 due items the lesson could ask did not fit.
- **«Where the speaking practice sits and where a conversation ends sometimes felt off.»** The exchange cut for «Áttu þetta í öðrum lit?»
  opened on «Æ, leiðinlegt.», a reaction to «Þetta er of lítið.», which was not in it; the one cut from the hotel desk opened with «Góðan
  daginn. Ég er með bókun.» in the model voice, with no word before it, and closed «That's the end of the conversation.» at the room
  number, with the key still to ask for. #427 and #472 each moved the opening one line back; the rule had no end.
- **Lesson 52's endings, confirmed by the review.** Of lesson 52's new lines, «Á nafninu Yuki.» and «Ég er með bókun.» were not recalled the
  next day; the other five asked were. They are the two the learner named («nafninu», «bókun»). #439 step 3 stands.
- **The load.** «Right» at a target of 8 with 14 new items, the reviews not fitting. H9's question after lesson 52 (the load stays «light»
  with the reviews fitting) did not arise.
- **Hard to hear.** Four of the day's new items, one reason. No listening support had been owed, so none played; by #447 it is owed for lesson 54 (not checked in the bot's state).
  The slow model says «Aðeins · eitt, · takk.» word by word, which takes out the linking the learner asked about.
- **The numbers of the exchanges.** «herbergi tvö hundruð og tólf» in each of the hotel desk's three exchanges, and on the replay in each
  of the next four lessons: #515 rotates the pick-outs' numbers and leaves the exchanges' as written.

**Built in this round:** a fixed dialogue retires after two complete plays, and a hard item's scene line is cut once a level, never from
the lesson's own, opening on a question or the learner's own cue and closed as a part when its level goes on (#519); the long run's step,
#451 step 3d, the number an exchange says rotates, with other rooms, hours, codes and fares for the hotel desk and the bus (#520).

On the replay of the export, lesson 53 by revision (the lesson could ask 45 of its 52 due items, above):

| | conversations; their time | due items practised of the 45; left | `reviewed_items` |
|---|---|---|---|
| main | 9; 8.4 min | 25; 20 | 29 |
| #519 alone | 5; 4.8 min | 41; 4 («Ég vil sjá lunda.», «{count} miða, takk.» and the two dative town names) | 45 |
| #519 and #520 | 5; 4.5 min | 43; 2 (the two dative town names) | 48 |

Neither asks every due item, and why the lesson fits two more with #520 was not traced. With #519 the target stays at 8 in the two lessons after (7 without it, the reviews not fitting). **The freed minutes
of the lessons after go to listening:** 7 and 14 pick-outs after the target in lessons 54 and 55 (2 and 3 without #519), 8 of 8 and 13 of
14 of them on a line heard in the three lessons before. That is #339's sameness, larger. With #520 the room is 115 and 212 in lesson 53,
then 306, 115, 212, 306 (212 in every exchange without it).

### 5.44 Lesson 54: the first lesson built with #519 and #520

Lesson 54 was generated with LLA `3943ff5` (main with #519–#521), the bot at site_update_notifier `97f23d1`. Rebuilt from its export with the
trip profile it is identical (137 exercises, 29.9 minutes).

| | lesson 54 |
|---|---|
| length | 29.9 min, 137 exercises |
| new items; new components, weighted (target) | 10; 7 (7) |
| theme (level) | museum (2), new |
| target reached | 21.5 min |
| items reviewed / due | 72 due: one, «ein króna», is gone from the course and 15 had been asked by the written review that morning, so the lesson could ask 56. It practised 54; the two left are the town names as dative fillers (`reykjavik_dat`, `akureyri_dat`), left in lesson 53 too. `reviewed_items` is 75: 56 due and 19 not due |
| conversations | 4, 2.8 minutes: the museum's two plays and two levels heard again; no fixed dialogue, no exchange cut from a level |
| pick-outs whose line was heard in the three lessons before | 4 of 4 |
| written review's queue | 122 due |
| feedback form: load; friction | **light**; other |
| «sooner» | none; a question on the case of «á mánudaginn» |

What the lesson played, by change, and what the learner wrote:

- **#519, first played, no remark.** Four conversations where lesson 53 had nine, and the due reviews fitted (54 of 56 against 25 of 45).
  The continuation's forecast of 7 pick-outs after the target did not hold: lesson 54 had 2.
- **The long run:** «Það eru mínus ellefu gráður.» asked from its meaning (#516: another value than «þrjár»); the number choice took «Einn
  miða, takk.» / «Eina pylsu með öllu.» (#515). #520 did not play: the museum's lines have no other number to say, and no exchange was cut.
  «Endurtaktu.» and «Hlustaðu.» were said with their English after them; each has one recall in the review, and the fade needs two.
- **«The practice of two adults and two children is too thick.»** «Tvo fullorðna og tvö börn, takk.», the museum's line, was new. Every word
  of it was known and it cost 0 of the target; it was introduced as «Something new.», built up from its end in five steps and said nine
  times (the introduction, a cloze said twice, a hint, a meaning recall, two situations, the level's two plays). The family is
  easy-substitution (lessons 41, 44, 49, 51, and the owner on #516): practice follows an item's kind. #502 covered a plain number made of
  known words; a phrase made of them had no such rule.
- **«The instructions in Icelandic did not increase.»** The pilot's two were taught in lessons 52 and 53. More were to come once their
  English had faded, which needs two recalls of each: the condition held the long run's first item still for a lesson the learner noticed.
- **The question on «á mánudaginn».** «What case is ~daginn?» The three days came new («Ég fer á mánudaginn.») with no word on their form:
  the accusative with the article, after «á» for a day. With lesson 52's «nafninu» and «bókun», failed in the review, this is the second
  round in three in which a new noun met in a form other than its nominative drew a remark or a question (form-why; #439 step 3).
- **Lesson 53's new items in the review:** 12 of 14 recalled; «Hvenær er útritun?» and «Áttu þetta í minna?» hesitated.
- **Hard to hear.** The listening support played for «Aðeins eitt, takk.» and «buxur»; «trefil» and «Hvenær er útritun?» had none in this
  lesson. No item was reported after lesson 54.
- **The load.** «Light» at a target of 7. It fell from 8 by the rule that slows a lesson whose due items nearly fill its review slots: «72
  items due vs ~76 review slots». But 16 of the 72 were not the lesson's to ask (15 asked by the written review that morning, one gone from
  the course), so it could ask 56 and fitted 54. The rule read a denominator a quarter too large (§5.42 saw the same on lessons 51 and 52).

**Built in this round:** a new phrase made of words the learner says is asked as a use of them, once more after a gap, in its scene and in the
closing (#523: on the replay the tickets sentence is said six times, not nine; it reaches two of the fourteen new phrases of lessons 54–58, and
the short ones with one new word keep nine, which is the rest of #518); the long run's step, #429's second: «Hægt.» for «Slowly.» and
«Hlustaðu aftur.» for a pick-out's «Listen again.», one a lesson (#524).

### 5.45 Lesson 55: the first lesson built with #523–#535

Lesson 55 was generated with LLA `b68faa3` (main with #523–#535), the bot at site_update_notifier `1dfea4b`. Rebuilt from its export it is
identical (134 exercises, 30.1 minutes; the trip profile is not in the replay's container, and the new items are the same without it).

| | lesson 55 |
|---|---|
| length | 30.1 min, 134 exercises |
| new items; new components, weighted (target) | 9; 8 (8) |
| theme (level) | tour (4), new |
| target reached | 21.6 min |
| items reviewed / due | 58 due by date, 48 the lesson could ask (#526: the others asked by the written review that morning). It practised 46; the two left are the town names as dative fillers (`reykjavik_dat`, `akureyri_dat`), left in lessons 53 and 54 too. `reviewed_items` is 66 |
| conversations | 7, 4.5 minutes: the tour desk's two plays, two levels heard again (meeting 2, small talk 4), three fixed dialogues cut to two or three turns; four of the seven in the first seven minutes |
| pick-outs whose line was heard in the three lessons before | 3 of 4 |
| written review's queue | 119 due |
| feedback form: load; friction | **light**; other |
| «sooner» | none |

Lesson 55 is the first built with eight behaviour PRs (#523, #524, #526, #527, #530, #531, #534, #535), against the two between lessons
that §9 "Governance" allows. So what it shows is read change by change from the transcript. The feedback cannot tell them apart: it is one
form and one remark for all eight.

What the lesson played, by change, and what the learner wrote:

- **The long run: three steps played, with no remark on them.**
  - #429's second step (#524): «Hægt.» was taught at the start, then said before «Slowly.» in five slow models.
  - #528 steps 1 and 3 (#531, #535): the goal ended on «Today's form work: One sentence you know, said of someone else.». At 14:09,
    «Ég kem í kvöld.» was said with «hún» and «þú», the verb named, and each asked. «Hún kemur í kvöld.» was the last question
    before the closing («Today's form work, once more.»).
  - #451 (#534): the tour desk's first play gave the booking number «þrír, sjö, einn, átta» and the coach «klukkan hálf átta»; the
    second gave the written «sex, fjórir, níu, tveir» and «klukkan átta». Meeting 2, heard again, said «hálf átta» for its written «sjö».
- **The remark: «After the practice of forms by gender and person, say something when the lesson goes back to the usual
  practice.»**
  - The subject choice (14:09) and the number choice (22:44: «Tvo miða, takk.» / «Ég vil herbergi fyrir tvær nætur.» / «Það kostar
    tvö þúsund krónur.») each open with their own line: «One verb, other subjects: its form follows who does it.» and «One number,
    different forms: it follows the word it counts.».
  - Each ends on the learner's last answer. The next question follows with nothing between: «How do you say: I don't need a key.» and
    «How do you say: I'm leaving on Saturday.».
  - Every other block that opens with its own line has a way back where a drill follows: a note says «Back to the lesson.» (twice), a
    pick-out «Back to speaking.» (four times), a conversation «That's the end of the conversation.» (seven times).
  - The family is pick-out-turns, the turns between tasks (`audiolesson/transitions.py`, #387, #415). The form work is a block of its
    own, but `MODES` counts it as a drill.
  - A twenty-point part: the learner names a switch that was not clear.
- **#527 played.** «fimmtudaginn is a form of fimmtudagur. The ending adds "the". It is the accusative: the form a day takes after á.»
  The same was said for «föstudaginn» and «laugardaginn». Lesson 54's question on «á mánudaginn» did not come back.
- **The pace (#526, #530).** The target rose from 7 to 8, since lesson 54 had fitted 54 of the 56 due items it could ask. «Light» again.
- **#523 did not play.** None of the nine new items is a phrase made only of words the learner says: «Get ég fengið frí á
  föstudaginn?» came with «frí» and «á föstudaginn» new.
- **Seven conversations and no remark.** Lesson 53 had nine, and the remark that they repeat (#519). Here three fixed dialogues were cut
  to two or three turns, not played whole, and #519's retirement does not count a cut play.
- **Lesson 54's new items in the review:** 10 of 10 recalled.
- **Hard to hear.** The listening support played for «Hvenær er útritun?» and «trefil», the two that had none in lesson 54. No item was
  reported after lesson 55.

**This round:**
- the long run's step: #528 step 2, the noun by its frame;
- the remark's answer: the way back after the form work, as one rule in `transitions.py` for every block that opens with its own line.

These are the round's two behaviour PRs.

### 5.46 Lesson 56: the first lesson built with #538, #539 and #541

Lesson 56 was generated with LLA `c90f448` (main with #536–#541), the bot at site_update_notifier `19a247d`. Rebuilt from its export it is
identical (119 exercises, 30.1 minutes).

| | lesson 56 |
|---|---|
| length | 30.1 min, 119 exercises |
| new items; new components, weighted (target) | 12; 10.5 (9) |
| theme (level) | bus (2), new |
| items reviewed / due | 57 due by date, 46 the lesson could ask; it practised all 46 |
| conversations | 8, 4.9 minutes: the bus's two plays, the clothes shop's third level, two fixed dialogues cut to three or four turns, three levels heard again |
| written review's queue | 125 due |
| feedback form: load; friction | **right**; none |
| «sooner» | «hleðslutæki», «vatnsflösku», «eggjum», hard to hear |

Three behaviour PRs, one more than §9 "Governance" allows between lessons. As with lesson 55, the lesson is read change by change from the
transcript.

- **The long run.**
  - #539 (the noun by its frame): «Hvar er bankinn?» / «Ég er að leita að bankanum.», «Here it is «bankanum», in the dative.»
  - #541 (a form the noun choice could set comes in as new material): «eggjum», charged at the form weight, 0.5.
- **#538 (the way back after the form work):** «That's the end of the form work.» once, after the number choice. The subject choice and the
  noun choice handed over to tasks that open with their own line. Lesson 55's remark did not come back.
- **Remark 1: «"Repeat" was learned in Icelandic, but some instructions still say it only in English.»**
  - Three lines say it: the new instruction's own introduction («… It means: Listen again. Repeat.»), «A sentence from a pattern you know.
    Listen, then repeat.» and «Let's build it up from the end. Repeat each part.».
  - A taught instruction was said in Icelandic only where it is a line of its own (`Builder._instruct`). Inside a longer English line it
    stayed English.
  - Family instruction-language; a twenty-point part, open (#429 step 2).
- **Remark 2: «The instructions in Icelandic and English together never end: is the full switch not coming yet?»**
  - «Endurtaktu. / Repeat.» was said seven times, four lessons after lesson 52 taught it, and 22 instructions in all came with their English.
  - The English waited for two recalls in the written review, and «Endurtaktu.» had had one (an interval of 3 days).
  - The owner: no complaint, given after a lesson, is understanding. The English now goes from the third lesson (#542).
  - Asked how a learner who is not ready says so, the owner chose one setting asked once by the bot over feedback on each instruction (#543,
    site_update_notifier#224).
- **Lesson 55's new items in the review:** 9 of 9 recalled.
- **Hard to hear:** three of the day's new words were reported. The next lesson played the listening support for two of them.

### 5.47 Lesson 57: the first lesson built with #542 and #543

Lesson 57 was generated with LLA `ac6eb9b` (main with #542 and #543), the bot at site_update_notifier `8f074a9` (with #224):
`--instructions pending`, resolved `gradual`, since the learner had met the phrases. Rebuilt from its export it is identical (120
exercises, 29.6 minutes).

| | lesson 57 |
|---|---|
| length | 29.6 min, 120 exercises |
| new items; new components, weighted (target) | 12; 10.5 (10) |
| theme (level) | weather (2) |
| target reached | 17.8 min |
| items reviewed / due | 55 due by date, 43 the lesson could ask; it practised all 43, and 44 in all |
| conversations | 6, 4.8 minutes: the weather's two plays, two fixed dialogues, two levels heard again |
| pick-outs | 6: one before the target was reached, five after |
| written review's queue | 130 due |
| feedback form: load; friction | **right**; other |
| «sooner» | none |

- **The long run, #429 (#542, #543):** 26 instructions in Icelandic. The 6 with their English are «Hlustaðu aftur.», taught in lesson 56;
  «Endurtaktu.», «Hlustaðu.» and «Hægt.» were said alone. No remark on the English being gone.
- **Remark 1: «No new Icelandic instruction came; without about one each lesson the switch will not progress.»**
  - The four authored instruction phrases were taught in lessons 52–56. The curriculum holds no fifth
    (`curricula/is-en/28-instructions.toml`), so the mechanism that teaches one a lesson had nothing to teach.
  - On the replay, lessons 58 and 59 teach none either.
  - By how often lesson 57 said them, the next instructions are «And at natural speed.» (9), «The answer:» (6), «Back to speaking.» (6),
    «That's the end of the conversation.» (5) and «Now a short conversation.» (4).
  - Family instruction-language; a twenty-point part, the long run's next step (#429 step 1).
- **Remark 2: «flugvellinum» is glossed «the airport (after 'to' / 'for')»; «dative» alone would be more accurate.**
  - Six dative place forms carry the gloss of the first frames that took them («Hvernig kemst ég að …?», «Ég er að leita að …»). It is
    wrong for the others: «á flugvellinum» is at the airport, «við hliðina á bankanum» beside the bank.
  - Since #527 and #539 the lessons name a form by its case. The gloss is the one place left that describes the form by an English
    preposition.
  - A precision problem, family form-why (#544).
- **Lesson 56's new items in the review:** 10 of 12 recalled. «Get ég skilað þessu?» was not recalled, and «Áttu hleðslutæki?» has no
  outcome yet.
- **Hard to hear (#447):** the listening support played for «eggjum» and «hleðslutæki», reported after lesson 56. «Vatnsflösku», the
  third, was recalled in the review.
- **The noun choice did not play.** No today's-items turn was left after the number choice.
- **Another learner (lesson 32, 15-minute lessons, the bot before #224):** «light», no remark.
  - «Endurtaktu.» was taught.
  - 81 items were due and 38 did not fit. Lesson 32 is the first of theirs to record it, so the trend is not yet known (H9).

**This round:** #429 step 1, the next instruction phrases, so a lesson teaches one again: the long-run step and lesson 57's twenty-point
part. Beside it, #544's glosses (data).

### 5.48 Lesson 58: the first lesson built with #546

Lesson 58 was generated with LLA `16f64f2` (main with #546 and #547), the bot at site_update_notifier `ca4fcf6`, `--instructions
gradual`. Rebuilt from its export it is identical (122 exercises, 30.2 minutes).

| | lesson 58 |
|---|---|
| length | 30.2 min, 122 exercises |
| new items; new components, weighted (target) | 12; 11.5 (11) |
| theme (level) | hotel (2) |
| target reached | 17.4 min |
| items reviewed / due | 62 due by date, 51 the lesson could ask; 6 not fitted («Hlustaðu.» among them); 45 practised, and new items' middle rung given to the reviews |
| conversations | 4, 2.9 minutes: the hotel desk's two plays, two levels heard again |
| pick-outs | 6, four of them after the target was reached |
| written review's queue | 128 due |
| feedback form: load; friction | **right**; other |
| «sooner» | none |

- **The long run, #429 step 1 (#546):**
  - «Og á eðlilegum hraða.» was taught first, at 00:15, then said 11 times with «And at natural speed.» after it.
  - With «Endurtaktu.», «Hægt.» and «Hlustaðu aftur.» (6 each), 29 instructor lines were in Icelandic.
  - No remark on the instructions.
- **The remark: «For each sentence the reason its case is chosen is not explained, and no practice nearby uses another case of the same
  word, so it stays vague: why the dative in «Fluginu er seinkað.», why the accusative in «klukkan sex á sundlaugina»?»**
  - «fluginu» is dative because «seinka» takes the dative and the passive keeps it. The second is the hotel exchange's partner line
    «Klukkan sex, við sundlaugina.» (its hour rotates, #534), accusative after «við». The lesson said neither reason.
  - The reason is said in three places only: a frame's `form_reason`, the eight phrases with `form_base` (#439 step 3), and the noun
    choice (#539). 51 phrases hold a non-nominative form of a noun the course has an item for, and none has a reason; «fluginu» is a form no
    item marks; a partner's line has no place for one.
  - The contrast did not play: the noun choice takes a today's-items turn the number choice left, and lessons 57 and 58 had none, with four
    nouns ready (fish, egg, hotel, bank). Lesson 58 brought in «sundlauginni» for the choice (#541) and set none.
  - Family form-why, as lesson 57's gloss remark (#544, built: #547); a twenty-point part (#548).
- **Lesson 57's new items in the review:** 10 of 12 recalled. «flugvellinum» was not recalled, and «Fer þessi strætó á flugvöllinn?» has no
  outcome yet (lesson 58 asked it again).
- **No «sooner» report** and no word reported hard to hear.

**This round:**
- the long run's step: #429 step 2, a taught instruction said inside a longer English line;
- the remark's answer: #548 step 1, the noun choice at a time of its own, setting the noun whose form the lesson brings.

These are the round's two behaviour PRs.

### 5.49 Lesson 59: the first lesson built with #529, #550–#552 and #554–#555

Lesson 59 was generated with LLA `75c3fe2` (main with #529, #550–#555), the bot at site_update_notifier `e339b85`, `--instructions gradual`.
Rebuilt from its export it is identical (125 exercises, 30.6 minutes).

| | lesson 59 |
|---|---|
| length | 30.6 min, 125 exercises |
| new items; new components, weighted (target) | 11; 10.5 (9) |
| theme (level) | weather (3) |
| lesson 58's new items in the review | **2 of 12 recalled**; 9 not recalled, 1 with no outcome |
| items reviewed / due | 54 due by date, 50 the lesson could ask; **22 not fitted**; 33 practised |
| conversations | 4: the weather's two plays, two levels heard again |
| pick-outs; catches | 6; 1 |
| written review's queue | 135 due |
| feedback form: load; friction | **right**; none |
| «sooner» | «Ég missti af strætó.», «Hafið þið laust herbergi?», hard to hear |

Six behaviour PRs, against the two between lessons that §9 "Governance" allows; the form has no remark, so nothing tells them apart.

- **The long run, #429:**
  - «Svarið:» was taught first, at 00:15; 35 instructor lines were in Icelandic (lesson 58: 29).
  - #551 played: «Let's build it up from the end.» «Endurtaktu.», three times; no «Listen, then repeat.» or «Repeat each part.» was left.
  - #554/#555 («Nú kemur stutt samtal.») waits for its turn, after «Aftur að tala.» and «Samtalinu er lokið.»: lesson 62.
  - No remark.
- **#548, lesson 58's remark (#550, #552):** the contrast played at 18:42, «After «þarf» and after «fyrir», the word changes.»
  «Ég þarf egg.» / «Ég er með ofnæmi fyrir eggjum.», each linked to a sentence the learner knows and asked by its meaning; the subject
  choice at 14:00 and the number choice at 22:05. No remark.
- **The pace (H9): lesson 58's new items, at a target of 11, were recalled 2 of 12** in the written review before lesson 59 (each a
  recorded failure); lesson 57's were 10 of 12. The rule took the target from 11 to 9, and lesson 59 still left 22 of the 50 due items it
  could ask. Lesson 58 was rated «right».
- **Hard to hear (#447):** two of lesson 59's own new sentences were reported, «Ég missti af strætó.» and «Hafið þið laust herbergi?».

**This round:** the long run's step, #429 step 4: a cue's frame («Say:», «How do you say:») in Icelandic once taught, the authored phrases
running out in lesson 62 (#557). No remark to answer; the second place goes to reading the pace (H9) on the next two lessons.

### 5.50 Lesson 60: the first lesson built with #556 (data)

Lesson 60 was generated with LLA `5562255` (main with #556, before #557), the bot at site_update_notifier `3151860`, `--instructions gradual`.
Rebuilt from its export it is identical (115 exercises, 30.0 minutes; the script byte for byte). No behaviour PR was merged between lesson 59
and lesson 60, so lesson 60 has no new behaviour to tell apart; #557 is first built in lesson 61.

| | lesson 60 |
|---|---|
| length | 30.0 min, 115 exercises |
| new items; new components, weighted (target) | 11; 8.5 (8) |
| theme (level) | hotel (3), the first level of #556's batch |
| lesson 59's new items in the review | **5 of 11 recalled**; 2 hesitated, 4 not recalled |
| items reviewed / due | 67 due by date, 52 the lesson could ask; **18 not fitted**; 39 practised |
| conversations | 4: the hotel's two plays, the town's sixth level and «innritun» heard again |
| pick-outs; catches | 2; 0 |
| written review's queue | 141 due |
| feedback form: load; friction | **right**; other (the note) |
| «sooner» | «Mér finnst leiðinlegt að …», to remember |

- **The remark (the written review):** «Your friend suggests a taxi. Say you'll go by bus instead.» asked for «Við förum með strætó.». The
  learner couldn't work the answer out from the cue (*文脈依存度が大きくてわからない*) and rated it «hesitated». The English «you» can't tell
  «ég» from «við», and the course holds both: «Ég fer á morgun.» and «Við förum á morgun.» had the same instruction. The family is
  meaning-gloss (a cue that leaves its answer open), and it recurs: lesson 51's «it». Answered by one check across the course (#559):
  `validate` fails on a «Við» answer whose cue names no group, and on a «Þú» answer whose cue talks about the person instead of to them. It
  found four cues.
- **The pace (H9):**
  - Lesson 59's new items, at a target of 9, were recalled 5 of 11 (lesson 58's 2 of 12, lesson 57's 10 of 12).
  - The four failures were «Hvar er strætóstöðin?», «ferjan», «Ég missti af strætó.» and «Hafið þið laust herbergi?». The last two were
    reported hard to hear after lesson 59, and three of the four had #529's heavy dose.
  - The target fell to 8, and lesson 60 still left 18 of the 52 due items it could ask.
  - `trait_rates` reads «a long word» at 33% (of 9) and «difficulty 3 or more» at 19% (of 52); #529 gave two of lesson 60's new items the
    heavy dose.
- **#556 played:** the hotel's third level (a room for a night, the price, breakfast). 4 of the 11 new items were said as its turns, and 8
  were inside the scene. On the replay of the export the new levels go on: the hotel's fourth in lesson 61, then the café's and the tour's
  fifth, then the hotel's fifth.
- **The long run, #429:** «Aftur að tala.» was taught at 00:15, and 34 instructor lines were said in Icelandic (lesson 59, by the same count:
  33). No remark on them.

**This round:** the long run's step, #429 step 5 (#560): «Kláraðu setninguna:» for a cloze's «Complete the sentence to say:» and «Eitthvað nýtt.» for «Something new.», the
instructor's most frequent English lines once «Segðu:» and «Hvernig segir maður:» are taught; taught in lessons 65 and 66 on the replay. Beside it, the remark's check (#559, data and `validate`). The pace rule doesn't change: the rule is already
lowering the target, and lesson 60's own new items, at a target of 8, are read first.

### 5.51 Lesson 61: built with lesson 60's revision, no new behaviour

Lesson 61 was generated with LLA `5562255`, the revision lesson 60 was built with, and the bot at site_update_notifier `3151860`, `--instructions
gradual`. Rebuilt from its export it is identical (113 exercises, 31.1 minutes). The bot's bump to `d14416b`, which holds #557, was still
open (site_update_notifier#229), so #557, #559, #560 and #562, merged after lessons 59 and 60, were not in it. Lesson 61 is the first built
with no PR; the first lesson the bot builds with current main is the first built with #557, #560 and #562 (#559 is data and a check).

| | lesson 61 |
|---|---|
| length | 31.1 min, 113 exercises |
| new items; new components, weighted (target) | 7; 8 (7) |
| theme (level) | hotel (4), Wi-Fi and breakfast |
| lesson 60's new items in the review | **5 of 10 recalled**; 1 hesitated, 4 not recalled; «Hvar er morgunmaturinn?» never taught |
| items reviewed / due | 80 due by date, 66 the lesson could ask; **34 not fitted**; 35 practised |
| conversations | 8: the hotel's two plays, two levels heard again, the hotel's third cut short, three authored; 7 ended with «Samtalinu er lokið.» |
| pick-outs; catches | 5; 0 |
| written review's queue | 131 due (lesson 60: 141) |
| feedback form: load; friction | **right**; other (the note) |
| «sooner» | «Get ég geymt töskuna hérna?», to remember |

- **The long run, #429:** «Samtalinu er lokið.» was taught at 00:22. 36 instructor lines were in Icelandic, as in lesson 60 by the same count.
  Steps 4 and 5 (#557, #560) wait for the bot's bump.
- **The note's first remark: «Samtalinu er lokið.» and «Aftur að tala.» are said in the conversation's male voice; make them different if
  possible.**
  - Every instruction in Icelandic is said by `native_b`, Gunnar. He is also the partner's default voice, and the profiles have only two
    Icelandic voices.
  - «Samtalinu er lokið.» ended 7 conversations; in 4 Gunnar had just spoken as the partner.
  - A new family, instruction-voice: nothing marks the instructor's Icelandic as the instructor's. It grows with #429 (about 111 lines a
    lesson from lesson 67 on the replay of lesson 60's export).
  - Options in #563; recommended: a third speaker for instructions, Gunnar at a fixed lower pitch.
- **The note's second remark: in a conversation, an expression the learner knows, not trivially easy, is played as an example instead of
  asked.**
  - The hotel's fourth level, played twice, said «Hvar er morgunmaturinn?» after «Here you would say:». That morning the written review had
    asked the same sentence for «morgunmaturinn» (lesson 60's).
  - Its phrase item, `hvar_er_morgunmaturinn`, was selected in lesson 60 and never taught. `line_role` reads the item, and a phrase is never
    sayable from pieces, although this sentence is the learner's own for another item and an instance of «Hvar er …?» with a fill they say.
  - A new family, sayable-heard. It meets #265's condition for reopening (a line the learner can say withheld); #265 is reopened with the fix.
- **The pace (H9):**
  - Lesson 60's new items, at a target of 8, were recalled 5 of 10. That is the third lesson under 80% (lesson 58: 2 of 12; lesson 59: 5 of
    11).
  - Lesson 58's failures recovered: seven of the nine were recalled at their next ask and one hesitated. Lesson 59's four were all recalled.
  - Lesson 60's four failures had 3–7 practices each, the recalled ones 3–4. Three of them, and the hesitation, are among seven lines of one
    desk that share «morgunmatur» or «nótt» (H5).
  - The target fell to 7. Lesson 61 left 34 of the 66 due items it could ask.
  - The options are in #564 (the owner's call, as «Now» item 1 said); recommended: keep the rule and read lessons 61 and 62.

**This round:** no behaviour PR. The long run's step 5 (#560) is built and has not reached the learner; a step 6 or an answer to a remark now
would add a fourth behaviour PR to the next lesson the bot builds (§9 "Governance"). The remarks' answers wait as issues (#563, #265), and the
pace's lever waits for the owner (#564).

### 5.52 Lesson 62: the first lesson built with #557, #560, #562, #567 and #570

Lesson 62 was generated with LLA `f5dc903` (current main), the bot at site_update_notifier `7166d67`, `--instructions gradual`. Rebuilt from
its export it is the same lesson (132 exercises, 30.2 minutes). The bot's bump reached current main, so lesson 62 is the first built with
#557 and #560 (the long run's steps 4 and 5), #562 (the written review), #567 (fixed dialogues) and #570 (#265); five behaviour PRs, three of
them merged after lesson 61's round, against the two between lessons that §9 "Governance" allows.

| | lesson 62 |
|---|---|
| length | 30.2 min, 132 exercises |
| new items; new components, weighted (target) | 9; 8 (6) |
| theme (level) | tour (5), on the coach |
| lesson 61's new items in the review | **6 of 7 recalled**; 1 hesitated («lykillinn») |
| items reviewed / due | 84 due by date, 70 the lesson could ask; **none left**; 70 practised (lesson 61: 34 of 66 left) |
| conversations | 5: the tour's two plays and three levels heard again; **no fixed dialogue** (lesson 61: three) |
| pick-outs; catches | 6; 1 |
| written review's queue | 130 due (lesson 61: 131) |
| feedback form: load; friction | **right**; other (the note) |
| «sooner» | «höfuðverk», «Hvað er símanúmerið þitt?», «Nú kemur stutt samtal.»; to remember, hard to hear |

- **The long run, #429:** «Nú kemur stutt samtal.» was taught at 00:17 and opened two conversations; 42 instructor lines were in Icelandic
  (lesson 61: 38 by the same count). «Segðu:» comes in lesson 63 on the replay of the export, then «Hvernig segir maður:», «Kláraðu
  setninguna:» and «Eitthvað nýtt.» in lessons 64–66; from lesson 64 about 120 instructor lines a lesson are in Icelandic.
- **The note's first remark: the conversation's male voice and the Icelandic instructions' voice are the same, so the switch is hard to
  hear.** The second remark of the family instruction-voice in two lessons (lesson 61's, #563). Every instruction in Icelandic is said by
  Gunnar, the partner's default voice. It is a twenty-point part, and it grows with each step of #429. The fix is the owner's choice of
  option on #563 (recommended: a third speaker, Gunnar at a fixed lower pitch, checked by ear); nothing is built for it before that.
- **The note's second remark: the explanation of a word's forms by the word before it seemed to start abruptly.** The authored contrast at
  18:25 (#552) opened on its lead, «After «þarf», the word changes.», straight after a recombine. The number, noun, subject and said-of
  choices each open with a framing line («One number, different forms: …»); the contrast had none, and nothing checked that a form-work
  block opens with one. The family is pick-out-turns (the turns between tasks), last remarked in lesson 55 and answered by #538's way back.
  Answered by #573: the contrast opens «One noun, two forms.», and `unmarked_turns` (the replay's row «turns between tasks with no line, or one
  out of place») now finds a form-work block with no opening line; on lesson 62 it finds this one.
- **The pace (H9): lesson 61's new items, at a target of 7, were recalled 6 of 7**, the seventh hesitated; the first lesson at 80% or more
  after three under it (lessons 58–60: 2 of 12, 5 of 11, 5 of 10). The load stayed «right». #564's acceptance (80% in two lessons of three)
  has one of two.
- **#567 played:** no fixed dialogue, and lesson 62 practised every one of its 70 askable due items, the first lesson since 57 to leave none;
  lesson 61 left 34 of 66 with three fixed dialogues. Thirty generated sentences, against eight in lesson 61.
- **#570 played:** «Hvar er morgunmaturinn?», heard and not asked in lesson 61, was asked at 04:05; the replay's heard-only lines read 0.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step, #429 step 6 (#572): the form work's own lines, «Segðu hverja setningu.» for «Now say each one.» and
«Æfingunni er lokið.» for «That's the end of the form work.», the most frequent English instructions left once steps 4 and 5 are taught
(26 and 15 in lessons 63–69 on the replay); taught in lessons 67 and 68. Beside it, the second remark's answer (#573). The voice waits for the
owner (#563).

### 5.53 Lessons 63 and 64: the first lessons built with #572, #573 and the instruction voice (#575–#578)

Lessons 63 and 64 were generated with LLA `e01e55d` (current main), the bot at site_update_notifier `6636051`, `--instructions gradual`.
Rebuilt from their exports, each is the same lesson (118 exercises, 30.7 minutes; 116 exercises, 30.5 minutes). Lesson 63 is the first built
with #572 (the long run's step 6), #573 (the form work's opening line) and the instruction voice of #563 (#575, #576, #577, #578): six behaviour
PRs, four of them merged by the owner outside a round, against the two between lessons that §9 "Governance" allows. Lesson 64 is built with the
same revision. There is one subsection for both, because one round reads them.

| | lesson 63 | lesson 64 |
|---|---|---|
| length | 30.7 min, 118 exercises | 30.5 min, 116 exercises |
| new items; new components, weighted (target) | 8; 8.5 (7) | 11; 9 (8) |
| theme (level) | café (5) | hotel (5) |
| the last lesson's new items in the review | lesson 62's: **6 of 9 recalled**; 2 hesitated, 1 not recalled («höfuðverk») | lesson 63's: **3 of 7 recalled**; 3 hesitated, 1 not recalled («Ég er veik.») |
| items reviewed / due | 41 due by date; **none left**; 42 practised | read from lesson 65's export |
| instruction lines in Icelandic | 82 (lesson 62: 42) | 116 |
| feedback form: load; friction | **right**; none | **right**; none (the note) |
| «sooner» | «Mér líður illa.», to remember | «ágætlega» |
| the bot's 解説 requests | «Mér líður illa.», «kvef» (twice) | «Hvar er næsta apótek?» («næsta») |

- **The long run, #429:** «Segðu:» was taught in lesson 63 and said 28 times, and «Hvernig segir maður:» in lesson 64 (33 times), both with the
  English after them. 116 instructor lines of lesson 64 were in Icelandic. On the replay of lesson 64's export «Kláraðu setninguna:», «Eitthvað
  nýtt.», «Segðu hverja setningu.» and «Æfingunni er lokið.» come in lessons 65–68, and then no authored phrase is left: lesson 69 teaches none.
- **The instruction voice (#563):** lessons 63 and 64 said every instruction in OpenAI's realtime voice «cedar», with the plain prompt of #577.
  There was no remark after lesson 63. **Lesson 64's note: lines such as «Samtalinu er lokið.» alone seem to stay high in tension.** This is the
  family's third remark (instruction-voice, lessons 61, 62 and 64), with a new cause:
  - each line is one take, cached and replayed («Samtalinu er lokið.» 4 times in lesson 64);
  - a take is checked for its words, not its tone;
  - a bright take stays in every lesson until its cache key changes.

  The options are on #563 (recommended: a retake list the owner fills by ear). Nothing is built before the owner's choice.
- **The pace (H9): next-day recall under 80% again at a target of 7 or less.** Lesson 62's new items, at 6, were recalled 6 of 9; lesson 63's, at
  7, 3 of 7. Six of the seven weak items are illness lines from the pharmacy theme (C4, boosted), taught while the lesson played another scene:
  «höfuðverk», «hita», «Ég er með …», «flensu», «Ég er veik.» and «Mér líður illa.». They come in as fillers of «Ég er með {…}», which the set
  cap exempts (H5, #564's lead a second time). Lesson 64's target still rose to 8: the pace read 3.5 of 24 weak (15%), where the next-day
  reviews say 5 of 24 (21%), because a later review that names lesson 62 as its source rewrites that lesson's outcomes (`note_outcome`). By
  #564's closing condition the levers come back as an issue: #579 (recommended: count the next-day outcome, then similar fillers apart).
- **#573 played:** four form-work blocks in lesson 63 and three in 64, each opening with its own line; the authored contrast did not play. No
  remark on how a block starts or ends. The replay's row of unmarked turns reads 0.
- **The form's «why», in text:** four 解説 requests, none about a noun's case set by a frame («mér» with «líða», «næsta» after the definite,
  «kvef»). The learner reads the reason in the bot, as the owner chose for #548 (2026-11-20). The anchor card would need a line for a form
  set by its verb, and one for an adjective (#548).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step, #429 step 7 (#580): an aside's own lines, «Smá útúrdúr.» for «A quick aside.» and «Aftur að efninu.» for «Back
to the lesson.» (19 each in lessons 64–71 on the replay), the most frequent English instructions an authored phrase can still say; taught in
lessons 69 and 70. No second behaviour PR: the remark's answer (#563) and the pace's lever (#579) are the owner's choice.

### 5.54 Lesson 65: the first lesson built with #580 and #582

Lesson 65 was generated with LLA `b4fdd66` (main with #580, #581 and #582), the bot at site_update_notifier `35797e8`, `--instructions
gradual`. Rebuilt from its export with a stand-in trip profile it is the same lesson: 115 exercises, 30.8 minutes, the tour's sixth level, ten
new items. It is the first built with #580 (the long run's step 7) and #582 (the pace counts the next-day outcome, the owner's first step on
#579): two behaviour PRs, as §9 "Governance" allows.

| | lesson 65 |
|---|---|
| length | 30.8 min, 115 exercises |
| new items; new components, weighted (target) | 10; 7 (7) |
| theme (level) | tour (6); **0 of the 10 new items inside it** |
| the last lesson's new items in the review | lesson 64's: **8 of 11 recalled**; 2 hesitated («magaverk», «Hvar er næsta apótek?»), 1 not recalled («ágætlega») |
| items reviewed / due | 74 due by date, 62 the lesson could ask; **17 not fitted**; 45 reviewed |
| instruction lines in Icelandic | 128 (lesson 64: 116) |
| feedback form: load; friction | **right**; other (the note) |
| «sooner» | «hálsbólgu», «tannpínu», «ágætlega», to remember |
| candidates confirmed | no late recall of «Mér er illt í höfðinu.» (taught at 20:43) |

- **The long run, #429:** «Kláraðu setninguna:» was taught at the start and said 8 times, «Complete the sentence:» after it. On the replay of
  lesson 65's export «Eitthvað nýtt.», «Segðu hverja setningu.» and «Æfingunni er lokið.» come in lessons 66–68, and #580's aside lines in 69
  and 70. Then the next most frequent English lines in lessons 65–72 are «These words are in it:» (18), «Let's build it up from the end.» (13)
  and «This word is in it:» (7): this round's step (#584).
- **The pace (H9, #582):** lesson 64's new items, at a target of 8, were recalled 8 of 11 the next day, and with #582 the pace read that outcome:
  the target fell to 7. Confirmed recall after a gap stays at 90% (3–6 days, 45 of 50), 93% (7–13, 64 of 69) and 94% (14+, 31 of 33).
- **New material outside its scene (H5, #579 step 2):** lesson 65 played the tour's sixth level and taught ten new items, none of them in it.
  Eight are illness and pain lines of the pharmacy and the accident (C4): «hálsbólgu», «tannpínu», «Hvar er þér illt?», «Mér er illt í
  höfðinu.» … Two of the three «sooner» marks are among them, and «Mér er illt í höfðinu.» had no late recall. This is the interference the
  owner's next step on #579 goes at: similar lines apart, a waiting level's lines kept for its lesson. It is a behaviour change, so it is
  checked on the replay first, as its own PR.
- **Three remarks:**
  - **An instruction's cue read as a second frame** (family `meaning-gloss`): «Say: How do you say, before what to say.» confused, and «Say "How
    do you say" as an instruction» would not. An instruction item's cue is its meaning, which in ten of the seventeen items was the English line
    plus where it is said. Every item's meaning now quotes the line and names it an instruction (#583, data).
  - **«vatn» as «ヴァフトン»** (family `reading-deck`, precision): the reading deck's hint. Katakana cannot write the breath before «t» or the
    voiceless «n» without adding vowels, and the hints have had no outside review (#586: such a word's hint is now IPA, the owner's choice).
  - **No way to mark a review item that did not come at once** (family `review-unmarkable`, new): the form's «sooner» menu is one Discord
    select of 25 options. Lesson 65's 10 new items took 10 of them and 15 of the 59 items it asked again took the rest; «húfu», asked at
    23:25, was 43rd. It is the owner's choice (#585; recommended: one option more, «その他（表現を入力）», matched against the lesson's items).
- **The instruction voice (#563):** no remark after lesson 64's. The retake list waits for the owner's ear.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step, #429 step 8 (#584): «Þessi orð eru í setningunni:», «Byrjum á endanum.» and «Þetta orð er í setningunni:»,
taught in lessons 71–73 on the replay; none of the three English lines is said from lesson 74. The remark that recurs most, an instruction's cue,
is answered as data (#583). The second behaviour place is left for #579 step 2 next round.

### 5.55 Lesson 66: the first lesson built with #584

Lesson 66 was generated with LLA `f268aba` (main with #583 and #584), the bot at site_update_notifier `747488a`, `--instructions gradual`. Rebuilt
from its export with a stand-in trip profile it is the same lesson: 123 of 123 exercises, 30.8 minutes, the town's sixth level, the same nine new
items. It is the first built with #584 (the long run's step 8) and with #583 (data): one behaviour PR, as §9 "Governance" allows.

| | lesson 66 |
|---|---|
| length | 30.8 min, 123 exercises |
| new items; new components, weighted (target) | 9; 6 (6) |
| theme (level) | town (6); **0 of the 9 new items inside it** |
| the last lesson's new items in the review | lesson 65's: **9 of 10 recalled**; «Mér er illt í höfðinu.» not recalled |
| items reviewed / due | 63 due by date, 51 the lesson could ask; **11 not fitted** |
| instruction lines in Icelandic | 137 (lesson 65: 128) |
| feedback form: load; friction; note | **right**; none; none |
| «sooner» | «Það er neyðartilfelli.» |

- **The long run, #429:** «Eitthvað nýtt.» was taught at the start, and an instruction was asked by name for the first time («The instruction
  "Something new".», #583), with no remark. On the replay of lesson 66's export, #584's three lines come in lessons 71–73. After them, the most
  frequent English instructions in lessons 66–73 are «Made of words you know.» (15) and a known conversation's «The conversation again. You know
  your lines: say them when it's your turn.» (14): this round's step (#588).
- **The pace (H9):** lesson 65's new items, at a target of 7, were recalled 9 of 10 the next day (90%), the first lesson over 80% since lesson 61.
  Lesson 65 left 17 of its askable due items, and the target fell to 6. Confirmed recall after a gap: 90% at 3–6 days (45 of 50), 93% at 7–13 (65
  of 70) and 87% at 14+ (33 of 38; lesson 65: 94%, 31 of 33).
- **New material outside its scene (H5, H4, #579):** lesson 66 played the town's sixth level and taught nine new items, none of them in it. Six
  are emergency and accident lines («Hjálp!», «Hringdu á sjúkrabíl!», «Það er neyðartilfelli.» …), and the «sooner» mark is one of them.
  - On the path that rebuilds lesson 66, the pharmacy and the accident (C4) are not ranked, so their levels never play. Their lines come by course
    order once the trip-ordered items have run out. Keeping a waiting level's lines for its lesson does not reach them.
  - On the replay, lesson 68 would teach seven family fillers of «Þetta er {person}.» while playing the hotel. With at most two fillers of one slot
    a lesson (#590), it teaches two, plays small talk's family level in the same lesson (4 of 12 new items inside it; before, 0 of 9), and the
    eight lessons keep their new material (81 items and 62 components, against 83 and 63).
  - Keeping a waiting level's lines was built and checked, and is not in #590: on a 15-minute course it brought back levels heard again in the
    lesson right after they were played (12 against a limit of 8, #483's family). The owner chose #579's option 1: a theme no trip profile ranks plays once the course order has brought its lines (#592); on the replay
    the accident's first level plays in lesson 66 with 6 of its 8 new items inside it, the pharmacy's in lessons 67 and 70.
- **No remarks.** The form has no note and no friction. The one «sooner» mark is a next-day signal, not a remark.
- **The pick-out rotation (#589):** checking #590 found an edge that exists on main: a turn whose next value's line does not fit the time left
  gives the value it gave last. #590 fixes it (the owner's review): such a turn sits the lesson out. The replay of lesson 66's export has two
  turns that give one value twice in a row, on main too («tólf», «mínus tvær gráður»): each has only one value the learner can be asked yet,
  which #339 allows.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 9 (#588), taught in lessons 74 and 75 on the replay, and neither English line is said from lesson 77. The
remarks' behaviour place goes to #579 step 2's first half (#590): «Now» item 1, the remark whose cause recurs most (lessons 60, 62–66). The
owner's choice on #579 is a third (#592), at the owner's request. The owner merged all three for lesson 67.

### 5.56 Lesson 67: the first lesson built with #588, #590 and #592

Lesson 67 was generated with LLA `590081e` (main with #588, #590, #592, #593, #594 and #595), the bot at site_update_notifier `c9cef40`,
`--instructions gradual`. Rebuilt from its export with a stand-in trip profile it is the same lesson: 119 of 119 exercises, 30.7 minutes, the
accident's first level, the same ten new items. It is the first built with three behaviour PRs, #588 (the long run's step 9), #590 and #592,
one over §9 "Governance"'s two at the owner's request.

| | lesson 67 |
|---|---|
| length | 30.7 min, 119 exercises |
| new items; new components, weighted (target) | 10; 6 (6) |
| theme (level) | accident (1), its first play (#592); **6 of the 10 new items inside it** |
| the last lesson's new items in the review | lesson 66's: **8 of 9 recalled**; «Það er neyðartilfelli.» not recalled |
| items reviewed / due | 40 the lesson could ask; **none left over** |
| instruction lines in Icelandic | 131 (lesson 66: 137) |
| feedback form: load; friction; note | **right**; other; four remarks |
| «sooner» (reason: to remember) | «Hvar er sendiráðið?», «Ég er með sjúkratryggingu.», «Það er neyðartilfelli.», «Ágætlega.» |

- **New material in its scene (H4, H5, #579):** the accident's first level played in the lesson that taught its lines: 6 of the 10 new items
  inside it (lessons 65 and 66: none), «Er allt í lagi?» said as a turn of the exchange. No slot brought more than two new fillers (#590).
  On the replay of lesson 67's export the pharmacy plays in lessons 68 and 69 and the accident's second level in 70; from lesson 68 the new
  items inside the played level fall back to 0–2 of 9–14 a lesson (smalltalk, hotel, supermarket levels heard again).
- **The pace (H9):** lesson 66's new items, at a target of 6, were recalled 8 of 9 the next day (89%), the second lesson over 80% in a row. The
  one failure, «Það er neyðartilfelli.», was also lesson 66's «sooner» mark, and is marked again. Lesson 67 asked every due item it could (40),
  and the replay's target rises to 8–11 over lessons 68–74. Confirmed recall after a gap: 90% at 3–6 days (45 of 50), 93% at 7–13 (65 of 70) and
  88% at 14+ (36 of 41).
- **The long run, #429:** «Segðu hverja setningu.» was taught (#572's first) and said in the form work. Lesson 67 said 131 instructor lines in
  Icelandic. On the replay of lesson 67's export, the lines already authored are taught in lessons 67–75 (step 9's in 74 and 75). After them,
  the most frequent English instructions in lessons 67–74 are a pick-out's needs, «Listen for how long it takes, then say it.» (13) and «Listen
  for the price, then say it.» (8), 35 with the other five needs: this round's step (#600).
- **Two remarks ask for a line's literal words (`form-why`):** «"Now say each one" has no "now" in its Icelandic», and «"The pain is here" says
  «hann»». Each line's literal words, and why «hann» stands for the pain, were in the transcript only (`pronunciation_notes`, never spoken), as
  for four other items. The idiom asides said literally (owner, after lesson 29) are the place for them: #601 (data) adds five, without a
  grammatical term. On the replay lessons 67 and 68 say all five.
- **Two remarks on the catch task in the accident's first level (#599):** asking what «fætinum» means while the woman lies hurt felt too
  leisurely (H7, `scene-plausibility`); and the leg was not practised enough, since no item holds it: a caught word without an item is heard
  once. Both wait for the owner's choice; recommended, «Mér er illt í fætinum.» as a line the learner says, and no catch on an urgent level.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 10 (#600), taught in lessons 76 and 77 on the replay, and neither English line is said from lesson 79. The
remarks' place goes to the `form-why` family, the one that recurs (lessons 29, 33, 49, 52, 57, 58, 67), as data (#601); #599 waits for the
owner's choice.

### 5.57 Lesson 68: the first lesson built with #600, #603, #605, #606, #611 and #613

Lesson 68 was generated with LLA `34c46e7` (main with #600–#619), the bot at site_update_notifier `d635c43`, `--instructions gradual`. Rebuilt
from its export it is the same lesson: 112 of 112 exercises, 31.3 minutes, the same six new items; the replay's transcript differs only by the
pronunciation notes, which `replay_lesson.py` does not pass to the transcript. It is the first built with six behaviour PRs, two of them the long
run's (#600, #611), all merged by the owner after lesson 67.

| | lesson 68 |
|---|---|
| length | 31.3 min, 112 exercises |
| new items; new components, weighted (target) | 6; 7 (7), «Æfingunni er lokið.» taught on top |
| theme (level) | daily (1), your day (#610); **4 of the 6 new items inside it** |
| the last lesson's new items in the review | lesson 67's: **8 of 10 recalled**; «Hvar er sendiráðið?» and «Ég er með sjúkratryggingu.», its two «sooner» marks, not recalled |
| items reviewed / due | 35 the lesson could ask of 46 due by date; **none left over** |
| instruction lines in Icelandic | 125 (lesson 67: 131) |
| feedback form: load; friction; note | **right**; other; one remark |
| «sooner» (reason: to remember) | «Mér er illt í fætinum.», «Ég horfi á sjónvarpið.» |

- **New material in its scene (H4, #327, #579):** the daily level's lines were taught in the lesson that played it, 4 of 6 new items as its turns
  (#610, #612); on the replay of lesson 68's export the played level holds 1–6 of 6–14 new items a lesson to lesson 76, and none from lesson
  77, when the ranked levels run out (#327's next batch).
- **The pace (H9):** lesson 67's new items, at a target of 6, were recalled 8 of 10 (80%). The two failures were lesson 67's «sooner» marks, and
  are the two items the replay lists as hard with no connection to practise them through (#326). Lesson 68 asked every due item it could. Confirmed
  recall after a gap: 90% at 3–6 days (46 of 51), 93% at 7–13 (67 of 72), 88% at 14+ (38 of 43).
- **The long run, #429:** «Æfingunni er lokið.» was taught. On the replay of lesson 68's export, the phrases already authored are taught in lessons
  69–80; after them, the most frequent English instruction is a hinted cue's «It starts with:», 46 times in lessons 68–75: this round's step
  (#620, «Fyrsta orðið er:»).
- **One remark, `meaning-gloss`:** the review question «Now say…» has an answer with no «nú». The cue was «the instruction "Now say each one"»: an
  instruction's cue quoted the English line it replaces (#583), and 13 of the 27 instruction phrases say other words. Lesson 67 remarked the same
  phrase; #601's aside said its literal words once, and the cue kept asking for the line. #621 (data) gives each instruction's cue its own words.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 12 (#620), taught in lesson 81 on the replay; the remark's cause as data (#621).

### 5.58 Lesson 69: the first lesson built with #620, #624, #625 and #626

Lesson 69 was generated with LLA `fed8ad5` (main with #620–#626), the bot at site_update_notifier `5d4080e`, `--instructions gradual` and
`--background ja` (#625). Rebuilt from its export it is the same lesson: 119 of 119 exercises, 30.1 minutes, the same new items; the transcript
differs only by the pronunciation notes, which `replay_lesson.py` does not pass to the transcript. It is the first built with four behaviour PRs,
one of them the long run's (#620), all merged by the owner after lesson 68.

| | lesson 69 |
|---|---|
| length | 30.1 min, 119 exercises |
| new items; new components, weighted (target) | 11; 8 (7), «Smá útúrdúr.» taught on top |
| theme (level) | likes (1); **6 of the 11 new items inside it** |
| the last lesson's new items in the review | lesson 68's: **3 of 6 recalled**; «Ég borða hádegismat.», «Ég horfi á sjónvarpið.» and «Mér er illt í fætinum.» not, the last two its «sooner» marks |
| lesson 67's two failures at their next ask | «Hvar er sendiráðið?» recalled; «Ég er með sjúkratryggingu.» not, its second failure |
| items reviewed / due | 44 the lesson could ask of 50 due by date; **7 left over** |
| instruction lines in Icelandic | 126 (lesson 68: 125) |
| feedback form: load; friction; note | **right**; other; one remark |
| «sooner» (reason: to remember) | «hjúkrunarfræðingur» |

- **The pace (H9):** lesson 68's new items, at a target of 7, were recalled 3 of 6 (50%), the lowest since lesson 58's 2 of 12. For the third
  lesson running, the items the learner marked «sooner» are the ones that failed the next day (lesson 67's two, lesson 68's two): the mark
  predicts the failure. The three failures and «Ég er með sjúkratryggingu.» are the replay's hard items with no connection to practise them
  through (#326). Confirmed recall after a gap: 91% at 3–6 days (50 of 55), 93% at 7–13 (68 of 73), 87% at 14+ (41 of 47).
- **New material in its scene (H4, #327):** the likes level played with 6 of 11 new items as its turns; on the replay the played level holds
  1–6 new items a lesson to lesson 76.
- **The long run, #429:** «Smá útúrdúr.» was taught. On the replay of lesson 69's export the phrases already authored are taught in lessons 69–81
  («Fyrsta orðið er:», #620, in 81); after them, the most frequent English instruction is «Here you would say:», 17 times in lessons 69–76, before
  a learner's line heard, not asked: this round's step (#628, «Hér segir maður:», taught in lesson 82).
- **One remark, `meaning-gloss`:** the written review put «Literally: I'm doing well.» after «Say you're doing well.» for «Ég hef það gott.», and
  the learner wrote that it is literally 'I have it good'. The line is the item's meaning (#559), labelled as its words; 18 of lesson 69's 47 review
  questions carry it, several not literal («Mér er illt í fætinum.», «Ég er með sjúkratryggingu.», «Ég fíla það.»). It is the family's third
  lesson in a row: English named as the Icelandic's words when it is not (#621, #624 for an instruction's cue). #629 names the line «Meaning:»
  (#627); an authored literal for such items is an idea that waits there.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 13 (#628), taught in lesson 82 on the replay; the remark's shared cause in the review's wording (#629).

---

### 5.59 Lesson 70: the first lesson built with #628 and #629

Lesson 70 was generated with LLA `a1759f1` (main with #628 and #629), the bot at site_update_notifier `7121dcb`, `--instructions gradual` and
`--background ja`. Rebuilt from its export it is the same lesson: 126 of 126 exercises, 30.4 minutes, the same new items.

| | lesson 70 |
|---|---|
| length | 30.4 min, 126 exercises |
| new items; new components, weighted (target) | 12; 8 (7), «Aftur að efninu.» taught on top |
| theme (level) | visit (1); **1 of the 12 new items inside it** («Já, takk.»); 10 are family lines of small talk's sixth and seventh levels |
| the last lesson's new items in the review | lesson 69's: **10 of 11 recalled**; «tónlist» hesitated |
| lesson 68's three failures at their next ask | all recalled («Ég borða hádegismat.», «Ég horfi á sjónvarpið.», «Mér er illt í fætinum.»); «Ég er með sjúkratryggingu.» too, at its third ask |
| items reviewed / due | 52 reviewed; 54 the lesson could ask of 70 due by date, **2 left over** |
| instruction lines in Icelandic | 131 (lesson 69: 126) |
| feedback form: load; friction; note | **light**, the first since lesson 55; other; one remark |
| «sooner» (reason: to remember) | «Aftur að efninu.», «Ég sakna fjölskyldunnar.», «Ég er í stærð medium.» |

- **The pace (H9):** lesson 69's new items, at a target of 7, were recalled 10 of 11 (91%), after lesson 68's 3 of 6; every failure of lessons 67
  and 68 but «Ég er með sjúkratryggingu.» was recalled at its next ask (it was recalled at its third). The «sooner» marks of lessons 67 and 68 predicted the next-day failure; lesson 69's one mark
  («hjúkrunarfræðingur», an old item) was not asked since. Lesson 70 is the first «light» after fourteen «right»: one rating does not raise the
  target (the rule wants two). Confirmed recall after a gap: 91% at 3–6 days (50 of 55), 93% at 7–13 (68 of 73), 88% at 14+ (42 of 48).
- **New material in its scene (H4, H5, #327):** the visit level played with 1 of its 12 new items inside it. Ten were the family's lines
  («bróðir minn», «Áttu systkini?», «Ég á tvær systur.», «Ég sakna fjölskyldunnar.» …), which small talk's sixth and seventh levels want: on
  the replay those levels play in lessons 82 and 84, and from lesson 77 to 81 the played level holds no new item (0 of 7–12). The ranked levels
  run out after lesson 76, as the replay of lesson 69's export said.
- **The long run, #429:** «Aftur að efninu.» was taught. On the replay of lesson 70's export the phrases already authored are taught in lessons
  70–82 («Hér segir maður:», #628, in 82); after them, the most frequent English instruction is «Use it in a sentence.», before a part's sentence
  right after the exercise that practised it: 9 times in lessons 70–77 and 9 in 78–79, rising as the course's parts grow. This round's step
  (#635, «Notaðu það í setningu.», taught in lesson 83).
- **One remark, `meaning-gloss`:** the learner wrote that «Ég sakna fjölskyldunnar.» (I miss my family.) is literally 'I miss the family', with
  no «my», and that its literal words would help. The item's English is its meaning, and the lesson said nothing of its words: the authored
  literal that #627 left waiting «unless the learner asks for it», now asked. #633 (data, merged) says them in an aside, played in lesson 71 on
  the replay. It is the family's fourth lesson in a row (67–70): each time the learner reads the English as the Icelandic's words.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 14 (#635), taught in lesson 83 on the replay; the remark answered by an aside (#633, data).

---

### 5.60 Lesson 71: the first lesson built with #634, #635, #637, #638, #639 and #640

Lesson 71 was generated with LLA `0646004` (main with #633–#640), the bot at site_update_notifier `d9e3fb6`, `--instructions gradual` and
`--background ja`. Rebuilt from its export it is the same lesson: 125 of 125 exercises, 30.8 minutes, the same new items; the transcript differs
only by the pronunciation notes, which `replay_lesson.py` does not print. It is the first built with six behaviour PRs, one of them the long run's
(#635), all merged by the owner after lesson 70; #637 changes only the Japanese lines, which this learner does not hear.

| | lesson 71 |
|---|---|
| length | 30.8 min, 125 exercises |
| new items; new components, weighted (target) | 7; 7 (7), «Þessi orð eru í setningunni:» taught on top |
| theme (level) | daily (2), the weekend; **4 of the 7 new items inside it** |
| the last lesson's new items in the review | lesson 70's: **9 of 12 recalled**; «Áttu systkini?», «Hann býr í Japan.» and «Ég sakna fjölskyldunnar.» (a «sooner» mark) hesitated |
| items reviewed / due | 64 reviewed; 65 the lesson could ask of 78 due by date, **none left over** |
| instruction lines in Icelandic | 133 (lesson 70: 131) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» (reason: to remember) | «Þessi orð eru í setningunni:», «Hvað gerir þú um helgar?», «Ég fer í ræktina.», «Ég horfi á sjónvarpið.», «hleðslutæki» |
| help request | on «Hvað gerir þú um helgar?»: how a small word such as «um» is chosen (answered by the bot) |

- **The pace (H9):** lesson 70's new items, at a target of 7, were recalled 9 of 12 (75%), none failed outright; the three hesitations are family
  lines of small talk's sixth and seventh levels, one of them the learner's «sooner» mark. Lesson 71 was «right» after one «light», and asked
  every due item it could. Confirmed recall after a gap: 91% at 3–6 days (51 of 56), 93% at 7–13 (68 of 73), 88% at 14+ (44 of 50).
- **New material in its scene (H4, H5, #327):** the daily level's second play held 4 of the 7 new items as its turns. On the replay of lesson 71's
  export the played level holds 3–7 new items a lesson to lesson 76 and none in lessons 77–82 (0 of 9–19): the ranked levels run out after lesson
  76, as the last two replays said.
- **`meaning-gloss`:** #633's aside played («Ég sakna fjölskyldunnar.» is literally 'I miss the family', 02:32), and no remark came: the first
  lesson without one of the family after four (67–70). #640's literal at an introduction has no authored literal to say yet on the replay.
- **The long run, #429:** «Þessi orð eru í setningunni:» was taught. On the replay of lesson 71's export the phrases already authored are taught in
  lessons 71–82, and «Notaðu það í setningu.» (#635) in 82, but one never is: a known conversation's opening, «Samtalið aftur. Þú kannt þínar
  setningar. …» (#588, step 9), which the trust check (#634) holds back, since no Icelandic text has «kannt þínar». Its English line is the most
  frequent one left, 14 times in lessons 71–78. This round's step (#641) says «setningarnar þínar», the noun first as Icelandic usually says it:
  the phrase is taught in lesson 75 on the replay and its English is not said from lesson 77 (11 times in lessons 77–84 on main).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 15 (#641), taught in lesson 75 on the replay. No remark to answer.

---

### 5.61 Lesson 72: the first lesson built with #641

Lesson 72 was generated with LLA `06001d4` (main with #641, #644 and #645), the bot at site_update_notifier `07cf180`, `--instructions gradual` and
`--background ja`. Rebuilt from its export it is the same lesson: 118 of 118 exercises, 30.7 minutes, the same new items. It is the first built with
one behaviour PR, the long run's (#641); #644 and #645 leave the lessons as they were (#643, a switch of the instructions' language).

| | lesson 72 |
|---|---|
| length | 30.7 min, 118 exercises |
| new items; new components, weighted (target) | 11; 8 (7), «Byrjum á endanum.» taught on top |
| theme (level) | likes (2), favourite food and the fermented shark; **3 of the 11 new items inside it** |
| the last lesson's new items in the review | lesson 71's: **3 of 7 recalled**; «Hvað gerir þú um helgar?» and «Ég fer í ræktina.» (both «sooner» marks) not recalled, «Ég fer út að ganga.» and «Ég læri íslensku.» hesitated |
| items reviewed / due | 40 reviewed; 38 the lesson could ask of 44 due by date, 2 left over |
| instruction lines in Icelandic | 134 (lesson 71: 133) |
| feedback form: load; friction; note | **light**; other; three remarks (below) |
| «sooner» | none |

- **The pace (H9):** lesson 71's new items, at a target of 7, were recalled 3 of 7 (43%): both failures were the learner's «sooner» marks, as in
  lessons 67 and 68, and the two hesitations family and daily lines. Lesson 72 was «light» with 11 new items (8 weighted components). Confirmed
  recall after a gap: 92% at 3–6 days (54 of 59), 93% at 7–13 (71 of 76), 88% at 14+ (49 of 56).
- **New material in its scene (H4, H5, #327):** the likes level's second play held 3 of the 11 new items as its turns. On the replay of lesson
  72's export the played level holds 3–6 new items a lesson to lesson 76, and none in lessons 77–79, where the pharmacy and the accident play
  (C4, #592) with none of the day's new items inside them.
- **`meaning-gloss`, its fifth lesson in six (67–70, 72):** the three remarks read the English beside a line as its words. «Ég fer út að ganga.»'s
  «I go for a walk.» has no «out»; «Mig langar í …»'s «I feel like …» has no verb after it (its aside, «literally 'me longs for coffee'», played at
  04:16); and «Byrjum á endanum.», glossed with its own words since #624 («Let's begin at the end»), does not say what the exercise does, which the
  English line it replaced did («Let's build it up from the end»). The first is #627's literal, which no item had: #647 authors the 21 candidates
  the learner has met and this line. The other two are a pattern's English and an instruction's purpose, the owner's choice (#648).
- **The long run, #429:** «Byrjum á endanum.» was taught. On the replay of lesson 72's export the phrases already authored are taught in lessons
  72–83, «Samtalið aftur. …» (#641) in 75. The most frequent English lines no phrase says are «Now part of a conversation.» (8 in lessons 72–79,
  every lesson) and a catch's «Now listen again.» (6), the pick-out's «Listen again.», which the learner has as «Hlustaðu aftur.». This round's
  step (#646) says the part's opening «Nú kemur hluti af samtali.» (taught in lesson 84 on the replay, gone in English from 86) and the catch's
  replay «Hlustaðu aftur.» (gone in English from lesson 73).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 16 (#646); the remark's cause as data (#647, #627's literals); the two remarks it does not answer wait for the
owner (#648).

---

### 5.62 Lesson 73: the first lesson built with #646 and #650

Lesson 73 was generated with LLA `2fcc82c` (main with #646, #647 and #650), the bot at site_update_notifier `3c55a4d`, `--instructions gradual` and
`--background ja`. Rebuilt from its export at its own revision it is the same lesson: 116 of 116 exercises, 30.3 minutes, the same new items; on
main (`9b1a2fc`) it is 113 exercises, 30.1 minutes, with the same new items and theme (#651's taxi lines and #652/#656's forms, merged since). It is
the first built with two behaviour PRs, the long run's (#646) and #650 (#648's two options); #647 is data.

| | lesson 73 |
|---|---|
| length | 30.3 min, 116 exercises |
| new items; new components, weighted (target) | 13; 8 (8), «Þetta orð er í setningunni:» taught on top |
| theme (level) | visit (2), after dinner in a friend's kitchen; **4 of the 13 new items inside it** |
| the last lesson's new items in the review | lesson 72's: **11 of 11 recalled** |
| items reviewed / due | 32 reviewed; all 31 due at the start asked |
| instruction lines in Icelandic | 142 (lesson 72: 134) |
| feedback form: load; friction; note | right; other; one remark (below) |
| «sooner» | none |

- **The pace (H9):** lesson 72's new items, at a target of 7 and a «light» rating, were all recalled (11 of 11). Lesson 71's two failures at their
  next ask: «Hvað gerir þú um helgar?» recalled, «Ég fer í ræktina.» not recalled again. Lesson 73 was «right» at a target of 8. Confirmed recall
  after a gap: 92% at 3–6 days (54 of 59), 93% at 7–13 (71 of 76), 87% at 14+ (54 of 62).
- **New material in its scene (H4, H5, #327):** the visit level's second play held 4 of the 13 new items as its turns. On the replay of lesson 73's
  export the played level holds 3–4 new items a lesson to lesson 76, then 1, 0, 0 and 0 in lessons 77–80, where the pharmacy, the accident and the
  bus play: the next batch (#327, the taxi and daily life) is due before lesson 77.
- **`meaning-gloss`, its sixth lesson in seven (67–70, 72, 73):** «まだ go for a walk と言われる場面がある / out が抜けている». #647 gave «Ég fer út
  að ganga.» its literal ('I go out to walk'), which the written review showed with the answer (4 of lesson 73's 48 questions carry one), but a
  lesson says a literal only when it introduces an item (#640), and this one was met in lesson 71. Its English, «I go for a walk.», was said at
  01:29 and in the daily-life level's cue, which the replay says in every lesson 73–80. #648's two answers played: «Byrjum á endanum.» said what it
  is for («We build the sentence up from its last words.»), with no remark. The owner's rule on #624, align the English where it can say the words,
  answers this line (#657, #659); for the other 21 items with a literal the options wait for the owner (#657).
- **The long run, #429:** «Þetta orð er í setningunni:» was taught; a catch's replay said «Hlustaðu aftur.» (#646) and «Now listen again.» is
  gone. On the replay of lesson 73's export the most frequent English instructions no phrase says are a part's way back, «That's enough of
  that conversation.» (8 of lessons 73–80), and «Now answer.» (7): this round's step 17 (#660) says them «Nóg af þessu samtali.» and «Svaraðu núna.», taught in lessons 85 and 86 on the replay.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 17 (#660); the remark's line aligned as data (#659); the other literal items wait for the owner (#657).

### 5.63 Lesson 74: the first lesson built with #660

Lesson 74 was generated with LLA `f04673c` (main with #659, #660 and #661), the bot at site_update_notifier `ec8acb1`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, which is its own revision, it is the same lesson: 121 of 121 exercises, 30.6 minutes, the same new
items. It is the first built with the long run's step 17 (#660); #659 is data.

| | lesson 74 |
|---|---|
| length | 30.6 min, 121 exercises |
| new items; new components, weighted (target) | 10; 9 (9), «Úr orðum sem þú kannt.» taught on top |
| theme (level) | daily (3), a friend calls: busy this evening, free tomorrow; **3 of the 9 new items inside it** |
| the last lesson's new items in the review | lesson 73's: **11 of 11 asked recalled** (the visit's dialogue line not asked yet) |
| items reviewed / due | 49 reviewed of 50 due at the start; none left over |
| instruction lines in Icelandic | 151 (lesson 73: 142) |
| feedback form: load; friction; note | **light**; other; one remark (below) |
| «sooner» | none marked (the reason «to remember» ticked) |

- **The pace (H9):** lesson 73's new items, at a target of 8, were all recalled the next day (11 of 11). «Ég fer í ræktina.», lesson 71's failure,
  was recalled at its third ask. Lesson 74 was «light» at a target of 9, after «right» for lesson 73. Confirmed recall after a gap: 92% at 3–6 days
  (54 of 59), 93% at 7–13 (71 of 76), 87% at 14+ (54 of 62).
- **New material in its scene (H4, H5, #327):** the daily level's third play held 3 of the 9 new items as its turns («Ég er upptekin.», «Ég er
  laus.»). On the replay of lesson 74's export the played level holds 3–4 new items in lessons 75 and 76, 1 in lesson 77 and none in lessons 78–83
  (the pharmacy, the accident, the bus). The next batch of #327 (the taxi, daily life) is due before lesson 77.
- **`meaning-gloss`, its seventh lesson in eight (67–70, 72–74):** «下記の振り返り問題はアイスランド語からの直訳を添えてほしい。英語から直訳すると
  Hvar fer ruslið? になってしまいそう» (the written review's "Where does the rubbish go?", answer «Hvar á ruslið að fara?»). The English has no word for
  «á … að», so the learner builds the Icelandic from the English. The item has no literal, and #627's candidate rules (for «is», «my» and «not»)
  did not find it. #624's rule answers it: "Where is the rubbish supposed to go?", as «Ég á að vinna á morgun.» says «supposed to» (#662: #663,
  data). `validate` now lists an «eiga að» that the English has no word for. The learner asked for the literal **with the question**, and today
  the bot shows it with the answer (#627). That choice waits for the owner (#662). #659's line, «I go out for a walk.», did not play: lesson 74's
  level is the call, not the walk.
- **The long run, #429:** «Úr orðum sem þú kannt.» was taught. #660's «Answer now.» was said in its new English words, and its phrase is taught
  later. On the replay of lesson 74's export the closing's «To finish, let's go back over (some of) today's new material.» and «Today's goal:»
  are the English instructions that no phrase says, in every lesson 74–81 (8 of 8). This round's step 18 (#664) says them «Að lokum: nýtt efni
  dagsins.» and «Markmið dagsins:»: taught in lessons 87 and 88 on the replay, alone from lessons 89 and 90. «Good. And the Icelandic?», which
  step 18 was to say, does not play on this path.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 18 (#664). The remark's line is aligned as data (#663). Whether the literal shows with the question waits for the owner (#662).

### 5.64 Lesson 75: the first lesson built with #664

Lesson 75 was generated with LLA `1ac55a5` (main with #663, #664 and #665), the bot at site_update_notifier `d07b750`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, which is its own revision, it is the same lesson: 122 of 122 exercises, 30.4 minutes, the same new
items. It is the first built with the long run's step 18 (#664); #663 is data.

| | lesson 75 |
|---|---|
| length | 30.4 min, 122 exercises |
| new items; new components, weighted (target) | 8; 8 (8), «Samtalið aftur. Þú kannt setningarnar þínar. Segðu þær þegar þú átt að tala.» taught on top |
| theme (level) | likes (3), a friend asks what you're doing; **3 of the 8 new items inside it** |
| the last lesson's new items in the review | lesson 74's: **10 of 10 recalled**, «Úr orðum sem þú kannt.» among them |
| items reviewed / due | 56 reviewed of 57 due at the start; none left over |
| instruction lines in Icelandic | 136 (lesson 74: 151) |
| feedback form: load; friction; note | **light**; other; three remarks (below) |
| «sooner» | «Samtalið aftur. …» (the day's instruction) and «Ég sakna fjölskyldunnar.» (the reason «to remember») |

- **The pace (H9):** lesson 74's new items, at a target of 9, were all recalled the next day (10 of 10), after lesson 73's 11 of 11. Lesson 75 was «light»
  at a target of 8, the fourth «light» in six. Confirmed recall after a gap: 92% at 3–6 days (54 of 59), 94% at 7–13 (72 of 77), 87% at 14+ (59 of 68).
  «Ég sakna fjölskyldunnar.», lesson 70's hesitation, is marked «sooner».
- **New material in its scene (H4, H5, #327):** the likes level's third play held 3 of the 8 new items as its turns («Ekkert sérstakt.», «Ég er að
  lesa góða bók.», «sundi»). On the replay of lesson 75's export the played level holds 4 new items in lesson 76, 1 in lesson 77 and none in lessons
  78–82 (the pharmacy, the accident, the bus). #327's next batch (the taxi, daily life) is due before lesson 77.
- **The instruction taught as material (`instruction-drill`, new):** «インストラクションのアイスランド語はインストラクションを通して何度も聞くので他の表現同様の
  練習は不要». The learner hears an instruction in every exercise that uses it. The lesson that teaches it also drills it as a line to say: an
  introduction, a cloze, a recall in the closing, then the written review. That took 44–52 s in lessons 72–74, and 90 s for lesson 75's three
  sentences. The learner needs to understand an instruction, not to say it (O2). The owner chose #666's option 3 (2026-12-03): an introduction,
  then a next-day check of what it means, with no drill (#675, site_update_notifier#268). On the replay of lesson 75's export, lessons 75–78 spend
  18–28 s a lesson on instructions, not 63–73 s: the due ones are no longer reviewed in the lessons either.
- **A long instruction (`instruction-drill`):** «今日の新出インストラクションはちょっと長すぎた。次回このくらい長かったら分割して欲しい». «Samtalið aftur. Þú kannt
  setningarnar þínar. Segðu þær þegar þú átt að tala.» is 14 words in three sentences, taught whole. On the replay of lesson 75's export, lessons 76–80
  teach the five pick-out needs, each of two sentences («Hvað tekur þetta langan tíma? Hlustaðu og segðu það.»). Answered by #669: a taught
  instruction is one sentence. An instruction of several sentences is said once the learner has each of its sentences. «Hlustaðu og segðu það.» is
  taught once for all five needs: on the replay lessons 76–78 teach «Hlustaðu og segðu það.», «Hvaða númer?» and «Hvað er hitinn?» (4, 2 and 3 words; before,
  9, 7 and 6), and the price and time needs are said in Icelandic from lesson 76, not 77 and 79.
- **«This is my friend (male).» (`note-by-ear`, precision):** «Friend (male) は読むには良いけど聞くと不自然». A recall disambiguator written for the eye
  was said in a pattern sentence, 12 times in lesson 75. `validate` checks an item said alone for brackets, but not a sentence's slot filled from
  `meaning` (#667). On the replay it comes back in lessons 77 and 80, twice each.
- **The long run, #429:** «Samtalið aftur. …» (#588, #641) was taught. On the replay of lesson 75's export, the catch's «He tells you:» is the most
  frequent English instruction that no phrase says (7 of lessons 75–82). This round's step 19 (#668) says it «Hann svarar:» («Hún svarar:» for
  her), taught in lessons 89 and 90 on the replay; the English line says «He answers:» from lesson 75. «Put it together yourself.» played in only one of the
  eight lessons.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 19 (#668), and the long instruction answered by #669. The owner's choice on drilling an instruction (#666) is built by #675, merged after lesson 76 is generated. The bracket said aloud waits as a precision fix (#667).

### 5.65 Lesson 76: the first lesson built with #668, #669, #675 and #676

Lesson 76 was generated with LLA `e9464f1` (main with #668, #669, #675 and #676), the bot at site_update_notifier `c3f7595`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, which is its own revision, it is the same lesson: 103 of 103 exercises, 30.6 minutes, the same new
items. It is the first built with the long run's step 19 (#668), the split of a long instruction (#669), the instruction's next-day check in place of its
drill (#675, the owner's choice on #666) and the breath kept after a final «ð» (#676, audio only).

| | lesson 76 |
|---|---|
| length | 30.6 min, 103 exercises |
| new items; new components, weighted (target) | 6; 9 (9), «Hlustaðu og segðu það.» taught on top |
| theme (level) | visit (3), a friend comes in: shoes off, coffee, make yourself at home; **4 of the 6 new items inside it** |
| the last lesson's new items in the review | lesson 75's: **7 of 8 recalled**, «Ekkert sérstakt.» hesitated |
| items reviewed / due | 44 reviewed; all 37 askable due at the start asked (49 due by date) |
| instruction lines in Icelandic | 123 (lesson 75: 136) |
| feedback form: load; friction; note | **right**; other; one remark (below) |
| «sooner» | «Farðu úr skónum.» (the reason «to hear») |

- **The pace (H9):** lesson 75's new items, at a target of 8 and a «light» rating, were recalled 7 of 8 the next day, «Ekkert sérstakt.» hesitated; «Samtalið
  aftur. …» was recalled. Lesson 76 was «right» at a target of 9, after four «light» in six. Confirmed recall after a gap: 92% at 3–6 days (54 of 59), 94%
  at 7–13 (72 of 77), 88% at 14+ (67 of 76).
- **New material in its scene (H4, H5, #327):** the visit level's third play held 4 of the 6 new items as its turns («Komdu inn.», «Farðu úr skónum.»,
  «Viltu kaffi?», «Láttu eins og þú sért heima hjá þér.»), the most since lesson 67. On the replay of lesson 76's export the played level holds 1 new
  item in lesson 77 and none in lessons 78–82 (the pharmacy, the accident, the bus): #327's next batch (the taxi, daily life) is still due.
- **The instruction (#669, #675):** «Hlustaðu og segðu það.» was taught alone, 4 words, in 22 s: an introduction and one retrieval, no cloze and no
  closing recall. The price, time and duration needs were said in Icelandic, four lines. No remark on the instruction's length or drill.
- **A need's voice (`instruction-voice`, recurring after lesson 64):** «Hvað kostar þetta? Hlustaðu og segðu það.» and «Klukkan hvað? Hlustaðu og segðu
  það.»: «それぞれ声がはっちゃけすぎていてとても変». Each need is one request of two sentences, a question then a command, to the instructions' realtime voice
  (#563); «Hlustaðu og segðu það.» alone, and the lesson's other one-sentence instructions, drew no remark. A take is checked for its words, not its tone
  (#678). Answered by #679: an instruction of several sentences is said one sentence at a time, each a clip of its own, so a need's «Hlustaðu og segðu
  það.» is the clip the learner was taught. On the replay the needs play 24 times in lessons 76–82. The tone of the bare questions is for the ear (#678's
  option 2).
- **The long run, #429:** «He answers:» (#668) did not play: the lesson had no catch. On the replay of lesson 76's export the form work's «Today's form
  work:» and «Today's form work, once more.» are the most frequent English instructions no phrase says (7 of lessons 76–82 each). This round's step 20
  (#677) says them «Æfing dagsins:» and «Æfing dagsins aftur.», taught in lessons 89 and 90 on the replay, after the phrases already queued.
- **`meaning-gloss`:** none, the second lesson in a row. #659's «I go out for a walk.» played twice.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 20 (#677), and the needs' voice answered by #679 (#678).

---

### 5.66 Lesson 77: the first lesson built with #677 and #679

Lesson 77 was generated with LLA `5018292` (main with #677 and #679), the bot at site_update_notifier `31d9233`, `--instructions gradual` and
`--background ja`. Rebuilt from its export at its own revision, it is the same lesson: 105 of 105 exercises, 30.2 minutes against 30.3, the same new
items; on main (`37fbb9e`, with #686–#688 and #691 since) it
rebuilds to 105 exercises and 30.1 minutes. It is the first built with the long run's step 20 (#677) and with an
instruction of several sentences said one sentence at a time (#679).

| | lesson 77 |
|---|---|
| length | 30.3 min, 105 exercises |
| new items; new components, weighted (target) | 12; 11 (10), «Hvaða númer?» taught on top |
| theme (level) | pharmacy (1), C4; **none of the 12 new items inside it**: they were the tour desk's lines (#682: «Hvað kostar ferðin?», «Ég vil fara á jökul.», «Er þetta þess virði?» …) |
| the last lesson's new items in the review | lesson 76's: **5 of 6 recalled**, «Láttu eins og þú sért heima hjá þér.» hesitated |
| items reviewed / due | 30 reviewed; 31 of the 38 askable due at the start asked, 7 not fitted (49 due by date) |
| instruction lines in Icelandic | 150 (lesson 76: 123; #679 says a need as two lines) |
| feedback form: load; friction; note | **right**; none; one remark (below) |
| «sooner» | «Ég vil fara í hvalaskoðun.» and «Er þetta þess virði?» (the reason «to remember»), both already at the heavy dose |

- **The pace (H9):** lesson 76's new items, at a target of 9 and a «right» rating, were recalled 5 of 6 the next day; the instruction «Hlustaðu og segðu
  það.» was recalled from its meaning (#675), and the «sooner» mark «Farðu úr skónum.» was recalled. Lesson 77 was «right» at 10, the second in a row; 7 of its 38 askable due items did not fit. Confirmed recall after a gap: 92% at 3–6
  days (58 of 63), 94% at 7–13 (74 of 79), 89% at 14+ (74 of 83).
- **New material in its scene (H4, H5, #327):** the pharmacy's first level played with none of the day's new items; they were the tour desk's lines that
  #682 added to the can-do scenarios, a scene no level plays yet. On the replay of lesson 77's export the played level holds at most 1 new item in each
  of lessons 78–83 (the restaurant's levels, #686, play in 78, 81 and 83). #327's next batch is still due.
- **The instruction's voice (`instruction-voice`, lessons 64, 76 and 77):** «あたらしいアイスランド語のインストラクションがまた少しはっちゃけていた気がする»
  (the new Icelandic instruction again felt a little over the top). The new instruction was «Hvaða númer?», a bare question, said twice as a
  one-sentence request. The needs were said one sentence at a time (#679), and «Hlustaðu og segðu það.», the taught clip, drew no remark. «A little»
  after lesson 76's «far too» says #679 helped, but #678's «wrong if» happened: every line remarked in lessons 76 and 77 is a question, and no statement
  or command has been since lesson 64. The realtime model performs a question as one it asks; a take is checked for its words, not its tone. Lesson 78
  teaches «Hvað er hitinn?» on the replay. The owner's choice on #678: a retake by ear, or a prompt of its own for question lines.
- **The long run, #429:** step 20 (#677) did not play: «Æfing dagsins:» is taught in lesson 89 on the replay, after the phrases already queued. On the
  replay of lesson 77's export «Now another short conversation.» is the most frequent conversation opening left in English (6 times in 5 of lessons
  77–83). This round's step 21 (#692) says it «Nú kemur annað stutt samtal.», taught in lesson 91 on the replay.
- **`meaning-gloss`:** none, the third lesson in a row.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 21 (#692). The voice remark waits for the owner's choice on #678; #689 (#631) is the other behaviour PR open before
lesson 78.

---

### 5.67 Lesson 78: the first lesson built with #689 and #692

Lesson 78 was generated with LLA `db73961` (main with #686–#692), the bot at site_update_notifier `be5fead`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, the same revision, it is the same lesson: 119 of 119 exercises, 30.3 minutes. It is the first
built with the long run's step 21 (#692), with a part asked only in a sentence the trust check allows (#688, #689), with the restaurant's levels
(#686) and with the tour's first and fifth levels released by rewording (#690).

| | lesson 78 |
|---|---|
| length | 30.3 min, 119 exercises |
| new items; new components, weighted (target) | 13; 10 (10), «Hvað er hitinn?» taught among them |
| theme (level) | restaurant (1), C3, the first play of #686's scene; **1 of the 12 new items inside it** («Takk fyrir matinn.»): the others were thanks, farewells and a photo request («Takk fyrir kvöldið.», «Góða ferð!», «Ég kem aftur.», «Geturðu tekið mynd af okkur?» …) |
| the last lesson's new items in the review | lesson 77's: **10 of 11 recalled**, «Ég vil fara í Bláa lónið.» hesitated; both «sooner» marks recalled |
| items reviewed / due | 46 reviewed; 46 of the 51 askable due at the start asked, 5 not fitted (71 due by date) |
| instruction lines in Icelandic | 150 (lesson 77: 150) |
| lines the trust check refuses | 0 said; the tour's first and fifth levels played again (#690) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «samstarfsmaður minn», «Mér er illt í höfðinu.», «Mér þykir það leitt.» (new today, at the heavy dose) and «vettlinga» (in «Eruð þið með vettlinga?», hesitated at its last review), the reason «to remember» |

- **The pace (H9):** lesson 77's new items, at a target of 10 and a «right» rating, were recalled 10 of 11 the next day, and its «sooner» marks
  «Ég vil fara í hvalaskoðun.» and «Er þetta þess virði?» were both recalled. Lesson 78 was «right» at 10, the third in a row; 5 of its 51 askable due
  items did not fit. Confirmed recall after a gap: 92% at 3–6 days (59 of 64), 94% at 7–13 (74 of 79), 89% at 14+ (75 of 84).
- **New material in its scene (H4, H5, #327):** the restaurant's first level played with 1 of the 12 new items inside it. The others are the lines of
  thanks and leave-taking that a farewell (C5) would hold, and a request for a photo; no level plays them yet. On the replay of lesson 78's export the
  played level holds at most 1 new item in lessons 79–83 (the pharmacy, the accident, the restaurant and the bus).
- **The instruction's voice (`instruction-voice`, lessons 64, 76 and 77):** no remark. Lesson 78 taught «Hvað er hitinn?», another bare question, said
  as one short clip (#679); the needs' questions played. One quiet lesson after two remarks is a lead, not a settlement; #678's options stand.
- **An instruction taught as a line to say (`instruction-drill`):** no remark, the third feedback in a row since #669 and #675 (lessons 76–78): both
  are done by §8's rule.
- **The trust check (#631):** no line it refuses was said, the first lesson built with #689's paths; the tour's levels 1 and 5 played.
- **The long run, #429:** step 21 (#692) did not play: «Nú kemur annað stutt samtal.» is taught in lesson 91 on the replay, after the phrases already
  queued. On the replay of lesson 78's export «Your turn.», a recombine cue's lead before «Segðu:», is said 4 times in lessons 78–83 and the cue's
  other lead, «Put it together yourself.», 8 times. This round's step 22 (#694) says «Your turn.» «Nú er komið að þér.» once taught: taught in lesson 92 on
  the replay, said 5 times in lessons 92–97 in place of the English.
- **`meaning-gloss`:** none, the fourth lesson in a row.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 22 (#694). No remark to answer; the voice remark waits for the owner's choice on #678.

---

### 5.68 Lesson 79: the first lesson built with #694

Lesson 79 was generated with LLA `f5ad261` (main with #694 and #695), the bot at site_update_notifier `1725dcb`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, the same revision, it is the same lesson: 112 of 112 exercises, 30.4 minutes, the same transcript.
It is the first built with the long run's step 22 (#694).

| | lesson 79 |
|---|---|
| length | 30.4 min, 112 exercises |
| new items; new components, weighted (target) | 10; 9 (9), «Fyrsta orðið er:» taught among them |
| theme (level) | pharmacy (2), C4; **none of the 9 new items inside it**: a charger («Áttu hleðslutæki?», «Hvar get ég hlaðið símann?»), small talk's reactions («Einmitt.», «Er það?», «Í alvöru?»), a coach tour and a shop («Ég fer í rútuferð.», «Ég ætla að kíkja í Bónus.» …) |
| the last lesson's new items in the review | lesson 78's: **13 of 13 recalled**, «Hvað er hitinn?» and «Mér þykir það leitt.» (a «sooner» mark) among them |
| items reviewed / due | 50 reviewed; 50 of the 60 askable due at the start asked, 10 not fitted (83 due by date) |
| instruction lines in Icelandic | 135 (lesson 78: 150) |
| feedback form: load; friction; note | **right**; none; one remark (below) |
| «sooner» | «Í alvöru?» and «Ég ætla að kíkja í Bónus.» (new today), «Það er neyðartilfelli.», «Ég horfi á sjónvarpið.» and «Ég var rænd.», the reason «to remember» |

- **The pace (H9):** lesson 78's new items, at a target of 10 and a «right» rating, were all recalled the next day, the first full score since lesson 74.
  Lesson 78's other «sooner» marks («samstarfsmaður minn», «Mér er illt í höfðinu.», «vettlinga») were not due and not asked. Lesson 79 was «right» at a
  target of 9, the fourth «right» in a row: the target fell from 10 because 5 of lesson 78's 51 askable due items did not fit, and lesson 79 left 10 of 60.
  Confirmed recall after a gap: 92% at 3–6 days (60 of 65), 94% at 7–13 (76 of 81), 89% at 14+ (75 of 84).
- **New material in its scene (H4, H5, #327):** the pharmacy's second level played with none of the day's new items; they were lines of Tier C's
  additions (#682) that no level plays. On the replay of lesson 79's export the played level holds at most 1 new item in lessons 80–84 (the accident, the
  restaurant and the bus). «Before the trip» item 1's scenes are still the answer.
- **The instruction's voice (`instruction-voice`, lessons 64, 76, 77 and 79):** «Instructionがまだ一部はっちゃけた声になっている　Hvað kostar þetta
  か類似の文章» (some instructions still have an over-the-top voice: «Hvað kostar þetta?» or similar sentences). The needs' questions played three times,
  each one short clip (#679) before the taught «Hlustaðu og segðu það.»; the other instruction lines, statements and commands, drew no remark («still
  partly»). The third remark in a row on a question: lesson 78's quiet lesson was not a settlement. The cause is how the realtime voice performs a
  question; #678's options (a retake by ear, or a prompt of its own for question lines) wait for the owner.
- **The long run, #429:** step 22 (#694) did not play: «Nú er komið að þér.» is taught in lesson 92 on the replay, after the phrases already queued. This
  round's step 23 (#696) says the cue's other lead, «Put it together yourself.», «Búðu til setninguna.» ('make the sentence', no listener's
  gender named): taught in lesson 93 on the replay of lesson 79's export, and said 8 times before «Segðu:» in lessons 94–103.
- **The trust check (#631):** the owner's lookup of 2026-12-07 found 4 of step 22's pairs and 5 new pairs in no text: «setninguna saman» (step 23's
  first wording, reworded in #696), three partner lines of smalltalk:8, the level lesson 79's new lines were taught for (reworded in #698, so lesson 88
  still plays it), and «kannt setningarnar», in the known conversation's opening taught since lesson 75, which waits for the owner (#698).
- **`meaning-gloss`:** none, the fifth lesson in a row.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 23 (#696). The voice remark waits for the owner's choice on #678.

### 5.69 Lesson 80: the first lesson built with #696 and #699

Lesson 80 was generated with LLA `0237ca2` (main with #696–#699), the bot at site_update_notifier `74b8ed9`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main (`3a4b2eb`, with #701 since), it is the same lesson: 124 of 124 exercises, 30.3 minutes, the same
transcript but for six pronunciation notes the replay's transcript leaves out. It is the first built with the long run's step 23 (#696) and with a known
conversation opened by «Samtalið aftur.» alone (#699).

| | lesson 80 |
|---|---|
| length | 30.3 min, 124 exercises |
| new items; new components, weighted (target) | 17; 10 (9), «Hér segir maður:» taught among them |
| theme (level) | accident (2), C4; **1 of the 16 new items inside it**: the others were daily life and family lines («Ég les.», «Ég sef illa.», «Ég þvæ þvott.», «nágranni minn», «Ég hlakka til.» …) |
| the last lesson's new items in the review | lesson 79's: **8 of 10 recalled**; «Einmitt.» and «Í alvöru?» (a «sooner» mark) not recalled |
| items reviewed / due | 33 reviewed; 32 of the 55 askable due at the start asked, 23 not fitted (77 due by date) |
| instruction lines in Icelandic | 169 (lesson 79: 135) |
| feedback form: load; friction; note | **right**; «other»; two remarks (below) |
| «sooner» | «nágranni minn» and «Ég þvæ þvott.» (new today), the reason «to remember» |

- **The pace (H9):** lesson 79's new items, at a target of 9 and a «right» rating, were recalled 8 of 10 the next day. The two failures are small talk's
  reactions, «Einmitt.» and «Í alvöru?»: the replay of lesson 80's export names them hard items with no connection to practise them through, each asked
  three times or more, and no level plays them (H5). Lesson 80 was «right» at 9, the fifth «right» in a row, with 17 new items, and left 23 of its 55
  askable due items, the most since lesson 61; on the replay the target falls to 8 for lesson 81. Confirmed recall after a gap: 92% at 3–6 days (60 of
  65), 94% at 7–13 (77 of 82), 90% at 14+ (79 of 88).
- **New material in its scene (H4, H5, #327):** the accident's second level played with 1 of the 16 new items inside it; the others were lines of daily
  life and the family that a daily-life level would hold. On the replay of lesson 80's export the played level holds at most 1 new item in lessons
  81–84 and 5 in lesson 85 (the restaurant and the bus). «Before the trip» item 1's scenes are still the answer.
- **The instruction's voice (`instruction-voice`, lessons 64, 76, 77, 79 and 80):** «Hvað tekur.. / núna kemur.. がはっちゃけボイス，落ち着いて欲しい»
  («Hvað tekur …» and «Nú kemur …» are in the over-the-top voice; please calm it down). «Hvað tekur þetta langan tíma?» played twice and «Nú kemur stutt
  samtal.» three times. The second is a statement, taught in lesson 62 and said in most lessons since: lesson 79's reading, questions only, does not
  hold, and the remark asks for the voice as a whole. #678's options are revised: a calmer prompt for every instruction line (recommended), or a retake
  by ear of each named clip.
- **An English cue heard in the wrong tense (`meaning-gloss`, #704):** «英語のI read が過去形として読み上げられてしまっている» (the English «I read» is read
  aloud as the past tense). «I read.», the meaning of «Ég les.», was said three times as a line alone, and the English voice said it [rɛd]. The text is
  right, the sound is not: #705 sends each line that says «read» in the present to the voice as «reed».
- **The long run, #429:** step 23 (#696) did not play: «Búðu til setninguna.» is taught in lesson 93 on the replay. #699's «Samtalið aftur.» opened
  two known conversations with no remark. This round's step 24 (#703) says what the form work is, «A sentence you know, about someone else.», as
  «Setning sem þú kannt, um einhvern annan.» after «Æfing dagsins:»: taught in lesson 94 on the replay of lesson 80's export, and said once a lesson in
  lessons 95–104.
- **The trust check (#631):** #688 and #689 are done (lessons 78–80 without the remark).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 24 (#703), and the English «read» answered by #705 (#704). The voice remark waits for the owner's choice on #678.

### 5.70 Lesson 81: the first lesson built with #703 and #705

Lesson 81 was generated with LLA `916f5a1` (main with #701–#708), the bot at site_update_notifier `9e28db6`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on main, the same revision, it is the same lesson: 132 of 132 exercises, 30.3 minutes, the same transcript
but for 13 pronunciation notes the replay's transcript leaves out. It is the first built with the long run's step 24 (#703), with the English «read» in
the present sent to the voice as «reed» (#705), with the owner's takes of three instruction lines (#707) and with the bar's levels (#708).

| | lesson 81 |
|---|---|
| length | 30.3 min, 132 exercises |
| new items; new components, weighted (target) | 11; 8 (8), «Notaðu það í setningu.» taught among them |
| theme (level) | bar (1), A5, the first play of #708's scene; **1 of the 10 new items inside it** by the replay's count: the others were hobbies and the day («Ég hlusta á tónlist.», «Ég spila á gítar.», «lestri», «matreiðslu», «Hvað finnst þér skemmtilegt?», «Hvað gerir þú á daginn?» …) |
| the last lesson's new items in the review | lesson 80's: **15 of 17 recalled**; «nágranni minn» hesitated and «Ég þvæ þvott.» not recalled, both lesson 80's «sooner» marks |
| items reviewed / due | 66 reviewed; all 66 askable due at the start asked, none left over (100 due by date) |
| instruction lines in Icelandic | 149 (lesson 80: 169) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «matreiðslu» and «Hvað finnst þér skemmtilegt?» (new today), no reason given |

- **The pace (H9):** lesson 80's new items, at a target of 9 and a «right» rating, were recalled 15 of 17 the next day (88%). The two that were not are
  the two the learner marked «sooner»: «nágranni minn» hesitated and «Ég þvæ þvott.» failed, as in lessons 67, 68 and 71, where the failures held every
  «sooner» mark. «Ég þvæ þvott.» was practised in lesson 81 as its open item (five exercises) and is the one hard item the replay finds with no
  connection to practise it through. Lesson 81 was «right» at a target of 8, the sixth «right» in a row, and asked every one of its 66 askable due items,
  after lesson 80 left 23 of 55; on the replay the target rises to 9 for lesson 82. Confirmed recall after a gap: 92% at 3–6 days (60 of 65), 94% at 7–13
  (77 of 82), 90% at 14+ (79 of 88).
- **New material in its scene (H4, H5, #327):** the bar's first level played with 1 of the 10 new items inside it; the others were hobbies and the day
  that small talk would hold. On the replay of lesson 81's export the played level holds none in lessons 82–84 and 86 and 5 in lesson 85 (the
  restaurant's third level). «Before the trip» item 1's scenes are still the answer.
- **The instruction's voice (`instruction-voice`, #678):** no remark. «Hvað tekur þetta langan tíma?» and «Nú kemur stutt samtal.», named after lesson
  80, each played once in the owner's take (#707). One quiet lesson is a lead, not a settlement: the row waits for two more.
- **An English cue heard in another tense (#704):** «I read.» did not play; #705 is not heard yet.
- **The long run, #429:** step 24 (#703) did not play: «Setning sem þú kannt, um einhvern annan.» is taught in lesson 94 on the replay. Lesson 81 taught
  «Notaðu það í setningu.» (step 14) and said 149 instructor lines in Icelandic. The speaker's form a cue names, «As a man:» / «As a woman:», is the
  most frequent English cue lead left on the replay: 17 times as a line of its own before «Segðu:» or «Kláraðu setninguna:» in lessons 95–104, once
  more opening «Put it together yourself.», and 33 times in front of a situation or «How do you say:», which keep their English. This round's step 25
  (#710) says it «Sem karlmaður:» / «Sem kona:» once taught: taught in lessons 95 and 96 on the replay, and said 27 times in lessons 95–104 in place of
  the English.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 25 (#710). No remark to answer.

---

### 5.71 Lesson 82: the first lesson built with #710 and #712

Lesson 82 was generated with LLA `a25ef74` (main with #709–#713), the bot at site_update_notifier `425ae5f`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision, it is the same lesson: 126 of 126 exercises, 29.9 minutes. On main (`679836c`, with
#714–#728) it is 123 exercises, 29.9 minutes: the scenes written since (#714–#724), the second new level in place of a level heard again (#726) and
the cut-out's last line (#725) change it. It is the first built with the long run's step 25 (#710), with #712 (a substitution family whose fillers
never say the pattern's sentence) and with the pool's levels (#709).

| | lesson 82 |
|---|---|
| length | 29.9 min, 126 exercises |
| new items; new components, weighted (target) | 15; 8.5 (8), «Nú kemur hluti af samtali.» taught among them |
| theme (level) | pool (1), A6, the first play of #709's scene; **none of the 11 new items inside it**: likes and hobbies («ferðalögum», «kvikmyndum», «Ég syng.», «Þetta er skemmtilegt.», «Mér er alveg sama.»), the book flood («Ég keypti {count} bækur.»), «eldhúsið» |
| the last lesson's new items in the review | lesson 81's: **7 of 11 recalled**, «Sofðu vel.» hesitated; «Ég hringi í mömmu.», «matreiðslu» and «Hvað finnst þér skemmtilegt?» not recalled, the last two lesson 81's «sooner» marks |
| items reviewed / due | 43 reviewed; 14 of the 54 askable due at the start not fitted (80 due by date) |
| instruction lines in Icelandic | 172 (lesson 81: 149) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «ferðalögum» and «kvikmyndum» (new today), «matreiðslu» (the second lesson in a row) and «hjúkrunarfræðingur» (lesson 44), the reason «to remember» |

- **The pace (H9):** lesson 81's new items, at a target of 8 and a «right» rating, were recalled 7 of 11 the next day (64%; 8 of 11 with the hesitation).
  Both of lesson 81's «sooner» marks are among the three failures, as in lessons 67, 68, 71 and 80. By the owner's decision on #579 (2026-11-30) the
  next-day rate is the relearning cost and the learner's mark keeps a hard item coming: «matreiðslu» is marked a second lesson in a row, which is that
  rule working. Confirmed recall after a gap holds: 91% at 3–6 days (61 of 67), 94% at 7–13 (78 of 83), 90% at 14+ (80 of 89), above #579's 85%.
  Lesson 82 was «right» at a target of 8, the seventh «right» in a row; it left 14 of its 54 askable due items, after lesson 81 asked all 66.
- **New material in its scene (H4, H5, #327):** the pool's first level played with none of the 11 new items inside it; they were likes, hobbies and
  the home, which the likes and daily levels written since (#724) and the family's (#719, #721) hold. On the replay of the export on main the played
  level holds none in lessons 82–86 and 6 in lesson 87, and a second new level plays in 82–86 (#726): family 1, holidays 1, pool 2, restaurant 2,
  holidays 2.
- **The instruction's voice (`instruction-voice`, #678):** no remark. Lesson 82 played the owner's takes (#707) of «Nú kemur stutt samtal.» and «Hvað
  tekur þetta langan tíma?» three times each and «Hvað kostar þetta?» once: the second quiet feedback of three.
- **An English cue heard in another tense (#704):** «I read.» did not play; #705 is not heard yet.
- **#712:** no row of the replay moves with it on this export; its case, a substitution family asked again and again, did not come up.
- **The long run, #429:** step 25 (#710) did not play: «Sem karlmaður:» and «Sem kona:» are taught in lessons 95 and 96 on the replay. Lesson 82
  taught «Nú kemur hluti af samtali.» (step 16) and said 172 instructor lines in Icelandic. On the replay of its export every lesson plays a number
  choice and most an authored contrast, each opened by a fixed English line: «One number, different forms: it follows the word it counts.» 30 times
  in lessons 82–111 and «One noun, two forms.» 19 times. This round's step 26 (#730) says them «Ein tala, ólíkar myndir: hún fer eftir orðinu
  sem hún telur.» and «Eitt nafnorð, tvær myndir.» once taught: taught in lessons 97 and 98 on the replay, and opening 27 blocks in lessons 97–111 in
  place of the English (the English after them in their first two lessons).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 26 (#730). No remark to answer: the «sooner» marks are the owner's rule on #579 at work.

---

### 5.72 Lesson 83: the first lesson built with #725, #726, #730, #732 and #733

Lesson 83 was generated with LLA `4e9c48e` (main with #722–#738), the bot at site_update_notifier `e715a22`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision, which is main, it is the same lesson: 129 of 129 exercises, 30.4 minutes. It is the
first built with the second new level (#726), the cut-out's last line (#725), the long run's step 26 (#730), the look-alike's word-for-word words
(#732), the fresh arc before substitution drills (#733) and the spoken filler without its bracket (#722): six behaviour PRs, merged under «Before
the trip» (owner, 2026-12-04), against §9's two a round. The #281 refactoring steps (#728, #729, #734–#738) leave the lessons as they were.

| | lesson 83 |
|---|---|
| length | 30.4 min, 129 exercises |
| new items; new components, weighted (target) | 9; 8 (7), «Nóg af þessu samtali.» taught among them |
| theme (level) | family (1), B3, and the farewell's first level as the second new level (#726); **none of the 9 new items inside either**: hobbies («ljósmyndun», «tölvuleikjum», «bókum») and the home («stofan», «baðherbergið», «íbúð», «Ég leigi íbúð.», «hús») |
| the last lesson's new items in the review | lesson 82's: **9 of 12 recalled**, «Ég keypti {count} bækur.» hesitated; «ferðalögum» and «kvikmyndum», both lesson 82's «sooner» marks, not recalled |
| items reviewed / due | 5 of the 55 askable due at the start not fitted |
| instruction lines in Icelandic | 158 (lesson 82: 172) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «ferðalögum» and «kvikmyndum» (the second lesson in a row), «ljósmyndun» (new today) and «Flugið er seinkað.» (lesson 58), the reason «to remember» |

- **The pace (H9):** lesson 82's new items, at a target of 8 and a «right» rating, were recalled 9 of 12 the next day (75%; 9.5 with the hesitation).
  Its two failures are its two «sooner» marks, as in lessons 67, 68, 71, 80 and 81; the learner marked both again after lesson 83, the owner's rule on
  #579 keeping them coming. Lesson 81's «matreiðslu» and «Hvað finnst þér skemmtilegt?» failed again at their second ask (the day after), and
  «Ég hringi í mömmu.» was recalled at its second. Confirmed recall after a gap is unchanged: 91% at 3–6 days (61 of 67), 94% at 7–13 (78 of 83), 90%
  at 14+ (80 of 89), above #579's 85%. Lesson 83 was «right» at a target of 7, the eighth «right» in a row, and left 5 of its 55 askable due items
  (lesson 82: 14 of 54).
- **New material in its scene (H4, H5, #327):** the family's first level and the farewell's first played, the second as #726's second new level, and
  neither held any of the 9 new items: hobbies and the home again. «Now» item 2 asked whether the second level would hold the day's new items: in lesson
  83 it did not. On the replay of the export the played level holds the day's new items in lessons 86 (5 of 9) and 89 (3 of 15) only of 83–92; the
  second new level plays in 83–85 (farewell 1, bar 2, family 2). The home and hobby lines lessons 82 and 83 taught have no level yet.
- **The instruction's voice (`instruction-voice`, #678):** no remark. Lesson 83 played the owner's takes (#707) of «Nú kemur stutt samtal.» twice,
  «Hvað tekur þetta langan tíma?» and «Hvað kostar þetta?» once each: the third quiet feedback of three, so #707 is done.
- **#732:** «Word order: Forgive-you.» was said once after a cue in the lesson and twice in the written review, with no remark.
- **#725, #733, #722:** two parts of a conversation closed with «Nóg af þessu samtali.», neither on a partner's bare question. #733's and #722's cases
  did not come up in a row the replay reads.
- **The long run, #429:** step 26 (#730) did not play: its phrases are taught in lessons 97 and 98 on the replay. Lesson 83 taught «Nóg af þessu
  samtali.» (step 16) and said 158 instructor lines in Icelandic. On the replay of its export the subject choice's own lines are the most frequent
  fixed English lines of the form work left: «The verb is «…».» 53 times and «One verb, other subjects: …» 30 times in lessons 83–112. This round's
  step 27 (#740) says them «Sögnin er:» and the form, and «Ein sögn, aðrir gerendur: hún fer eftir því hver gerir.», once taught: taught in lessons
  99 and 100 on the replay, lessons 83–98 byte-identical to main, and in lessons 101–112 every opening (12) and every verb line (21) in Icelandic.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 27 (#740). No remark to answer: the «sooner» marks are the owner's rule on #579 at work.

### 5.73 Lesson 84: the first lesson built with #740

Lesson 84 was generated with LLA `8b36368` (main with #739–#741), the bot at site_update_notifier `b307bd5`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision with a stand-in trip profile in the scenario order the lesson used, it is the same
lesson: 114 of 114 exercises, 29.8 minutes, the same transcript but for the pronunciation notes the replay's transcript leaves out. On main
(`c22542b`, with #742–#746: a #281 step and trust data) it is the same lesson. It is the first built with the long run's step 27 (#740), which did
not play: its two phrases are taught in lessons 99 and 100 on the replay.

| | lesson 84 |
|---|---|
| length | 29.8 min, 114 exercises |
| new items; new components, weighted (target) | 8; 7 (7), «Svaraðu núna.» taught among them |
| theme (level) | holidays (1), C2, and the pool's second level as the second new level (#726); **none of the 7 new items inside either**: hobbies («gönguferðum», «dansi») and the home («svefnherbergið», «ísskápurinn», «rúm», «borð», «Hvað er leigan há?») |
| the last lesson's new items in the review | lesson 83's: **8 of 10 recalled** (the instruction included), «bókum» hesitated; «ljósmyndun», lesson 83's «sooner» mark, not recalled |
| items reviewed / due | 1 of the 44 askable due at the start not fitted (80 due by date) |
| instruction lines in Icelandic | 157 (lesson 83: 158) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «alltaf» (lesson 44), the reason «to remember» |

- **The pace (H9):** lesson 83's new items, at a target of 7 and a «right» rating, were recalled 8 of 10 the next day (80%; 8.5 with the hesitation).
  Its one failure is its «sooner» mark, as in lessons 67, 68, 71 and 80–82. Lessons 81's and 82's marked items («matreiðslu», «Hvað finnst þér
  skemmtilegt?», «ferðalögum», «kvikmyndum») were each recalled at their latest ask, and none was marked again: the owner's rule on #579 (the mark
  keeps a hard item coming) at work. «matreiðslu» has not yet met a gap of a week or more, #579's reopening condition. The one mark is «alltaf»,
  an item of lesson 44 recalled at a gap of 24 days and said in lesson 84 inside «Ég fer alltaf í sund.». Confirmed recall after a gap is unchanged:
  91% at 3–6 days (61 of 67), 94% at 7–13 (78 of 83), 90% at 14+ (81 of 90), above #579's 85%. Lesson 84 was «right» at a target of 7, the ninth
  «right» in a row, and asked 43 of its 44 askable due items.
- **New material in its scene (H4, H5, #327):** the holidays' first level and the pool's second played, and neither held any of the 7 new items:
  hobbies and the home, the third lesson in a row («Now» item 1). On the replay of the export on main the played level holds the day's new items in
  lessons 86 (3 of 9), 88 (3 of 22), 90 (1 of 20) and 93 (2 of 10) only of 84–98. With levels that hold lessons 82–84's home and hobby lines (likes
  6–7, visit 4–5, #748, data), the rebuilt lesson 84 plays visit 4 with 4 of its 7 new items inside it: the level that holds the day's
  material is the one a lesson plays, once it exists. It does not carry forward: lessons 85–98 hold 2 (main: 9), since the material they bring (the
  home's rest, food and cooking, question words) has no level, and the levels' order shifts.
- **The bot's candidates:** it showed «Svaraðu núna.» (last heard at 31 seconds of the lesson) and «svefnherbergið» (no recall after minute 18);
  the learner confirmed neither.
- **The instruction's voice (`instruction-voice`, #678):** no remark. #707's takes played nine times; its row is done.
- **#732:** «Word order: Me seem it sad.» was said once after a cue, with no remark. **#726:** its second new level held none of the day's items again.
- **An English cue heard in another tense (#704):** «I read.» did not play; #705 is not heard yet.
- **The long run, #429:** step 27 (#740) did not play. Lesson 84 taught «Svaraðu núna.» (step 17) and said 157 instructor lines in Icelandic. On
  the replay of its export the lines that open on «With «…»» in the number and subject choices are the most frequent English lines with a slot left:
  141 in lessons 84–113. This round's step 28 (#747) says their lead «Með orðinu:» and the word (then the form the line names) once taught: taught in
  lesson 101 on the replay, lessons 84–99 byte-identical to main, and in lessons 103–113 41 of the 52 «With» lines in Icelandic; the other 11, a form
  that changes («With «miða», «þrír» becomes «þrjá».»), stay in English. The same PR makes a taught instruction's «It means: …» leave out the slot
  the lessons fill: on the replay, lesson 100 taught «Sögnin er:» as «It means: The verb is «{form}».».
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 28 (#747), and the home and hobby levels (#748, data). No remark to answer.

---

### 5.74 Lesson 85: the first lesson built with #747

Lesson 85 was generated with LLA `7d16ae2` (main with #747–#750), the bot at site_update_notifier `cf432fb`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision with a stand-in trip profile, it is the same lesson: 120 of 120 exercises, 29.8
minutes, the same transcript but for the pronunciation notes the replay's transcript leaves out. It is the first built with the long run's step 28
(#747), which did not play: «Með orðinu:» is taught in lesson 101 on the replay. #748's visit 4 played once, as a conversation that holds lesson
84's open item «Hvað er leigan há?».

| | lesson 85 |
|---|---|
| length | 29.8 min, 120 exercises |
| new items; new components, weighted (target) | 9; 7 (7), «Að lokum: nýtt efni dagsins.» taught among them |
| theme (level) | bar (2), A5, and the family's second level as the second new level (#726); **none of the 8 new items inside either**: hobbies («skíðum», «prjóni») and the home («þvottavélin», «ljósrofinn», «stóll», «hurð», «loka hurðinni», «Má ég loka hurðinni?») |
| the last lesson's new items in the review | lesson 84's: **7 of 8 recalled** (the instruction included); «Hvað er leigan há?» not recalled, practised in lesson 85 as its open item |
| items reviewed / due | all 50 askable due at the start fitted (81 due by date) |
| instruction lines in Icelandic | 161 (lesson 84: 157) |
| feedback form: load; friction; note | **right**; «other»; three remarks (below) |
| «sooner» | «prjóni» (new that day), «trefil» and «buxur» (lesson 53, due that day at a gap of 19 days), «Ég fer á fætur.» and «ruslið» (lesson 73, due that day at 7 days); the reason «to remember» |

- **The remarks** (the note, in Japanese):
  - **«To finish: today's new material» sounds unnatural read aloud** (`note-by-ear`, precision). The closing's announcement «Að lokum: nýtt efni
    dagsins.» (#429 step 18) was taught that day, as «It means: To finish: today's new material.». The cause is shared: the long run's instructions
    are written as headings, a label and a colon («Markmið dagsins:», «Æfing dagsins:», «Sögnin er:», «Með orðinu:»), and a heading read aloud is
    not speech. Rewording an instruction already taught costs the learner a second learning, so the choice is the owner's (#429); this round's step 29
    says its change as a sentence («þrír breytist í þrjá»).
  - **Liking to close the door, or not bothering to, is odd** (`scene-plausibility`, precision): «Mér finnst ekki gaman að loka hurðinni.», «Mér finnst
    leiðinlegt að loka hurðinni.» and «Ég nenni ekki að loka hurðinni.». The day's «loka hurðinni» went through every pattern with an infinitive's
    place; the fills tagged after «Mér finnst gaman að …» was judged, and every fill of «Mér finnst leiðinlegt að …», had no verdict (G6: 47 pattern
    sentences with none in lesson 85), and the scene line «Ég nenni ekki að …» had for it did not make it believable. A moment's errand is not
    something one likes, finds boring or can't be bothered with (#753, data).
  - **«gaman» against «skemmtilegt» is unclear** (`form-why`, twenty): the lesson said «Ég hef gaman af …» eleven times, «Mér finnst gaman að …» and
    «Gaman að heyra.», and the partner's «Hvað finnst þér skemmtilegt?» was answered «Ég hef gaman af fótbolta.»; nothing says that «gaman» comes
    in set frames and «skemmtilegt» says what a thing is like. #751.
- **The pace (H9):** lesson 84's new items, at a target of 7 and a «right» rating, were recalled 7 of 8 the next day (88%). Its one failure, «Hvað er
  leigan há?», is not among the «sooner» marks: for the first time since lesson 80 the failure and the mark differ. The five marks are items due that
  day and asked in lesson 85, each recalled at its latest review: the learner asks to keep what is slipping coming, as #579 decided. «matreiðslu»
  was recalled on its next ask, still at a gap of a day. Confirmed recall after a gap: 91% at 3–6 days (61 of 67), 94% at 7–13 (81 of 86), 91% at 14+
  (87 of 96), above #579's 85%. Lesson 85 was «right» at a target of 7, the tenth «right» in a row, and fitted all 50 askable due items.
- **New material in its scene (H4, H5, #327):** none of the 8 new items was in either played level, the fourth lesson in a row. On the replay of the
  export, lessons 85–98 hold the day's new items in the played level in lessons 86 (3 of 9) and 91 (1 of 17) only; **from lesson 100 no new level is
  left**: the second new level stops, and the theme turns between café 5, bar 3 and supermarket 3. The lines lessons 85–88 bring with no level
  (the home's rest, food and cooking, the book flood) are «Before the trip» item 1's next batch.
- **The bot's candidate:** «Að lokum: nýtt efni dagsins.», last heard at 40 seconds; not confirmed.
- **#705:** «Ég les.» played once, cued «Say you read.», which #705's respelling does not cover (the cue is not «I read.» alone); no remark.
- **The long run, #429:** step 28 (#747) did not play. Lesson 85 said 161 instructor lines in Icelandic. On the replay of its export, the number
  choice's changed form («With «miða», «þrír» becomes «þrjá».») is the most frequent English line with a slot left: 48 in lessons 85–114. This round's
  step 29 (#752) says it «Með orðinu:» «miða», then «þrír» «breytist í» «þrjá» once taught: taught in lesson 102 on the replay, lessons 85–101
  byte-identical to main, and the 11 changed forms of lessons 104–114 said in Icelandic. Next (step 30): the noun choice's «Here it is «…».», 20 times
  in lessons 85–114.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 29 (#752), and the scene check's verdicts for liking, boredom and «can't be bothered» (#753, data), the
answer to the remark on the door.

---

### 5.75 Lesson 86: the first lesson built with #752 and #756

Lesson 86 was generated with LLA `fcbea0e` (main with #752–#757), the bot at site_update_notifier `669c3fd`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision with a stand-in trip profile, it is the same lesson: 126 of 126 exercises, 31.1
minutes. It is the first built with the long run's step 29 (#752), which did not play («breytist í» is taught in lesson 103 on the replay), and
with #756, the closing's announcement as a sentence, taught at its start. It is also the first with #753's verdicts, #755's aside and #757's levels.

| | lesson 86 |
|---|---|
| length | 31.1 min, 126 exercises |
| new items; new components, weighted (target) | 8; 7 (7), «Að lokum förum við yfir nýja efnið.» taught among them |
| theme (level) | supermarket (4), A3, a #757 level, with **2 of the 8 new items inside it** («banana» said as a turn of the exchange), and the restaurant's second level as the second new level (#726), with none |
| the last lesson's new items in the review | lesson 85's: **7 of 9 recalled** (the instruction included); «prjóni» and «loka hurðinni» not recalled, both practised in lesson 86 as open items |
| items reviewed / due | all 53 askable due at the start fitted (84 due by date) |
| instruction lines in Icelandic | 150 (lesson 85: 161) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | «prjóni» (lesson 85, the second time in a row), «skýjað» (lesson 48, due that day at 24 days) and «Sofðu vel.» (lesson 81, hesitated at its last review, due that day); the reason «to remember» |

- **Lesson 85's remarks, heard again:** no remark on any. «Að lokum förum við yfir nýja efnið.» (#756) was taught at the start and said before the
  closing review; #755's aside on «gaman» and «skemmtilegt» played at minute 1, with «Hvað finnst þér skemmtilegt?» and «Ég hef gaman af …» around it;
  «loka hurðinni» was said four times, each with «vil», «verð að» or «Viltu», none with liking, boredom or «nenni» (#753). One quiet feedback of three each.
- **A question to the bot:** a grammar question on «Heita vatnið er næstum ókeypis.» (why «heita», and the form of «næstum»), through the bot's
  support request, not the note. The item's aside explains «heita»; «næstum» has none. It is not a remark on the lesson.
- **The pace (H9):** lesson 85's new items, at a target of 7 and a «right» rating, were recalled 7 of 9 the next day (78%). One failure, «prjóni», is a
  «sooner» mark again, as in lessons 67, 68, 71 and 80–83; the other, «loka hurðinni», the phrase lesson 85's remark found in odd sentences, was not
  marked. The two other marks are items due that day, as in lesson 85: the mark keeps what is slipping coming (#579). Confirmed recall after a gap:
  90% at 3–6 days (62 of 69), 94% at 7–13 (82 of 87), 90% at 14+ (92 of 102), above #579's 85%. Lesson 86 was «right» at a target of 7, the
  eleventh «right» in a row, and fitted all 53 askable due items.
- **New material in its scene (H4, H5, #327):** the played level held more than one of the day's new items for the first time since lesson 76:
  #757's supermarket 4, 2 of 8, «banana» said as a turn. The rest («Ég er heima.», «Ég þarf að þrífa.», «Heita vatnið er næstum ókeypis.») are the home's lines, which visit 6
  plays later. On the replay of the export the played level holds the day's new items in lessons 86 (2 of 8), 88 (7 of 19), 90 (2 of 12), 91 (1 of 19),
  93 (1 of 14) and 104 (1 of 9) of 86–115; **from lesson 104 no new level is left**, and from lesson 111 the course brings 0–3 new items a lesson: the
  trip's material and the course's order end there on this path.
- **The bot's candidates:** «Að lokum förum við yfir nýja efnið.» (heard last at 48 seconds) and «Ég er heima.» (no late recall); neither confirmed.
- **The long run, #429:** step 29 (#752) did not play. Lesson 86 said 150 instructor lines in Icelandic. On the replay of its export, with step 29
  taught in lesson 103, the noun choice's «Here it is «…».» is the most frequent English line with a slot left: 18 times in lessons 86–115. This round's
  step 30 (#758) says it «Hér er það» and the form once taught: taught in lesson 104 on the replay, lessons 86–103 byte-identical to main, and the 8
  lines of lessons 110–113 in Icelandic.
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 30 (#758). No remark to answer.

---

### 5.76 Lesson 87: the first lesson built with #758

Lesson 87 was generated with LLA `3e6ce73` (main with #758–#766), the bot at site_update_notifier `dfbb8dc`, `--instructions gradual` and
`--background ja`. Rebuilt from its export on that revision with a stand-in trip profile in the scenario order the lesson used, it is the same
lesson: 110 of 110 exercises, 30.0 minutes, the same transcript but for the pronunciation notes the replay's transcript leaves out; on main
(`3fe1c52`, with #767 and #768: scene levels and trust data) it is the same lesson. It is the first built with the long run's step 30 (#758),
which did not play («Hér er það» is taught in lesson 104 on the replay of lesson 86's export), and the first with #762–#766's levels.

| | lesson 87 |
|---|---|
| length | 30.0 min, 110 exercises |
| new items; new components, weighted (target) | 12; 8 (8), «Markmið dagsins:» taught among them |
| theme (level) | museum (3), B1, with **5 of its 10 new items inside it** («Er leiðsögn á ensku?» and «Hvar er fatahengið?» said as turns), and the farewell's second level as the second new level (#726), with none |
| the last lesson's new items in the review | lesson 86's: **8 of 8 recalled** (the instruction included) |
| items reviewed / due | all 36 askable due at the start fitted (72 due by date) |
| instruction lines in Icelandic | 170 (lesson 86: 150) |
| feedback form: load; friction; note | **right**; «other»; two remarks |
| «sooner» | «Er leiðsögn á ensku?» and «Hvar er fatahengið?» (both lesson 87's own) and «Uppáhaldsmaturinn minn er fiskur.» (lesson 72's, asked in the lesson as a situation); the reason «to remember» |

- **A heading read aloud, again (`note-by-ear`, precision):** «Markmið dagsins: のようなコロンは喋る教材内に混ざっているのは変、書き言葉でしょ». Lesson 87
  taught the goal's lead, «Markmið dagsins:» (step 18), as its new instruction and had the learner say it. It is the second taught heading remarked,
  after lesson 85's closing announcement, which #756 made a sentence and lesson 86 taught again with no remark. #429's rule, merged with #756:
  another heading is reworded once it draws a remark, as a long-run step. This round's step 31 (#770) makes the goal's lead a sentence,
  «Þetta lærum við í dag.», taught once again in the long run's slot; «Æfing dagsins:» and the other headings wait for a remark of their own.
- **The same exercise twice in the review (`review-repeats`, mechanism):** «振り返りに同じ練習問題が二つあった気がする». The owner placed it (on #771):
  it is on the written review in the bot's text session before lesson 87 was generated, not on the lesson, which had no remarkable issue. The
  review lesson 86 handed over (74 questions) has no question, answer or item twice, so the repeat came from what the bot's session added or asked
  again; the cause is open on #769. Read first as the lesson's closing, it found a mechanism of its own: lesson 87's last exercise and its closing's
  first both asked «Hvað er þetta gamalt?», 20 seconds apart, and on the replay the item asked just before the closing is among the closing's
  first two questions in 6 of lessons 87–116. #771 orders the closing so an item asked in the minute before it waits; it answers no remark.
- **The pace (H9):** lesson 86's new items, at a target of 7 and a «right» rating, were recalled 8 of 8 the next day. Two of lesson 87's three
  «sooner» marks are its own new items, marked the day they were taught; the third, lesson 72's, was recalled at its last review. Confirmed recall
  after a gap: 90% at 3–6 days (65 of 72), 94% at 7–13 (82 of 87), 90% at 14+ (94 of 104), above #579's 85%. Lesson 87 was «right» at a target of
  8, the twelfth «right» in a row, and fitted all 36 askable due items.
- **New material in its scene (H4, H5, #327):** museum 3 held 5 of the day's 10 new items, the most since lesson 69. With #762–#767's levels, on the
  replay of the export the played level holds the day's new items in 10 of lessons 87–116 (87–90, 92, 93, 96 and 109–111); lessons 97–108 play
  levels that hold none of theirs, **new levels run out after lesson 110**, and from lesson 115 the course brings 2–3 new items a lesson (#759).
- **The bot's candidates:** «Markmið dagsins:» (heard last at 35 seconds) and «Hvar er safnbúðin?» (no late recall); neither confirmed.
- **The long run, #429:** step 30 (#758) did not play. Lesson 87 said 170 instructor lines in Icelandic. The fixed English line step 31 was to take,
  «Now another situation.», comes 13 times in lessons 87–116 on this replay (22 on lesson 86's): the remarked heading comes first (#770).
- **The other learner:** no new export since lesson 32 (2026-11-14).

**This round:** the long run's step 31 (#770), the goal's lead as a sentence, which answers the heading remark; and #771, the closing's
order, a mechanism the replay found (#769). The written review's repeat waits for its cause.

---

### 5.77 Lesson 88: built with no new behaviour PR

Lesson 88 was generated with LLA `3fe1c52`, the bot at site_update_notifier `e67d86a`, `--instructions gradual` and `--background ja`. This is the
revision lesson 87's rebuild used: main with #767 and #768, two data PRs. **The bot's submodule was not updated to `821e79b`**, so lesson 88 was built
without the previous round's #770 (step 31) and #771. The bot's update with them and #774 is site_update_notifier#292 (Renovate's #291, now at the same
revision, is redundant). Lesson 88 is the first built with no behaviour PR since lesson 87.

**The rebuild.** On `3fe1c52`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 115 of 115
exercises and 31.4 minutes, with the same transcript except for the pronunciation notes the replay leaves out. On main (`0f1bd39`) it is 115
exercises and 31.1 minutes: «Þetta lærum við í dag.» is taught in place of «Hann svarar:».

| | lesson 88 |
|---|---|
| length | 31.4 min, 115 exercises |
| new items; new components, weighted (target) | 9; 7 (7: the target fell from 8), «Hann svarar:» taught among them |
| theme (level) | clothes (4), with **4 of its 9 new items inside it** («Er þetta á útsölu?» and «Nei takk, ég er með poka.» said as turns), and the holidays' second level as the second new level |
| the last lesson's new items in the review | lesson 87's: **4 of 10 asked recalled**, 1 hesitated, 5 not recalled; 2 not asked |
| items reviewed / due | 33 of the 48 askable due at the start fitted (79 due by date); 15 did not fit, the home and hotel lines among them |
| instruction lines in Icelandic | 164 (lesson 87: 170) |
| feedback form: load; friction; note | **right**; «other»; one remark |
| «sooner» | «Hvar eru skáparnir?» (lesson 88's own) and «ferðalögum» (lesson 82's, recalled at its last review); the reason «to remember» |

- **The same pick-out every three to four lessons (`one-version`, twenty):** «アークレイリとレイキャビクの2択問題を何十回も聞いていてさすがに飽きる».
  - **What it is.** Small talk 1's place turn: «Ég er frá Akureyri, en ég bý í Reykjavík.» and its listening line, the same two towns swapped. Its four questions have two answers.
  - **How often.** The line played in 36 of the exported lessons from 13 to 88, and every three to four lessons from 62 (62, 66, 69, 73, 76, 80, 84, 88).
  - **The cause (#775).** A pick-out turn rests three lessons. Among the rested turns the least tired comes first, and tiredness counted only number words. A turn with no number was never tired, so it came back the lesson its rest ended. On the replay of this export, 160 pick-outs in lessons 88–117 come from 36 turns: `smalltalk:1:4` is asked in 8 of them, every fourth lesson, and town 6's first turn the same.
  - **The answer (#776).** A turn is also tired by the lessons it lacks of three rests. It brings the most-asked turn to 6 and the median gap to 7 lessons. Number words repeated within a lesson's pick-outs fall from 5 to 2; across lessons they rise from 46 to 61.
  - **The family.** The fourth remark of `one-version` on pick-outs, after lessons 37 (#417), 49 and 52 (#515, #516). The towns' values are data, and wait for an item for another town.
- **The pace (H9).** Lesson 87's new items, 12 at a target of 8 with museum 3's lines, were recalled 4 of 10 the next day: the lowest since lesson 58's 2 of 12 (§5.49).
  - **What failed.** The museum's «fatahengið», «safnbúðin», «áhugavert» and «Er leiðsögn á ensku?», and «Ég gleymdi handklæðinu.». Both of lesson 87's own «sooner» marks («Er leiðsögn á ensku?», «Hvar er fatahengið?») are among them, so the learner knew which were weak.
  - **The rule held.** The target fell to 7 for lesson 88, and lesson 88 was «right», the thirteenth «right» in a row.
  - **Recall after a gap** stays above #579's 85%: 91% at 3–6 days (67 of 74), 94% at 7–13 (83 of 88), 90% at 14+ (97 of 108).
  - **Next.** Whether lesson 87's failures are recalled at their next ask, which lesson 88's review answers, as lessons 58–60's were.
- **New material in its scene (H4, H5, #327).** Clothes 4 held 4 of the day's 9 new items. On the replay of this export the played level holds the day's new items in 10 of lessons 88–117: 88–94, 100, 101 and 113. **New levels run out after lesson 112** (#759).
- **The bot's candidates.** «Hann svarar:» (heard last at 36 seconds) and «Hvað kostar að leigja handklæði?» (no late recall); neither confirmed.
- **The long run, #429.** Step 31 (#770) did not play, because the bot's LLA is not updated (above). The fixed English line step 32 was to take, «Now another situation.», comes 6 times in lessons 88–117 on this replay (13 on lesson 87's). Its step (#777) makes it «Nú kemur annað.» («Now another one.»): every word of it is in «Nú kemur annað stutt samtal.», and both its word pairs are found in Icelandic texts. On the replay it is taught in lesson 106, after the 17 instructions queued before it. The heading «You know this:» comes 20 times and is the next candidate.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 32 (#777), and #776, the pick-out turn's rest, which answers the remark. Both should reach lesson 90 at the
earliest: if site_update_notifier#292 merges first, lesson 89 is the first built with #770 and #771.

---

### 5.78 Lesson 89: built with no new behaviour PR, again

Lesson 89 was generated with LLA `3fe1c52`, the bot at site_update_notifier `e67d86a`, `--instructions gradual` and `--background ja`: the revision
lesson 88 used. The bot's update (site_update_notifier#292) is still open, so lesson 89 is the second lesson built without #770 and #771.

**The rebuild.** On `3fe1c52`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 115 of 115 exercises and
30.8 minutes, with the same transcript except for the pronunciation notes the replay leaves out. On main (`0f1bd39`) it is 114 exercises and 30.7
minutes: «Þetta lærum við í dag.» is taught in place of «Hún svarar:».

| | lesson 89 |
|---|---|
| length | 30.8 min, 115 exercises |
| new items; new components, weighted (target) | 8; 6 (6: the target fell from 7), «Hún svarar:» taught among them |
| theme (level) | café (6), with **5 of its 8 new items inside it** («Má ég fá ábót?», «Hvenær lokið þið?» and «Er klósett hérna?» said as turns), and the pool's third level as the second new level |
| the last lesson's new items in the review | lesson 88's: **8 of 9 recalled**; «Er stopp á leiðinni?» not recalled |
| lesson 87's failures at their next ask | 1 of 5 recalled («safnbúðin»), 3 hesitated, «Ég gleymdi handklæðinu.» not recalled again |
| items reviewed / due | all 41 askable due at the start fitted (80 due by date) |
| instruction lines in Icelandic | 157 (lesson 88: 164) |
| feedback form: load; friction; note | **right**; none; none |
| «sooner» | «Hvar get ég keypt frímerki?» (lesson 89's own), «Ég gleymdi handklæðinu.» (lesson 87's, not recalled at its last two asks) and «ágætlega» (lesson 64's, recalled at its last review); the reasons «to remember» and «hard to hear» |

- **No remark.** The fourteenth «right» in a row, and a settled lesson.
- **The pace (H9).** Lesson 88's new items, at a target of 7, were recalled 8 of 9 the next day, back from lesson 87's 4 of 10. The three-lesson
  window still holds lesson 87, so the target fell to 6 for lesson 89, and lesson 89 fitted every askable due item.
  - **Lesson 87's failures.** At their next ask (the review before lesson 89) one was recalled and three hesitated; «Ég gleymdi handklæðinu.» failed
    a second time and is the learner's «sooner» mark. Lesson 88's prediction, that they are recalled at their next ask as lessons 58–60's were, holds
    only in part: the museum's lines are reached, not yet held.
  - **Recall after a gap** stays above #579's 85%: 91% at 3–6 days (68 of 75), 94% at 7–13 (83 of 88), 90% at 14+ (97 of 108).
  - **Next.** «Ég gleymdi handklæðinu.» at its third ask, and «prjóni» and «matreiðslu» at their next gap of a week or more.
- **New material in its scene (H4, H5, #327).** Café 6 held 5 of the day's 8 new items, the most since lesson 87. On the replay of this export, on
  main, the played level holds the day's new items in 8 of lessons 89–118 (89–92, 94, 99, 103, 111). **New levels run out after lesson 110**, and from
  lesson 116 the course brings 2–4 new items a lesson (#759).
- **The bot's candidates.** «Hún svarar:» (heard last at 32 seconds) and «Er pósthúsið opið í dag?» (no late recall); neither confirmed.
- **The long run, #429.** Step 31 (#770) has not played: the bot's LLA is not updated. On the replay of this export on main, «Now another situation.»,
  which step 32 (#777) says in Icelandic once taught, comes 10 times in lessons 89–118; «You know this:», step 33's candidate, comes 23 times.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** no new behaviour PR: lesson 88's round's #776 and #777 are open, and neither has played. The round's long-run step stays step 32
(#777). If site_update_notifier#292 merges before lesson 90, lesson 90 is the first built with #770 and #771.

---

### 5.79 Lesson 90: the first lesson built with #770, #771, #776, #777 and #782

Lesson 90 was generated with LLA `d864dec` (main with #770–#783), the bot at site_update_notifier `c776cd7`, `--instructions gradual` and
`--background ja`. The bot's update (site_update_notifier#292, then #294 and #295) merged before it, so lesson 90 is the first built with
lesson 87's round (#770, #771) and lesson 88's (#776, #777), and with #759's option 2 (#782).

**The rebuild.** On `d864dec`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 105 of 105 exercises
and 30.9 minutes. On main (`a02567c`, with #784's looked-up pairs) it is the same too.

| | lesson 90 |
|---|---|
| length | 30.9 min, 105 exercises |
| new items; new components, weighted (target) | 4; 5 (5: the target fell from 6), «Þetta lærum við í dag.» taught among them |
| theme (level) | the post office (1), **with 3 of its 3 new phrases inside it** (#779's parcel home), and bar 3 as the second new level |
| the last lesson's new items in the review | lesson 89's: **7 of 8 recalled**; «Er pósthúsið opið í dag?» hesitated |
| lesson 87's and 88's failures at their latest ask | «Ég gleymdi handklæðinu.» recalled at its third ask; «Er stopp á leiðinni?» recalled at its second |
| items reviewed / due | 42 of the 43 askable due at the start (81 due by date; «Áttu hleðslutæki?» left) |
| instruction lines in Icelandic | 140 (lesson 89: 157) |
| feedback form: load; friction; note | **right**; none; none |
| «sooner» | «Hvar eru skáparnir?» (lesson 88's, recalled at its next ask) and «Er leiðsögn á ensku?» (lesson 87's, not recalled, then hesitated); the reason «to remember» |

- **No remark.** The fifteenth «right» in a row, and a settled lesson.
- **What played of the five PRs.** #770: «Þetta lærum við í dag.» was taught at the start and said before the goal; the bot's candidate was its last
  appearance at 43 seconds, not confirmed. #771: the closing opened with «Hann er frekar lítill.», not the item asked before it. #776: none of the
  12 pick-outs was small talk 1's town turn, and 1 was on a line heard in the three lessons before. #777 did not play (no mixed review; «Nú kemur
  annað.» is taught in lesson 106 on the replay), nor #782 (new levels are left).
- **The pace (H9).** Lesson 89's new items, at a target of 6, were recalled 7 of 8 the next day, one hesitated. Lesson 87's 4 of 10 still in the
  three-lesson window, the target fell to 5.
  - **The failures.** Lesson 88's prediction holds now: «Ég gleymdi handklæðinu.» was recalled at its third ask, as «Ég er með sjúkratryggingu.»
    and «Ég fer í ræktina.» were. «Er leiðsögn á ensku?» (lesson 87's) is still not recalled, and the learner marked it «sooner».
  - **Recall after a gap** stays above #579's 85%: 91% at 3–6 days (70 of 77), 94% at 7–13 (85 of 90), 90% at 14+ (99 of 110).
- **New material in its scene (H4, H5, #327).** The post office's first level held each of the day's three new phrases. On the replay of this
  export, on main, the played level holds the day's new items in 8 of lessons 90–119 (90–92, 96, 99, 100, 111, 114); the last new level plays in
  lesson 113 (lesson 89's replay said 110), and from lesson 114 #782 plays the levels with the learner's weak items (bar 2, café 4, supermarket 4 …).
- **The long run, #429.** Step 31 played. On the replay of this export, on main, «You know this:», step 33's candidate, comes 23 times in lessons
  90–119, the most frequent fixed English instruction not yet built (the lines of steps 27–29, «With», «becomes» and «The verb is», are taught in
  lessons 102–104).
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 33 (#786): «You know this:» said «Þú kannt þetta.» once taught, a sentence, not a heading. No remark to
answer.

---

### 5.80 Lesson 91: the first lesson built with #786

Lesson 91 was generated with LLA `16cdc3b` (main with #784–#787), the bot at site_update_notifier `1c0e489`, `--instructions gradual` and
`--background ja`. It is the first lesson built with #786 (step 33), which did not play: no known sentence was taken apart, and «Þú kannt þetta.» is
taught in lesson 107 on the replay.

**The rebuild.** On `16cdc3b`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 116 of 116 exercises and
31.3 minutes, with the same transcript except for the pronunciation notes the replay leaves out. On main (`9d73de4`) it is the same too.

| | lesson 91 |
|---|---|
| length | 31.3 min, 116 exercises |
| new items; new components, weighted (target) | 6; 6 (6: the target rose from 5), «Æfing dagsins:» taught among them |
| theme (level) | the post office (2), **with 2 of its 6 new items inside it** («Hvað kostar að senda pakkann?», «Takk kærlega fyrir aðstoðina.»), and town 7 as the second new level |
| the last lesson's new items in the review | lesson 90's: **3 of 4 recalled**; «Get ég fengið pappakassa undir hann?» hesitated |
| earlier failures at their latest ask | «Er leiðsögn á ensku?» hesitated (lesson 90's review); «Er stopp á leiðinni?» not recalled again |
| items reviewed / due | 47 of the 50 askable due at the start (88 due by date) |
| instruction lines in Icelandic | 143 (lesson 90: 140) |
| feedback form: load; friction; note | **right**; «other»; two remarks |
| «sooner» | seven, with the reason «to remember»: «Þarf ég að klæða mig vel?» (lesson 91's own), «Hvar get ég keypt frímerki?» (89's), «nágranni minn» (80's), «Ótrúlegt!», «Hvar verðum við sótt?», «ferðalögum» and «Í alvöru?» (each recalled at its last review) |

- **«Æfing dagsins:» heard as written language (`note-by-ear`, precision).** «Æfing dagsins: とコロンが入っているのは口頭表現としておかしい».
  - **What it is.** The form work's lead in the goal (#429 step 20), taught in this lesson as its new instruction and said in every lesson after it
    (30 of lessons 91–120 on the replay).
  - **The family.** The third heading remark, after «Að lokum: …» (lesson 85, #756) and «Markmið dagsins:» (lesson 87, #770). #429's rule: a taught
    heading is reworded, as a long-run step, once it draws a remark.
  - **The answer (#790, step 34).** «Þetta æfum við í dag.» / "This is what we practise today.", the goal's lead «Þetta lærum við í dag.» with «æfum»,
    taught in lesson 92 to a learner who has the heading.
- **A line said in a conversation could not be marked «sooner» (`review-unmarkable`, mechanism).** «道の向こう側、という表現を思い出せなかったがそれが
  フィードバック中の選択肢に出なかった».
  - **What it is.** «Það er hinum megin við götuna.», asked once, as a turn of town 4 played again (24:09). The bot offers in the «sooner» list and «他の表現を追加»
    only the items of recall, connect and generative exercises, so neither list holds a line asked only in a conversation (25 items in lesson 91's 8).
  - **The family.** The second remark of `review-unmarkable`, after lesson 65's 25-option cap (#585): the form cannot offer every line the lesson
    made the learner say. #791 holds the options for the owner; nothing is built.
  - **The item.** Taught in lesson 44, recalled at its last written review, and due 2026-12-31: the part #469's family named to watch.
- **The pace (H9).** Lesson 90's new items, at a target of 5, were recalled 3 of 4, one hesitated. Lesson 87 left the three-lesson window, and
  the target rose to 6.
  - **The failures.** «Er leiðsögn á ensku?» (lesson 87's) was hesitated at its last ask, a step from not recalled. «Er stopp á leiðinni?»
    (lesson 88's) failed a second time; the replay lists it among the hard items with no connection to practise them through (#326).
  - **Recall after a gap** stays above #579's 85%: 91% at 3–6 days (72 of 79), 95% at 7–13 (86 of 91), 89% at 14+ (102 of 115).
- **New material in its scene (H4, H5, #327).** The post office's second level held 2 of the day's 6 new items; the other four were three winter
  questions («Hvar er best að sjá þau?», «Þarf ég að klæða mig vel?», «Er hættulegt að keyra?») and the new instruction. On the replay of this export, on main, the played level holds the day's new items in
  6 of lessons 91–120 (91, 92, 96, 100, 104, 116), and none in lessons 93–95, 97–99, 101–103 and 105–115. The last new level plays in lesson 115
  (lesson 90's replay said 113), and from lesson 116 #782 plays the levels with the learner's weak items (bar 2, café 4, supermarket 4 …).
- **The bot's candidate.** «Æfing dagsins:», last heard at 41 seconds; not confirmed.
- **The long run, #429.** Step 33 has not played. On the replay of this export, on main, «Like «…».» comes 22 times in lessons 91–120, the most
  frequent fixed English instruction left: step 35's candidate.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 34 (#790), «Æfing dagsins:» said as a sentence, «Þetta æfum við í dag.», which answers the first remark. The
second remark's options are on #791, for the owner.

---

### 5.81 Lesson 92: the first lesson built with #790

Lesson 92 was generated with LLA `4117360` (main with #789, #790 and #792), the bot at site_update_notifier `03366f1`, `--instructions gradual`
and `--background ja`. It is the first lesson built with #790 (step 34), which played: «Þetta æfum við í dag.» was taught at its start and said in its goal.

**The rebuild.** On `4117360`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 125 of 125 exercises and
31.0 minutes, with the same transcript except for the pronunciation notes the replay leaves out.

| | lesson 92 |
|---|---|
| length | 31.0 min, 125 exercises |
| new items; new components, weighted (target) | 5; 6 (6), «Þetta æfum við í dag.» taught among them |
| theme (level) | bus (3), **with 1 of its 5 new items inside it**, and restaurant 3 as the second new level; the other new items were two storm lines («Hvenær lagast veðrið?», «Ég verð þá bara inni.») and «Takk fyrir að láta mig vita.» |
| the last lesson's new items in the review | lesson 91's: **4 of 6 recalled**; «Takk kærlega fyrir aðstoðina.» and «Þarf ég að klæða mig vel?» not recalled |
| earlier failures at their latest ask | «Er stopp á leiðinni?» **recalled** (its third ask, after two failures); «Er leiðsögn á ensku?» asked in the lesson (its review after it is in the next export) |
| items reviewed / due | 60 reviewed; 8 of the 65 due at the start not fitted (107 due by date) |
| instruction lines in Icelandic | 138 (lesson 91: 143) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | one, with the reason «to remember»: «Þarf ég að klæða mig vel?», lesson 91's, marked in lesson 91 too and not recalled at its next-day review |

- **No remark.** Lessons 76–92 are seventeen «right» in a row; lesson 92 is the first since lesson 89 with neither a note nor a friction tick.
- **What played of #790 (step 34).** «Þetta æfum við í dag.» was taught as the new instruction (00:15) and said in the goal. The bot's candidate was its last
  appearance at 39 seconds, not confirmed. #790's first feedback without a heading remark.
- **The pick-out (#776).** Small talk 1's Akureyri/Reykjavík turn played in lesson 92 (14:54), four lessons after lesson 88's remark, as #776's own replay
  foresaw (next on that replay: lesson 98). No remark: #776's third feedback without one, done by §8's rule.
- **The pace (H9).** Lesson 91's new items, at a target of 6, were recalled 4 of 6. The two failures are a long thank-you and a winter question;
  «Þarf ég að klæða mig vel?» is the item the learner marked «sooner» after lessons 91 and 92. It is due 2026-12-21 and was practised five times in
  lesson 92 (a cloze, its own recall and three scenes). The target stays at 6.
  - **Recall after a gap** stays above #579's 85%: 90% at 3–6 days (72 of 80), 95% at 7–13 (86 of 91), 87% at 14+ (104 of 119).
- **New material in its scene (H4, H5, #327).** Bus 3 held 1 of the day's 5 new items. On the replay of this export, on main, the played level holds
  the day's new items in 8 of lessons 92–121 (92, 93, 97, 99, 100, 107, 111, 114), and none in lessons 94–96, 98, 101–106, 108–110, 112, 113 and
  115–121. The last new level plays in lesson 113 (lesson 91's replay said 115). From lesson 114 #782 plays the levels with the learner's weak items
  (bar 1, café 4, bar 2, café 2 …).
- **The long run, #429.** On the replay of this export, on main, «Like «…».», a contrast's line naming the known sentence it is like, comes 23 times
  in 14 of lessons 92–121, the most frequent fixed English instruction left: step 35 (#793), «Eins og» and the sentence, taught in lesson 109 on
  that replay. «Þú kannt þetta.» (step 33) is taught in lesson 108.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 35 (#793), the contrast's «Like «…».» said «Eins og» and the known sentence. There is no remark to answer.

---

### 5.82 Lesson 93: the first lesson built with #793

Lesson 93 was generated with LLA `4b46df3` (main with #793 and #794), the bot at site_update_notifier `0e58c99`, `--instructions gradual`
and `--background ja`. It is the first lesson built with #793 (step 35), which did not play yet: «Eins og» is taught around lesson 109.

**The rebuild.** On `4b46df3`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 116 of 116 exercises and
31.0 minutes, with the same transcript except for the pronunciation notes the replay leaves out.

| | lesson 93 |
|---|---|
| length | 31.0 min, 116 exercises |
| new items; new components, weighted (target) | 6; 6 (6), «Æfing dagsins aftur.» taught among them |
| theme (level) | meet (4), **with 1 of its 6 new items inside it** («Hvar eigum við að hittast?»), and farewell 3 as the second new level; the other new items were two hotel-noise lines, «Geturðu pantað leigubíl fyrir mig?» and «Er hált úti?» |
| the last lesson's new items in the review | lesson 92's: **4 of 5 recalled**; «Ég verð þá bara inni.» not recalled |
| earlier failures at their latest ask | «Takk kærlega fyrir aðstoðina.» **recalled** (its second ask); «Þarf ég að klæða mig vel?» **not recalled again** (its second ask, after five practices in lesson 92); «Er leiðsögn á ensku?» hesitated |
| items reviewed / due | 55 reviewed; all 53 due at the start fitted (96 due by date) |
| instruction lines in Icelandic | 130 (lesson 92: 138) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | none |

- **No remark.** Lessons 76–93 are eighteen «right» in a row, and lesson 93 is the second in a row with no note, no friction tick and no remark.
  The bot showed two candidates, and the learner confirmed neither: «Æfing dagsins aftur.» last heard at 38 seconds, and «Geturðu pantað leigubíl fyrir
  mig?» with no late recall. The first candidate misreads the lesson: «Æfing dagsins aftur.» is said again in the closing (30:44).
- **What played.** #793 did not play: «Eins og» is taught around lesson 109. «Æfing dagsins aftur.» (step 20's line) was taught as the new
  instruction and said again before the closing's question, with no remark. It is the same kind of label as «Æfing dagsins:», remarked after
  lesson 91 (step 34). #429's rule applies: a heading is reworded once it draws a remark.
- **The pace (H9).** Lesson 92's new items, at a target of 6, were recalled 4 of 5. «Ég verð þá bara inni.» was not recalled, and the new
  instruction was. Of lesson 91's two failures, «Takk kærlega fyrir aðstoðina.» was recalled at its second ask. «Þarf ég að klæða mig vel?», marked «sooner»
  after lessons 91 and 92, failed again after five practices in lesson 92. This is #579's family: a long line failing the first nights, not
  for want of practice. Its next ask is 2026-12-22. The target stays at 6.
  - **Recall after a gap** stays above #579's 85%: 90% at 3–6 days (72 of 80), 95% at 7–13 (88 of 93), 87% at 14+ (106 of 122).
- **New material in its scene (H4, H5, #327).** Meet 4 held 1 of the day's 6 new items.
  - On the replay of this export, on main, the played level holds the day's new items in 7 of lessons 93–122: 93, 97, 98, 99, 106, 112 and 115.
    Supermarket 5 in lesson 98 holds 9 of its 20.
  - The last new level (small talk 11) plays in lesson 114; lesson 92's replay said 113.
  - From lesson 115 on, #782 plays the levels with the learner's weak items: bar 2, café 4, supermarket 4, café 2 …
- **The long run, #429.** On the replay of this export, on main, the most frequent fixed English instruction left is the opening of a known
  conversation that plays the learner's set replies: «The conversation again. Answer when you're told what to say. …» and, after it, «The conversation
  again.». It is said 21 times in 15 of lessons 93–122, though the learner has «Samtalið aftur.» for it (step 9).
  - Step 36 (#795) says «Samtalið aftur.» there. It needs no new item and is heard from lesson 95 on that replay.
  - «In another sentence.» (13 times in 10 lessons), named as step 36's candidate after lesson 92, becomes step 37's.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 36 (#795), a known conversation that plays set replies opens on «Samtalið aftur.». There is no remark to answer.

---

### 5.83 Lesson 94: the first lesson built with #795

Lesson 94 was generated with LLA `0da0d80` (main with #795 and the trust-check data #796, #798–#800), the bot at site_update_notifier
`9bde221`, `--instructions gradual` and `--background ja`. It is the first lesson built with #795 (step 36), which did not play yet: no known
conversation that plays set replies came in it.

**The rebuild.** On `0da0d80`, with a stand-in trip profile in the scenario order the lesson used, it is the same lesson: 121 of 121 exercises and
30.9 minutes, with the same transcript except for the pronunciation notes the replay leaves out.

| | lesson 94 |
|---|---|
| length | 30.9 min, 121 exercises |
| new items; new components, weighted (target) | 9; 6 (6), «Nú kemur annað stutt samtal.» taught among them |
| theme (level) | holidays (3), **with none of its 9 new items inside it**, and the pool's fourth as the second new level; the new items were a museum shop question, the parcel box («Ég held að þessi passi.»), «Mér finnst spennandi að vera á Íslandi.», a time, «En hjá þér?», «Hvaða dagur er í dag?» and spikes for the shoes |
| the last lesson's new items in the review | lesson 93's: **6 of 6 recalled** |
| earlier failures at their latest ask | «Þarf ég að klæða mig vel?» **recalled** (its third ask); «Ég verð þá bara inni.» **recalled** (its second) |
| items reviewed / due | 58 reviewed; all 59 due at the start fitted (106 due by date) |
| instruction lines in Icelandic | 153 (lesson 93: 130) |
| feedback form: load; friction; note | **right**; none; no note |
| «sooner» | none |

- **No remark.** Lessons 76–94 are nineteen «right» in a row, and lesson 94 is the third in a row with no note, no friction tick and no remark.
  The bot showed five candidates, and the learner confirmed none: «Nú kemur annað stutt samtal.» last heard at 39 seconds, and four items with no late
  recall. The first misreads the lesson: the line opened holidays 3 at 4:59, right after daily 3's conversation.
- **A grammar question through the bot** on «Ég held að þessi passi.»: what each of «að», «þessi» and «passi» means and does. The item has no
  note, and its build-up said the words with no meaning for each. It is the bot's to answer, as lesson 86's question on «heita» and «næstum» was;
  the support requests since lesson 40 are about a word's form or its pronunciation (form-why's cause), and none says the lesson was harder for it.
- **What played.** #795 did not play: lesson 94 heard two known conversations without set replies, which already opened on «Samtalið aftur.».
- **The pace (H9).** Lesson 93's new items, at a target of 6, were recalled 6 of 6. «Þarf ég að klæða mig vel?», which failed at its first two asks
  after lessons 91 and 92, was recalled at its third; «Ég verð þá bara inni.» at its second. #579's family read as before: the first nights fail, the
  line holds once relearned. The target stays at 6.
  - **Recall after a gap** stays above #579's 85%: 90% at 3–6 days (73 of 81), 95% at 7–13 (89 of 94), 87% at 14+ (109 of 125).
- **New material in its scene (H4, H5, #327).** Holidays 3 held none of the day's 9 new items.
  - On the replay of this export, on main, the played level holds the day's new items in 4 of lessons 94–123 (97, 100, 112, 114):
    supermarket 5 in lesson 97 holds 8 of its 21, and bar 2 in lesson 114, the first level #782 chooses, 1 of its 11. None in lessons 94–96, 98, 99,
    101–111 and 113.
  - The last new level (small talk 11) plays in lesson 113; lesson 93's replay said 114.
- **The long run, #429.** On the replay of this export, on main, «In another sentence.», the line before the other sentence a new part is heard in,
  is said 15 times in 13 of lessons 94–123: the most frequent fixed English line no step covers. The more frequent English lines («With», «becomes»,
  «You know this.», «The verb is», «Said of a woman:» …) have their Icelandic and are English only until taught.
  - Step 37 (#801) says it «Í annarri setningu.» once taught: lesson 110 teaches it on that replay, lessons 94–109 are unchanged.
  - The guide after «Samtalið aftur.» in a scene that plays set replies («Answer when you're told what to say. …», 22 times in 30 lessons) is
    step 38's candidate: a guide, not an instruction, it needs a new item.
- **The other learner.** No new export since lesson 32 (2026-11-14).

**This round:** the long run's step 37 (#801), «In another sentence.» said «Í annarri setningu.» once taught. There is no remark to answer.

---
