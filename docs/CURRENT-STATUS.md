# Current status (the short brief)

This file is the one home of "Now": what we work on next, in order, and what is open after it. It holds the current
state only. Rewrite it when the state changes: an item leaves "Now" when the PR that builds it merges, a dated record (what
was built, what was closed) moves to `docs/history/status.md` (LD §10 "Documents"), and "Now" is re-ranked after every
round of learner feedback (`docs/LEARNING-DESIGN.md` (LD) §1). The owner approves a re-ranking by merging the PR that
makes it. Everything else is in LD: the long run and the table of built changes waiting for feedback (§8), the gaps
(§7), the hypotheses with their status (§4), the evidence lesson by lesson (§5). The learning policy is in
`docs/CURRENT-POLICY.md`.

## Before the trip: work that needs no owner decision (owner, 2026-12-04)

The owner: «tier C追加などこちらの判断がいらない作業はどんどん進めてほしい». Until the trip, a session takes the first open item below
without waiting for the weekly round, opens its PR, asks the owner for a review and turns on auto-merge, then goes on to the next;
the owner's approval merges it (LD §9 "Governance"). A behaviour PR among them still counts against the change rate; a data PR, a
packet or a check does not. An item leaves the list when its PR merges or its packet is handed over.

1. **Scenes for the trip's moments that have none (#327, data).** Every Tier A scenario has a scene now; the bar (#708) and the public
   pool (#709) were the last. For the lines lessons 69–80 taught with no scene: the restaurant (#686), the farewell (#714), holiday small
   talk (#715; only on a winter-holidays trip, `themes.in_season`), daily 4–5 (#716), the tour desk and a photo stop (tour 7–9, #718,
   #721), the family (#719, #721) and the dead phone (hotel 7, #720). A lesson plays two new levels, its own and another theme's in a spare-time slot (owner: more new
   scenes, the old ones were heard too often): on the replay of lesson 81's export with a winter-holidays profile, lessons 81–95 play 30 new
   levels (15 with one a lesson), up to tour 7 and hotel 7, and hear 1–3 old levels a lesson again. Lesson 81's hobbies are in likes 4–5 and its day in daily 6 (#724); lessons 82–84's hobbies and home in likes 6–7 and visit 4–5 (#748): on the replay of lesson 84's export the rebuilt lesson 84 plays visit 4 with 4 of its 7 new items inside it. Lessons 85–97's home, dinner, shopping and small talk are in visit 6–7, supermarket 4 and small talk 9 (#757). #759's option 1 has brought four batches of new material written with its scenes (#762, #764, #766, #767): lesson 87 played museum 3 with 5 of its 10 new items inside it. On the replay of lesson 87's export the played level holds the day's new items in 10 of lessons 87–116, none in lessons 97–108, no new level is left after lesson 110, and from lesson 115 the course brings 2–3 new items a lesson. Next: levels for what lessons 97–108 bring that no level plays, before they come.
2. **Theme levels the trust check holds back (#631).** A level with one line whose word pair no corpus has is passed over, as a
   new level and as one played again: smalltalk 7 («Saknarðu fjölskyldunnar?»), hotel 2 and 6 («Hvenær er útritun?»), hotel 4,
   town 5, tour 1 and 5, weather 1 and 3. The native session's questions (#673, handed over) cover every one: the hotel desk's
   line is the first question, the others are on its paper list. The record of lines a native speaker confirmed is built (#687),
   and holds its first line (#691); each line the teacher confirms goes in it, and each line the teacher corrects is reworded
   (data). #689's paths and #690's rewording of the tour's lines are merged (`db73961`): lesson 78 said no line the check refuses and played
   tour 1 and 5. The owner's lookup of 2026-12-07 (#698) found no text with «kannt setningarnar»; the known conversation's
   opening is now «Samtalið aftur.» alone (#699, played in lesson 80), so it is not said. Patterns Icelanders used in conversation clear the
   check's flags (#701).

**The long run continues until the trip** (owner, 2026-12-04: «#429を続ける»): each round builds #429's next step, as lesson 77's
round builds step 21 (#692). **For the owner to decide:** #657's and #662's
choices, and booking the native session; and #759's option 2, what a lesson does once the course's new material runs out (no new level after lesson 110, 2–3 new items a lesson from lesson 115 on the replay of lesson 87's export), before lesson ~105.

## The long run: one step every round

What the project is for is the learner's accomplishment over the long run (LD §9 "Governance", owner 2026-11-09): their time is limited,
and a lesson that only answers yesterday's remarks spends it on how lessons feel, not on what they will be able to do. Every round builds
one step of the long run, whatever the remarks say; only the owner waives it, with a reason, in the ledger (`long_run_waived`).
`tests/test_docs.py` fails from lesson 53 on a round that names neither its long-run PR nor a waiver, or on more than seven lessons
in a row without one. Lessons 35–51 built none; lesson 52 was the first built with long-run PRs (#507, #508, #511, #512).

In order (each step's record, PR by PR and lesson by lesson, is in `docs/history/status.md` «The long run, step by step»):
1. **Instructions in Icelandic (#429, O2, H8).** The learner's choice, asked once by the bot around the tenth lesson: replace them gradually,
   or not at all (#543, `generate --instructions`). One instruction a lesson is taught as material and said in an Icelandic voice (OpenAI's
   realtime «cedar», #563; the owner's own takes where a clip sounded acted, #707); its English follows in that lesson and the next and is gone
   from the third (#542). Steps 1–29 are built: every authored instruction, a cue's frames and leads, the form work's lines, the
   conversations' openings and ways back, a pick-out's needs, the speaker's form («Sem kona:», #710), a form-work block's opening («Ein tala, ólíkar
   myndir: …», #730), the subject choice's own lines («Sögnin er:», «Ein sögn, aðrir gerendur: …», #740), the word a form choice turns on («Með
   orðinu:», #747), a number's changed form («þrír» «breytist í» «þrjá», #752), the noun choice's «Hér er það» and the form (#758). Lesson 87 said 170 instructor
   lines in Icelandic. **This round (step 31, #770):** the goal's lead as a sentence, «Þetta lærum við í dag.», in place of the heading
   «Markmið dagsins:», which lesson 87 taught and its remark found written language read aloud; taught once again under a new id, in lesson 88 if it merges first. **Next (step 32):**
   «Now another situation.», the most frequent fixed instruction left in English (13 times in lessons 87–116 on the replay of lesson 87's export).
   **Headings (#429's rule):** the closing's announcement (#756) and the goal's lead (#770) are sentences; another taught heading («Æfing dagsins:»,
   «Sögnin er:», «Með orðinu:» …) is reworded, as a long-run step, once it draws a remark.
2. **Forms as choices (#528, closed).** The verb by its subject (#531), the noun by its frame and the authored contrasts (#539, #548), a form
   the choice could set brought in as new material (#541), what the lesson trains said in its goal (#535). More nouns with a second form
   come as data. It reopens on a remark that new material is words of a set again, or that a form choice is a drill with no scene.
3. **Numbers in varied situations (#451, closed).** Eight kinds of number where a traveller meets them, mostly by ear, rotated so no kind
   and no number word comes back within a few lessons (#508–#516, #520); every number a partner says in an exchange has two other values
   (#534). It reopens on a remark that numbers repeat or come from one situation.
4. **The learner's own details (#428)** in what they say about themselves, in place of fictional ones.
5. **The listening pool's variety (#339)** and **a fluent speaker's review of the most-heard exchanges (#209)**.

**This round:** after lesson 87, two behaviour PRs: the long run's step 31 (#770), which answers the heading remark, and #771, the closing
that no longer opens with the item just asked before it (#769, found on the replay, no remark behind it). Lesson 87 was «right», the first built with #758 (which did not play) and with
#762–#766's levels; museum 3 held 5 of its 10 new items. Its two remarks: «Markmið dagsins:» as written language (`note-by-ear`, the second heading
remarked) and the same exercise twice in the bot's written review before the lesson (`review-repeats`, the owner on #771).

## Now (updated 2026-12-15, after lesson 87), in order

The remarks' half of each round (LD §9 "Governance"): each remark ranked by how often its cause recurs on the replay of the latest export and
what a fix costs. The latest export is lesson 87's; the next lesson is 88. Lessons 56–69, 71, 73 and 76–87 were rated «right», lessons 70, 72, 74 and 75 «light».
1. **New material ahead of its scene (#579, #327, #759, H4, H5).** Lesson 87 played museum 3 with 5 of its 10 new items inside it, the most since
   lesson 69. On the replay of lesson 87's export the played level holds the day's new items in 10 of lessons 87–116, **none in lessons 97–108**,
   no new level is left after lesson 110, and from lesson 115 the course brings 2–3 new items a lesson. **Next:** the levels for what lessons 97–108
   bring («Before the trip» item 1), and the owner's choice on #759's option 2, what a lesson does once nothing new is left, before lesson ~105.
2. **The same exercise twice in the written review (#769, `review-repeats`).** Lesson 87's remark is on the bot's text session before the lesson
   (the owner, on #771). The review lesson 86 handed over has no question twice, so the repeat came from the bot's session; **next:** find it in
   the bot's records of that session (site_update_notifier) before building anything. Separately, the lesson's closing opened with the item asked
   just before it in 6 of lessons 87–116 on the replay; #771 orders it so that item waits a minute, with no remark behind it.
3. **Next-day recall and the «sooner» marks (H9, #579, #326).** Lesson 86's new items were recalled 8 of 8. Two of lesson 87's three marks are its own
   new items, marked the day they were taught. Recall after a gap holds at 90% / 94% / 90% (3–6 / 7–13 / 14+ days), above #579's 85%. Lesson 87
   fitted all 36 askable due items at a target of 8. **Next:** whether «prjóni» and «matreiðslu» fail at their next gap of a week or more (#579's
   reopening condition).

**Alongside:** lesson 85's remarks, each played in lesson 86 and not since, with no remark in lessons 86 and 87: «gaman» against «skemmtilegt» (#751, #755's aside) and the door's odd sentences (#753); the closing's announcement as a sentence (#756), said in lessons 86 and 87 with no remark of its own, while lesson 87's remark on «Markmið dagsins:» brought its family back (step 31). A grammar question through the bot on «Heita vatnið er næstum ókeypis.» («heita», «næstum») is the bot's to answer. The instructions' voice (`instruction-voice`): #707's retakes played in lessons 81–85 with no remark; the next remark on a line not retaken gets the same. An English cue heard in another tense (#704, #705): «I read.» has not played since; lesson 85 cued «Ég les.» with «Say you read.», which the respelling does not cover, with no remark. English read as the Icelandic's words (`meaning-gloss`, lessons 67–70 and 72–74): none in lessons 75–85 (#732's «Word order: …» played in 83 and 84 with no remark), and #659's «I go out for a walk.» played twice in 76; the other 21 literals wait for the owner's choice on #657. the catch task in an urgent scene (#599, #603, #604): «Mér er illt í fætinum.» was recalled at its second ask; the accident's second level plays in lesson 79 on the replay of lesson 75's export. A bracket said aloud (#667, precision): «This is my friend (male).», said in lesson 77 with no remark. Practice by what is hard in an item (#518, #439, G11): lesson 60's two heavy-dose items were hesitated and not recalled, lesson 59's 2 of 7 recalled; the dose alone does not hold them, and #579 reads it with the pace. A conversation once (#519): lessons 54–61 had four to eight conversations and no remark on their number, eight feedbacks. Hard to hear (#447): «Ég missti af strætó.» and «Hafið þið laust herbergi?», reported after lesson 59, were not recalled the next day and recalled at their next ask. The listening pool's sameness (#339): none of lesson 56's, 57's or 58's pick-outs was on a line heard in the three lessons before (0 of 8, 0 of 6, 0 of 6; lesson 55: 3 of 4). None of lesson 73's 6 pick-outs was on a line heard in the three lessons before; on the replay of its export lessons 74–80 have 0–3 of 5–12 each (3 of 12 in lesson 76, the most pick-outs). The town names as dative fillers, left unfitted in lessons 53–55, were fitted in 56 and 57. The same exchange heard lesson after lesson (#483): the other learner's next feedback, and the learner's own line that varies in use («Áttu {item}?», #336). Long parts that do not stick (#469's family): read the next-day recall of «við hliðina á bankanum» and «hinum megin við götuna»
before adding practice. Scene coherence (#327): lesson 50 said four of its six new items as turns of the played exchange, lesson 51 none of its
ten (its exchange was a level played again). The note's pieces (#481) have not played yet. A silent clip taken as cut off (#503) is built; «vettlinga», whose syllable «lin» it was found on, played in lesson 78 («Eruð þið með vettlinga?») with no remark on the clip.

**Longer term:** the long run above holds the order; what is not in it waits there as an issue. Remaining after its five: understanding a partner's prompt, not only saying the reply (#327, #265, #464); expressions usable in exchanges (#327, #265); winter and safety scenes (#142), as one bounded batch.

**The long run alongside:** #327, one scene at a time for the new material the path brings, each a data PR of authored Icelandic
(candidates until native-checked); where it stands is «Before the trip» item 1. Its earlier batches are in `docs/history/status.md`.

**Refactoring alongside (#281), behaviour unchanged:** one place for "which sentence holds this part", one for "can the
learner say this line", then the planner's build loop. Each step leaves every lesson `tools/same_lessons.py` builds
identical; the owner's replays of the lesson-21–23 exports, byte-identical, stay the check on the real learner path.
Built: `docs/DESIGN.md`'s invariants are one line per topic (#320) and the word regex and `norm_utterance` are
defined once (`audiolesson/text.py`, #321).

## Open issues after "Now", in order
- **The reading deck has had no outside review.** Another learner: its cards ask to read words no lesson has taught, and
  a hint such as «allt は例外的に「アルト」» sounded wrong to them. The corner became «読んでみよう», read without a rating
  (site_update_notifier#165). The main learner, after lesson 65: «vatn» as «ヴァフトン» seemed wrong (a breath before «t»
  and a voiceless «n», which katakana cannot write without adding vowels). The owner's choice (#586): a word with a sound
  katakana cannot write has its hint in IPA, with what the kana cannot say in Japanese after it («vatn» [vaʰtn̥]（ヴァの
  後に短い息を出し、母音を挟まず t から声を出さない n へ移る）); 26 of the 91 cards, and `validate` fails on a kana-only hint of
  such a word. An outside check corrected notes that added vowels or a second r and the devoiced l of Gullfoss and
  Hallgrímskirkja; its open questions (the r of rn, compound names, final devoicing) wait on #586 for a fluent reviewer (#209).
- **An item counted toward the target when it is selected, not when it is taught.** On the replay, lesson 30's second
  half starts through #294's guard: an arc selected «Ég vil hvíla mig.» at minute 17 and the item was taught in lesson
  31 (7 of 8 components taught). The guard keeps the second half (#308), and once the lesson is built the charge of an
  item never taught is given back: `new_components` (the CLI's «X of a target Y», the replay's row) says what was taught,
  `charge_given_back` what was not. Within the build an item still counts from its selection, which is what stops the selection.
- **A transform asked from its few authored pairs, under one instruction (G12, G17).** Lesson 31 asked «asking for the same
  thing more politely» 8 times from 5 pairs, its instruction narrated 9 times. It does not recur in lessons 33–35; it
  will with the next transform introduced.
- #336: the other scenes' frames that vary in use, as each scene comes (`validate` lists the candidates; only the frames
  a scene varies).
- #209: the packet for a fluent speaker is ready (`tools/export_scene_review.py --scenario A2 --out review-A2.json`: one scenario's cards
  with their situation, partner line, replies and items, corrected by card and field). A first native check (the owner, 2026-11-12) read 22
  of the learner's lines and marked 12 wrong or not what is said: each is corrected, or retired where a correct line already exists. What is
  left needs a person (G10): the review of the rest, starting from the lines the lessons say most (`tools/top_lines.py` on the exported
  scripts). Every scene added since lesson 30 adds authored Icelandic to it.

#326 holds the connections across lessons. The frames a noun takes its other forms in (#270's remainder) come as data, each form through
#368's introduction and #541 (#528, closed below).

## Where to look
- **What was built or closed before, with the condition that reopens each closed issue:** `docs/history/status.md`.
- **Built, and how many feedbacks it has had:** the table under "Built, waiting for three feedbacks without the same remark"
  in LD §8.
- **Rows read instead of remarks:** LD §8, below the table, and `tools/replay_lesson.py` (the daily read).
- **Open gaps:** LD §7 (the "now" column).
- **The long run, step by step:** `docs/history/status.md` «The long run, step by step».
- **Decisions already made:** LD §9. Do not reopen without new evidence.
