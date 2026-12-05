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

1. **Scenes for the trip's moments that have none (#327, data).** The restaurant (C3) is written (#686); on the replay of lesson 77's
   export its levels play in lessons 78, 81 and 83. The public pool (A6) next, then the bar (A5), the farewell (C5) and holiday small
   talk (C2); one PR a theme. Lesson 77's 12 new items were the tour desk's lines (#682), which no level plays.
2. **Theme levels the trust check holds back (#631).** A level with one line whose word pair no corpus has is passed over, as a
   new level and as one played again: smalltalk 7 («Saknarðu fjölskyldunnar?»), hotel 2 and 6 («Hvenær er útritun?»), hotel 4,
   town 5, tour 1 and 5, weather 1 and 3. The native session's questions (#673, handed over) cover every one: the hotel desk's
   line is the first question, the others are on its paper list. The record of lines a native speaker confirmed is built (#687),
   and holds its first line (#691); each line the teacher confirms goes in it, and each line the teacher corrects is reworded
   (data). Open: #689 (a part asked only in a sentence the trust check allows; it changes lessons) and #690 (data, after #689).

**The long run continues until the trip** (owner, 2026-12-04: «#429を続ける»): each round builds #429's next step, as lesson 77's
round builds step 21 (#692). **For the owner to decide:** #678's choice for the question instructions' voice, #657's and #662's
choices, and booking the native session.

## The long run: one step every round

What the project is for is the learner's accomplishment over the long run (LD §9 "Governance", owner 2026-11-09): their time is limited,
and a lesson that only answers yesterday's remarks spends it on how lessons feel, not on what they will be able to do. Every round builds
one step of the long run, whatever the remarks say; only the owner waives it, with a reason, in the ledger (`long_run_waived`).
`tests/test_docs.py` fails from lesson 53 on a round that names neither its long-run PR nor a waiver, or on more than seven lessons
in a row without one. Lessons 35–51 built none; lesson 52 was the first built with long-run PRs (#507, #508, #511, #512).

In order:
1. **Instructions in Icelandic (#429, O2, H8).** The learner's choice, asked once by the bot around the tenth lesson: replace them gradually, or not
   at all (owner, 2026-11-14; #543, `generate --instructions`). The pilot of two commands, «Endurtaktu.» (repeat) and «Hlustaðu.» (listen), is built
   (#507): taught as material, said in an Icelandic voice with the English after them. The English follows it in the lesson that teaches it and the next, and is gone from the third (owner, after lesson 56: «no complaint should be treated as understood», and feedback comes only after a lesson; #542), where it waited for two recalls in the written review.
   Lessons 52 and 53 taught them; each was recalled the next day. Lesson 54 taught none, and the learner wrote that the instructions did not
   increase: waiting for the fade held the item still. **Built (#524):** «Hægt.» for «Slowly.» and «Hlustaðu aftur.» for a
   pick-out's «Listen again.», one a lesson, with no wait for the fade; lesson 55 taught «Hægt.» and said it before «Slowly.» in five
   slow models, with no remark. Lesson 57 taught none: the four authored phrases were all taught in lessons 52–56, and the learner wrote that
   without one a lesson the switch will not progress (LD §5.47). **Built, step 1 (#546):** the next four, in order of how often a lesson
   says them: «Og á eðlilegum hraða.» (And at natural speed.), «Svarið:» (The answer:), «Aftur að tala.» (Back to speaking.) and «Samtalinu
   er lokið.» (That's the end of the conversation.); lesson 58 taught the first and said it 11 times, 29 instructor lines in Icelandic in all,
   with no remark (LD §5.48). **Built, step 2 (#551):** a taught instruction inside a longer English line said as a line of its own («Let's
   build it up from the end.» «Endurtaktu.»); lesson 59 left no «Listen, then repeat.» or «Repeat each part.» (LD §5.49). **Built, step 3
   (#554, #555):** «Nú kemur stutt samtal.» for a conversation's opening, taught after «Aftur að tala.» and «Samtalinu er lokið.» (lesson 62 on the
   replay of lesson 59's export); the authored phrases then run out. **Built, step 4 (#557):** a cue's frame, «Segðu:» for «Say:» and «In
   Icelandic, say:» and «Hvernig segir maður:» for «How do you say:», said between the cue's lead and what to say, which stays in the
   learner's language. **Built, step 5 (#560):** «Kláraðu setninguna:» for a cloze's «Complete the sentence to say:» (5–13 a lesson) and
   «Eitthvað nýtt.» for «Something new.» (2–6); from lesson 67 on the replay of lesson 60's export about 111 instructor lines a lesson are in
   Icelandic (90 without them). Lesson 62 was the first built with both (LLA `f5dc903`), and taught «Nú kemur stutt samtal.». **Built, step 6 (#572):** the form work's own
   lines, «Segðu hverja setningu.» for «Now say each one.» and «Æfingunni er lokið.» for «That's the end of the form work.», said as «Samtalinu er
   lokið.» is. Lessons 63 and 64 (LLA `e01e55d`) taught «Segðu:» and «Hvernig segir maður:» and said 82 and 116 instructor lines in Icelandic,
   in a voice of their own since #575–#578 (OpenAI's realtime «cedar», #563). On the replay of lesson 64's export the frames of step 5 and the
   lines of step 6 come in lessons 65–68. **Built, step 7 (#580):** an aside's own lines, «Smá útúrdúr.» for «A quick aside.» and «Aftur að
   efninu.» for «Back to the lesson.», taught in lessons 69 and 70 on the replay of lesson 65's export; a milestone's lines stay in English.
   Lesson 65 (LLA `b4fdd66`) taught «Kláraðu setninguna:» and said 128 instructor lines in Icelandic. **Built, step 8 (#584):** a part's
   frame inside its sentence, «Þessi orð eru í setningunni:» («These words are in it:») and «Þetta orð er í setningunni:» («This word is in it:»),
   and a build-up's lead, «Byrjum á endanum.» («Let's build it up from the end.»), taught in lessons 71–73 on the replay of lesson 66's export.
   Lesson 66 (LLA `f268aba`) taught «Eitthvað nýtt.», asked it by name («The instruction "Something new".», #583) and said 137 instructor lines
   in Icelandic, with no remark. **Built, step 9 (#588):** «Úr orðum sem þú kannt.» for «Made of words you know.» and «Samtalið aftur. Þú kannt
   þínar setningar. Segðu þær þegar þú átt að tala.» for a known conversation's «The conversation again. You know your lines: say them when it's
   your turn.», taught in lessons 74 and 75 on the replay of lesson 67's export. Lesson 67 (LLA `590081e`) taught «Segðu hverja setningu.» and
   said 131 instructor lines in Icelandic; its remark asked for the line's literal words, 'say each sentence' (#601). **Built, step 10 (#600):** a pick-out's need, «Hvað tekur þetta langan tíma? Hlustaðu og segðu það.» and «Hvað kostar þetta? Hlustaðu og
   segðu það.», each the question the learner asks for that information, then «listen and say it»; **step 11 (#611):** the other needs, «Hvaða
   númer?», «Klukkan hvað?» and «Hvað er hitinn?» with the same ending. Lesson 68 (LLA `34c46e7`) taught «Æfingunni er lokið.» and said 125
   instructor lines in Icelandic; on the replay of its export the phrases already authored are taught in lessons 69–80. **Built, step 12 (#620):** a hinted cue's «It starts with:», the most frequent English instruction left on the replay of lesson 68's export
   (46 in lessons 68–75), said as «Fyrsta orðið er:» ('the first word is:'; «er» for the ear, the owner) after what to say and before the first
   word, and the English line says the same words, «The first word is:» (#624). Lesson 69 (LLA `fed8ad5`) taught «Smá útúrdúr.» and said 126
   instructor lines in Icelandic; on the replay of its export the phrases already authored are taught in lessons 69–81. **Built, step 13
   (#628):** «Here you would say:», before a learner's line heard, not asked, said as «Hér segir maður:» ('here one says:'), the English line
   «Here you say:». Lesson 70 (LLA `a1759f1`) taught «Aftur að efninu.» and said 131 instructor lines in Icelandic; on the replay of its export the
   phrases already authored are taught in lessons 70–82. **Built, step 14 (#635):** a part's sentence right after the exercise that
   practised it, «Use it in a sentence.», said as «Notaðu það í setningu.» (the same words) before «Segðu:»; taught in lesson 82 on the replay of
   lesson 71's export. Lesson 71 (LLA `0646004`) taught «Þessi orð eru í setningunni:» and said 133 instructor lines in Icelandic. **Built, step 15
   (#641):** a known conversation's opening, step 9's «Samtalið aftur. …», which the trust check (#634) held back («kannt þínar»), says «setningarnar
   þínar», the noun first; taught in lesson 75 on the replay. Lesson 72 (LLA `06001d4`) taught «Byrjum á endanum.» and said 134 instructor lines in
   Icelandic. **Built, step 16 (#646):** a part of a conversation's «Now part of a conversation.», said «Nú kemur hluti af samtali.» once taught, and a
   catch's «Now listen again.», said as the pick-out's «Hlustaðu aftur.»; lesson 73 (LLA `2fcc82c`) said the catch's «Hlustaðu aftur.», taught «Þetta orð
   er í setningunni:» and said 142 instructor lines in Icelandic. **Built, step 17 (#660):** a part's way back, «Enough of this conversation.», and «Answer now.», said «Nóg af þessu samtali.» and «Svaraðu
   núna.» once taught; lesson 74 (LLA `f04673c`) said «Answer now.» in its new words, taught «Úr orðum sem þú kannt.» and said 151 instructor
   lines in Icelandic. **Built, step 18 (#664):** the closing's «To finish: today's new material.» and «Today's goal:», said «Að lokum: nýtt efni dagsins.» and «Markmið dagsins:»
   once taught (lessons 87 and 88 on the replay of lesson 74's export); lesson 75 (LLA `1ac55a5`) said the closing's line in its new English words, taught
   «Samtalið aftur. …» and said 136 instructor lines in Icelandic. Its remarks: the three-sentence instruction was too long, split one this long (#669:
   a taught instruction is one sentence, one of several is said once each is had); and an instruction needs no drill like other lines, the owner's
   choice (#666). **Built, step 19 (#668):** a catch's «He tells you:», said «Hann svarar:» («Hún svarar:» for her) once taught, the English line «He answers:».
   Lesson 76 (LLA `e9464f1`) had no catch, taught «Hlustaðu og segðu það.» (#669) and said 123 instructor lines in Icelandic; its remark: the two-sentence
   needs sounded acted (#678). **Built, step 20 (#677):** the form work's «Today's form work:» and «Today's form work again.», said «Æfing dagsins:» and
   «Æfing dagsins aftur.» once taught (lessons 89 and 90 on the replay). Lesson 77 (LLA `5018292`) taught «Hvaða númer?» and said 150 instructor lines in
   Icelandic (#679 says a need as two lines); its remark: the new instruction, a bare question, again sounded a little over the top (#678, «Now» item 1).
   **This round (step 21, #692):** «Now another short conversation.», the most frequent conversation opening left in English on the replay of lesson 77's
   export (6 times in 5 of lessons 77–83), said «Nú kemur annað stutt samtal.» once taught; taught in lesson 91 on the replay, after the phrases already
   queued. **Then (step 22):** «Your turn.», a cue's lead before «Segðu:» (9 times in 6 of lessons 77–83).
2. **Forms as choices (#528, owner 2026-11-12).** «New material should not be more numbers, colours and words to memorise; I want to feel a
   coach who makes me choose the right case and the right verb form.» The course itself is one-sided: of 256 sentences that open with a
   subject pronoun, 207 say «ég»; «vilja», «þurfa» and «eiga» exist in one form; the learner has two forms of three nouns. **Built, step 1 (#531):** the
   verb by its subject. Eight sentences the learner says («Ég fer á morgun.», «Ég þarf hjálp.», «Ég er í fríi.» …) are held with «við»,
   «hún» and «þú»; once a lesson, at about minute 14, one is said with two other subjects, the verb's form named, and each asked. **Built, step 3 (#535):**
   the lesson says what it trains. The goal after the opening ends on «Today's form work: One sentence you know, said of someone else.»,
   and the last question before the lesson's closing words asks one of the choice's sentences again, the one whose verb changes («Today's
   form work, once more.»). Lesson 55 played both («Ég kem í kvöld.» with «hún» and «þú»), and its remark asks for a word when the lesson
   goes back to the usual practice after the form work (LD §5.45; «Now» item 1). **Built, step 2 (#539):** the noun by its frame. A noun the
   learner has in two forms is said in the sentence of each, the case named («Hvar er bankinn?» / «Ég er að leita að bankanum.»), then each
   asked; on the replay of lesson 55's export it plays in lessons 56–58 (the bank, fish, the hotel: the three nouns the learner has in two
   forms). **Built, step 4 (#541):** a form the choice could set comes in as new material. A form not met, of another case than the forms
   the learner has of its noun, that a pattern they know takes («sundlauginni» for «Ég er að leita að {place}.»), is brought in one a
   lesson at the form weight, past the rule that holds a close variant back; the noun whose form is newest is set as the choice first. On
   the replay of lesson 55's export lessons 55–59 bring «eggjum», «flugvellinum», «sundlauginni», «safninu» and «stoppistöðinni», and the
   nouns the choice can set go from three to seven. Lessons 56 and 57 played all four steps without a remark on them. Lesson 58's remark asks why a sentence's case is what it is
   («Fluginu er seinkað.», «við sundlaugina»): the reason is said for frames and eight phrases only, and the noun choice played in neither
   lesson 57 nor 58 (#548, «Now» item 1). #528 is closed
   (2026-11-14). More nouns with a second form in a frame the learner has (#270's accusative orders against a nominative, «í» with a
   town, «á» with a day) come as data, each through #368's introduction and #541. It reopens on a remark that new material is words of a
   set again, or that a form choice is a drill with no scene.
3. **Numbers in varied situations (#451, owner 2026-11-09).** Numbers where a traveller meets them, sorted into eight kinds in #451
   (money, time, dates, counts and people, numbers as names, weather and roads, contacts and codes, about oneself), mostly by ear,
   rotated so no kind and no number word comes back within a few lessons. Merged: step 1 (#508), step 2, scenes for every kind
   (#509–#513), step 3, the rotation of the pick-outs and of what the learner says (#515, #516), and step 3d, the number an exchange's
   partner says (#520). **Built (#534):** every number a partner says in an exchange has two other values (16 turns of the hot-dog
   stand, the supermarket, the museum, the tour, the town, small talk, the clothes shop and the meeting; before, only the hotel desk and
   the bus), and a turn's number as written, heard in every earlier play, rests behind them. On the replay of lesson 54's export the
   exchanges heard again say thirteen number lines in six lessons, each with a value new to the learner (the museum's ticket «þrjú þúsund
   krónur», the friend «fjörutíu ára», the walk «svona fimmtán mínútur»; before, twelve lines, each the value as written), and no exchange
   says the same number line in two of the six. **#451's acceptance, restated for what a scene says:** no exchange's number line in two of
   five lessons (met), and no remark over three feedbacks that numbers repeat or come from one situation (lessons 53–55 had none; lesson 55
   played #534: the tour desk's booking number and the meeting's hour each with a value other than the written one).
   «No number word in more than two of five lessons» is dropped as a count: the reviews and the number choice say the forms of 1–4 by
   their own schedule, in every lesson. The issue is closed (owner, 2026-11-12); what reopens it is below.
4. **The learner's own details (#428)** in what they say about themselves, in place of fictional ones.
5. **The listening pool's variety (#339)** and **a fluent speaker's review of the most-heard exchanges (#209)**.

**This round:** after lesson 77, one behaviour PR: the long run's step 21 (#692). Lesson 77 was «right», the first built with #677 and #679. Its remark
is in the family `instruction-voice` (lessons 64 and 76 before it): the new instruction, «Hvaða númer?», again sounded a little over the top. It waits for
the owner's choice on #678 (a retake by ear, or a prompt of its own for question lines); #689 (#631) is the other behaviour PR open before lesson 78.

## Now (updated 2026-12-05, after lesson 77), in order

The remarks' half of each round (LD §9 "Governance"): each remark ranked by how often its cause recurs on the replay of the latest export and
what a fix costs. The latest export is lesson 77's; the next lesson is 78. Lessons 56–69, 71, 73, 76 and 77 were rated «right», lessons 70, 72, 74 and 75 «light».
1. **A question in the instructions' voice (`instruction-voice`, lessons 64, 76 and 77).** Each instruction line is one request to the realtime voice
   (#563), and a take is checked for its words, not its tone. **Built (#679):** a line of several sentences is said one sentence at a time. Lesson 77,
   the first with it, said the needs as a question then the taught clip «Hlustaðu og segðu það.», and taught «Hvaða númer?», a bare question; the learner
   heard the new instruction as «a little» over the top again (lesson 76: «far too»). Every line remarked in lessons 76 and 77 is a question; no statement
   or command has been since lesson 64. Lesson 78 teaches «Hvað er hitinn?» on the replay, and the needs' questions play in most lessons. **Next:** the
   owner's choice on #678: a retake by ear of the five question clips (`tools/takes.py`), or a prompt of its own for question lines, which makes only
   those clips again (recommended as the next remark PR, with a retake of «Hvað er hitinn?» before lesson 78 if there is time).
2. **New material ahead of its scene (#579, #327, H4, H5).** Lesson 77 played the pharmacy's first level with none of its 12 new items inside it: they were
   the tour desk's lines (#682), which no level plays. On the replay of its export the played level holds at most 1 new item in lessons 78–83, where the
   restaurant (#686), the pharmacy, the accident and the bus play. **Next:** a level for the tour desk's lines, and the public pool (A6), «Before the trip»
   item 1.
3. **An instruction taught as a line to say (`instruction-drill`, lesson 75).** **Built:** a taught instruction is one sentence (#669), introduced, then
   asked what it means by the written review, with no drill (#675). Lessons 76 and 77 taught «Hlustaðu og segðu það.» and «Hvaða númer?» so, with no
   remark on length or drill, and «Hlustaðu og segðu það.» was recalled from its meaning. **Next:** one more feedback read for an `instruction-drill` remark.
4. **Next-day recall and the «sooner» marks (H9, #579, #326).** Lesson 76's new items were recalled 5 of 6, «Láttu eins og þú sért heima hjá þér.»
   hesitated, and its «sooner» mark «Farðu úr skónum.» was recalled (in lessons 67, 68 and 71 every «sooner» mark failed its first night). Lesson 77 was
   «right» at a target of 10, 7 of its 38 askable due items not fitted, and marked «sooner» «Ég vil fara í hvalaskoðun.» and «Er þetta þess virði?» (to
   remember them), both already at the heavy dose. **Next:** lesson 77's recall; #518's heavy dose by the learner's mark stays a design choice for the owner.

**Alongside:** English read as the Icelandic's words (`meaning-gloss`, lessons 67–70 and 72–74): none in lessons 75–77, and #659's «I go out for a walk.» played twice in 76; the other 21 literals wait for the owner's choice on #657. the catch task in an urgent scene (#599, #603, #604): «Mér er illt í fætinum.» was recalled at its second ask; the accident's second level plays in lesson 79 on the replay of lesson 75's export. A bracket said aloud (#667, precision): «This is my friend (male).», said in lesson 77 with no remark. Practice by what is hard in an item (#518, #439, G11): lesson 60's two heavy-dose items were hesitated and not recalled, lesson 59's 2 of 7 recalled; the dose alone does not hold them, and #579 reads it with the pace. A conversation once (#519): lessons 54–61 had four to eight conversations and no remark on their number, eight feedbacks. Hard to hear (#447): «Ég missti af strætó.» and «Hafið þið laust herbergi?», reported after lesson 59, were not recalled the next day and recalled at their next ask. The listening pool's sameness (#339): none of lesson 56's, 57's or 58's pick-outs was on a line heard in the three lessons before (0 of 8, 0 of 6, 0 of 6; lesson 55: 3 of 4). None of lesson 73's 6 pick-outs was on a line heard in the three lessons before; on the replay of its export lessons 74–80 have 0–3 of 5–12 each (3 of 12 in lesson 76, the most pick-outs). The town names as dative fillers, left unfitted in lessons 53–55, were fitted in 56 and 57. The same exchange heard lesson after lesson (#483): the other learner's next feedback, and the learner's own line that varies in use («Áttu {item}?», #336). Long parts that do not stick (#469's family): read the next-day recall of «við hliðina á bankanum» and «hinum megin við götuna»
before adding practice. Scene coherence (#327): lesson 50 said four of its six new items as turns of the played exchange, lesson 51 none of its
ten (its exchange was a level played again). The note's pieces (#481) have not played yet. A silent clip taken as cut off (#503) is built; «vettlinga», whose syllable «lin» it was found on, has not played since.

**Longer term:** the long run above holds the order; what is not in it waits there as an issue. Remaining after its five: understanding a partner's prompt, not only saying the reply (#327, #265, #464); expressions usable in exchanges (#327, #265); winter and safety scenes (#142), as one bounded batch.

**The long run alongside:** #327, one scene at a time for the new material the path brings, each a data PR of authored
Icelandic (candidates until native-checked). The town (asking the way), small talk (getting to know someone) and the
clothes shop (what you need, the price, trying it on) are written: on the replay of the lesson-30 export the day's new
lines are said in the played exchange in lessons 30–35 (17; before the town, 0 in nine lessons). The goal of the played
level is said after the opening, and the closing ends on the level's lines in the order of its turns. The town has a third
level for the way itself, and small talk a third and fourth; the batch for lessons 41–50 (#432) added arranging to meet and
the weather, and more levels for the town, small talk and the clothes shop (item 3). #451 step 2 added the bus, the hotel desk and the
weather's second and third levels (#511, #512). **The batch after lesson 58:** on the replay of its export the learner had three levels
left (lessons 59–61), and from lesson 62 the lesson's exchange was one already played (the supermarket's third level in 18 of the lessons
62–96). Written: the hotel's levels 3–6 (a room for a night, breakfast and Wi-Fi, a lost key and a cold room, the last morning), a missed
bus (the town's sixth), the path's ice and early dark (the tour's sixth, with #142's lines), the family (small talk's sixth and seventh),
and two themes of Tier C's emergency basics, the pharmacy and an accident, played for a learner whose trip profile boosts C4. A new level
plays in every lesson to 69 (to 73 with C4 boosted). The day's new items are turns of it in two to four of those lessons only: what a
later level wants is taught before its lesson, as the rest of a day's pace. On the replay of lesson 66's export the ranked levels run out
after lesson 69, and the pharmacy and the accident (C4) never play on this path. A waiting level's items kept for its lesson was built and
checked (lesson 66) and is not merged: it reached only small talk's seventh level, and on a 15-minute course it brought back levels heard again
lesson after lesson (#579). The owner chose to play the C4 scenes once their lines are taught (#592). **Next:** the next batch from
the next export (a taxi, daily life).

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
- **The long run, step by step:** LD §8.
- **Decisions already made:** LD §9. Do not reopen without new evidence.
