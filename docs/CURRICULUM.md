# Curriculum file format

A curriculum is one TOML file — or a directory of them, merged in filename
order, which is how the large Icelandic course is organised
(`curricula/is-en/00-curriculum.toml` carries the metadata, `01-…` to `26-…`
carry the modules). It holds metadata, an ordered list of `[[items]]`, and
optional `[[dialogues]]`. `audiolesson validate <file-or-dir>` checks it,
including duplicate ids and duplicate targets across modules.

```toml
[curriculum]
name = "French A1 — café, street, hotel"
target_lang = "fr"     # what is being learned (voice / speech-rate language code)
known_lang = "en"      # the learner's language; needs audiolesson/phrasing/<known_lang>.toml
level = "A1"           # default pause level for a new learner
retired_commands = []  # optional: ids of instruction items renamed or removed; `audiolesson instructions` still lists them (site_update_notifier#291)
```

### Unknown-word pointers (#248)

A partner line's `word_glosses` may include an authored `pointer = { en, ja }`.
The pointer names the unknown word through the understood part of the line,
without supplying the target word or its gloss. It is preferred when present;
otherwise the cue masks one unique occurrence of the gloss in the line's
`meaning` / `meaning_ja` with "something" / "何か". Validation requires one
of these cues in each language for canonical lines, variants and `listen` lines.

The answer is one question, «Hvað þýðir {word}?», rather than a bare word
followed by «Hvað þýðir þetta?». The repair phrase must already be sayable;
hearing the unknown word does not add it to learned items or the review.

### Nouns and their forms (#270, the pilot)

A noun is one entry; each of its forms is an item, so the learner's state stays per form. A vocab item that is a form of a noun carries:

```toml
noun = "kaka"        # the noun this item is a form of
form = "acc"         # which form: nom, acc, dat, nom_def, pl …
noun_base = "kaka"   # the basic word, when no item carries it and it differs from the form
gender = "fem"       # masc | fem | neut; required, the same for every form of a noun
```

Item ids do not change when a word is grouped, so a learner file and a review queue written before it keep resolving (`Curriculum.noun_form(id)` → `(noun, form)`).
A form that differs from its `noun_base`, or from a form of the noun the learner has met, is named once against it when it is introduced in its frame («This word is in it: köku. In this sentence the word changes. The basic word is: kaka.»; «bankanum. You know it as: bankinn.»). A construction may say why the form changes after it: `form_reason` / `form_reason_ja` («This form comes after «leita að».»), said once a lesson after that contrast. It names the words that decide, never the translation; «…» spans are said by the Icelandic voice. `validate` rejects it on anything but a construction with a slot. A phrase or a chunk whose noun has no item of its own names it too (#439 step 3): `form_base` is the noun's basic word, `form_word` the word of the target that changed (omitted when the target is one word), `form_reason` / `form_reason_ja` which form it is and what decides it («Á nafninu Yuki.»: `form_word = "nafninu"`, `form_base = "nafn"`; «á mánudaginn»: `form_base = "mánudagur"`). The introduction says «nafninu is a form of nafn.» before the first retrieval, then the reason, once a lesson for the same reason. In a reason, «…» marks Icelandic only: it is said in the Icelandic voice.

A phrase whose word takes another form than its basic word may point that form to an anchor frame (#548 step 2): `like = { "reikninginn" = "um" }`, one of `um`, `frá`, `til` (`content.CASE_FRAMES`). The frames are one noun with the small word in front changed, in `frames/anchors.toml` («Hér er bankinn / um bankann / frá bankanum / til bankans», with `lead` and each frame's `meaning`, glossed `_ja`). The pointer is the form's look-alike, not its reason: «á íslensku» points to `frá`, «tala íslensku» to `um`. Nothing is said in the lesson; `plan.json`'s `case_frames` carries the anchors and the day's new items' pointers, for the bot's card. A form its verb sets, which no frame explains («Fluginu er seinkað.», «Mér líður illa.»), has instead one line for the card, `form_why` / `form_why_ja`, naming its words in «…» (««seinka», to delay, puts what is delayed in this form: «flugið» becomes «fluginu».»); `plan.json`'s `case_frames` carries it as `why`. `validate` rejects a `like` whose word is not in the target or whose frame is not one of the three. A `form_why` must be a phrase's and name a word in «…».

A phrase or a word whose own words differ from its meaning may carry them as `literal` / `literal_ja` (#627: «Ég hef það gott.» `meaning = "I'm doing well."`, `literal = "I have it good."`). It is authored, never built from the words' glosses, and stays a candidate until a fluent reader checks it (#209). The introduction says it once after the first model («Word for word, that is: …», ja «直訳すると「…」です。»); the written review's question carries it as `literal` beside its answer, for the bot to show with the answer, not before it (every question carries the field, worked out afresh: "" for a longer answer or an item with none, so the bot drops a stored one). A Japanese lesson says only `literal_ja`, never the English one. `validate` rejects a `literal` on a pattern, or one that repeats the meaning, and lists the candidates: the phrases and words whose English meaning says «is» / «I'm», «my» / «your» or «not» where the Icelandic has no form of «vera», no possessive and no «ekki» (`audiolesson/literal.py`).
Items another could be mistaken for share a `look_alike` group (#657, the owner: «I need the literal hint when there is more than one possible similar answer»: «Ég hef það gott.», «Ég er í lagi.», «Mér líður illa.» are `how_i_am`). Their `literal` gives the Icelandic's words in its order, one plain gloss each, leaving out what a gloss would only add (a case, an ending, a pronoun inside the verb), so the hint tells the look-alikes apart (the owner: «Mér líður illa.» → «Me feel bad.», ja 「私・感じる・悪い。」; «Hvernig hefurðu það?» → «How have-you it?», 「どう・持つ・それ？」). While the learner knows another item of its group, an item with a `literal` is asked with it after the cue, in the lesson («Word order: …», ja «語順はこうなります。「…」», `Builder._look_alike_hint`) and in the written review's question («…\nWord order: …», ja «…\n語順：…», `review_wording.look_alike_prompt`; not when the partner's line it answers is shown, which decides it). `validate` rejects a group of one. `tests/test_look_alike.py`.
`validate` rejects a noun without a form or a gender, two items for one form, forms that disagree about the gender, and a base equal to the form.

**All the nouns (#270 step 1).** Every vocab item with a case tag (`nom_*`, `acc_*`, `dat_*`) is a form of a noun: `noun`, `form` and `gender`, 191 items added to the pilot's. The form names are `nom`, `acc`, `dat`, the article forms `nom_def`, `acc_def`, `dat_def`, and the plural forms `pl`, `acc_pl`, `dat_pl`, `pl_def`; the form's case must be one of the item's tag cases (a test). Items whose forms are different words keep their ids and are grouped by `noun` («bíll» `nom` / «bíl» `acc`, «kaffi» `acc` / «kaffið» `acc_def`, «lykill» `acc` / «lykillinn» `nom_def`); a form not in the data is not yet taught, and nothing derives one (#171). Not nouns, on purpose: «latte», «sushi», «pasta» (borrowed, no gender asserted) and the dative of «Tókýó» and «Ósaka». The genders and forms are authored Icelandic: candidates until native-checked (#209). The planner's admission rule (a known noun whose only frame is unmet brings that frame forward) reads `Item.noun`, so it now covers these nouns; on a 70-lesson simulation the lessons are unchanged until lesson 61. `tests/test_noun_entries.py`.

### Contrasts: one noun in two forms, and what changes it (#548)

`[[contrasts]]` (`curricula/is-en/29-contrasts.toml`) sets a noun's forms side by side in the noun choice's place, with what changes the form said
in the learner's language and no grammatical term (the owner, 2026-11-16: «going there and being there change the form»; not «accusative»,
«dative»):

```toml
[[contrasts]]
id = "hotel_going_being"
by = "meaning"               # meaning (going there / being there) | word (the verb or preposition before it)
lead = "Going there and being there: the word changes."   # lead_ja …; «…» spans are said by the Icelandic voice
requires = ["hotelid", "hotelinu", "fyrir_framan_hotelid", "eg_fer"]   # all met and not failing before it plays

[[contrasts.lines]]
target = "Ég fer á hótelið."   # each line has the noun in another form
word = "hótelið"
ask = "Where are you going?"   # ask_ja …: asks for the line by its meaning, never «How do you say»
answer = "Á hótelið."          # holds `word`
like = "fyrir_framan_hotelid"  # optional: an item whose sentence has the same form or the same deciding word, said «Like «fyrir framan hótelið».»
```

The lesson says the lead, each line and the sentence it is like (a single-word form is linked through the sentence it was taught in), then asks
each line by its question in another order. A noun a contrast sets is not set again from its frames (#539). `validate` rejects a contrast with fewer
than two lines, two lines with the same word, a word missing from its line or answer, a line without a question, an unknown `by` and an unknown
item. The sentences are made of words the learner knows; the ones the course does not hold elsewhere are candidates until native-checked (#209).

## Items

Listed in the default order of introduction. The planner keeps this order but
skips anything whose `prereqs` the learner does not know yet.

| field | kinds | meaning |
|-------|-------|---------|
| `id` | all | unique, `snake_case`; used in learner state and `report --failed` |
| `kind` | all | `vocab`, `phrase`, `construction`, `transform` |
| `target` | all | the target-language text spoken by the native voice |
| `meaning` | all | known-language gloss the instructor reads out. It is also the cue «How do you say: …», so two different answers never share one: «It's raining.» is «Það rignir.», and the weather pattern's «Það er rigning.» says «It's rainy.» (lesson 47). `validate` fails for a meaning, in any of the file's languages, that two sentences share: two fixed sentences, or a fixed sentence and one a pattern makes with one fill varied. Say what tells them apart in the meaning («Do you have an umbrella with you?» against the shop's «Do you have an umbrella?»), or leave the fill out of the pattern (`exclude_fills`: «Ég kem núna.» is «Ég er að koma!») |
| `difficulty` | all | 1–5; ≥4 (or ≥5 words, or `chunks`, or a single word with 3+ syllables) triggers backward build; lengthens pauses |
| `topics` | all | free tags for `--topics`; first topic is used for interleaving |
| `tags` | vocab | which construction slots accept this item (e.g. `orderable`, `place`) |
| `prereqs` | all | ids that must be *learned* first (`knows()`: two recalls on or after a due date, not just within one lesson), unless the prerequisite is chosen in the same lesson's selection, or is only a filler of the construction's own slot and that slot has two other known fillers (#180: the pattern is usable without it); a part that is met but not yet known makes the whole wait several days. When an item teaches a word or phrase that sits inside another item's text and is taught after it, choose per case (H6: a chunk first, then the part taken out of it, is a legitimate order; what the learner objected to is a part presented as *something new* after they already had it): (a) the part first, via `prereqs`, when it is high-value on its own (question words, as «Hvenær?» before «Hvenær leggjum við af stað?», #29); or (b) the chunk first, with the part introduced as taken out of the known phrase (a milestone note: "you already know it from …"). `validate --parts` lists the pairs as a prompt for that choice, not a count to bring to zero |
| `components` | all | ids this item is built from (documentation for now) |
| `situation` | phrase, construction | known-language cue for the *situation* stage, spoken as-is with nothing appended — end it with the actual instruction ("You walk into a bakery. Greet the baker."), not just a scene, so the prompt is complete on its own. A question put to a person names them after «ask» ("Ask her if she's Icelandic.", "Ask the receptionist if she speaks English."): with no one named, "Ask if she's Icelandic." reads as a question about her («Er hún íslensk?»), and the pronoun gives the form the answer takes («íslensk»). A question about someone else names who it is about ("Ask what the girl is called."). `validate` fails for an instruction to ask with no one after «ask» and a person in the question, in situations, scene cues, dialogue cues and theme cues (lesson 44) |
| `situations` | phrase, construction | alternative `situation` cues for the same target, glossed per-language the same way (`situations_ja`, …); when given, the planner rotates through them round-robin on the item's total exposures so far, so a high-repeat item's spaced reviews don't all replay the identical wording — overrides `situation` when non-empty |
| `chunks` | vocab, phrase | explicit backward-build pieces, shortest first, last = full target — overrides the automatic word split (a single word is never split automatically) |
| `alternatives` | all | other acceptable answers; past the hint stages one is sometimes offered, once a lesson ("You could also say …"), and the written review shows them beside the answer (`plan.json` `review[].also`, `questions`' `also`: `review_wholes.also_answers`; 2026-11-26: a right line the review did not show was marked wrong). Give one wherever a cue admits two right lines («Mig vantar símkort.» / «Ég þarf símkort.»). A construction's take its slots and are filled as the sentence just answered was: `"Hún er {hour}."` after «Klukkan er tólf.» → «Hún er tólf.» (validated: the target's slots, no other) |
| `pronunciation_notes` | all | printed once in the transcript, under the first exercise on that item; not spoken, and not per-language glossed (always shown as written, regardless of `--known`) |
| `slots` | construction | `{ slot = "tag" }`; `target` must contain `{slot}`, and `meaning` `{slot}` or `{slot:form}` (see `meaning_forms`) |
| `example` | construction | `{ slot = "item_id" }` fill used when the pattern is introduced |
| `situation_fill` | construction | `{ slot = "item_id" }` fill(s) the `situation` names ("Ask her if she speaks English." → `{ language = "ensku" }`): any exercise narrating the situation (situation-stage recall, `connect()`) uses them; other stages still generate freely. The situation is only used once its bound fills are known (or introduced this lesson) — until then the item is practised at `meaning` and never paired in `connect()`, so a binding never forces an unlearned part. Required whenever the situation mentions one specific slot value; validated to name a real slot and an item carrying that slot's tag. Write a slot-independent situation instead when several fills fit |
| `meaning_forms` | vocab (slot fills) | `{ form = "gloss" }` alternative known-language renderings of `meaning`, glossed like it (`meaning_forms_ja`); a construction's `meaning` asks for one with `{slot:form}` — `"I'm {inf:ing}."` → "I'm going home.", `"{inf:te}もいいですか？"` → 「家に帰ってもいいですか？」. The target-language fill never changes. Validated: every possible fill of that slot must carry the form. The form named `in_sentence` is special: a construction's plain `{slot}` uses it instead of `meaning`. So an isolated-recall disambiguator ("English (the language)") stays out of sentence prompts ("Do you speak English?"). A bracketed `meaning` also needs `meaning_spoken` (next row) |
| `meaning_spoken` | any | what the instructor says when naming the item alone ("Say: …", intro, cloze, hint) and, for a construction, in every generated prompt. `meaning` stays the written gloss: "eggs (after 'allergic to')" → "eggs, as in: I'm allergic to eggs", "the hotel (dative)" → "the hotel, in the dative" (#544: a form several frames take is glossed by its case), "Are you {state}? (to a woman)" → "to a woman: Are you {state}?", 「本（〜は・〜が）」→「本が」. Per language (`meaning_spoken_ja`); a glossed meaning never takes another language's spoken form. Validated: whatever is spoken (this, or `meaning` without it) has no brackets or 〜, and a construction's keeps its slots |
| `partner_cue`, `partner_cue_after` | phrase | a partner line spoken between item `partner_cue_after` (A) and this item (B) when `connect()` pairs them in that order |
| `partner_cue_setup` / `partner_cue_meaning` / `partner_cue_situation` | phrase | required with `partner_cue`, glossed per language: the bridge as **one scene**. The setup replaces A's standalone situation (shared place, roles, reason; asks for A), the meaning glosses the partner line on the learner's first two hearings of that bridge, and the situation replaces B's own (same scene, names the partner's move) |
| `context` | phrase, vocab | a short sentence in the known language the word is said in («This is good.» for «gott»; `context_ja`). The recall prompts after the introduction say «Say: good, as in: This is good.», so the answer is the form that sentence needs and not any form of the word's family (gott, góður, góðan…); the introduction keeps its own wording. Use the frame of a construction the learner has, with the case the word takes in it |
| `exclude_fills` | construction | item ids its generated sentences never take although their tag fits a slot. Write the scene check's `false` in `[scenes.<pattern>]` instead (below), so every verdict on a pattern's sentences is in one place; the field stays for a curriculum without it. Authored fills (`example`, `situation_fill`, `instance_fill`) are still used. `validate` fails for an id that is not an item with a tag of one of the construction's slots |
| `reflexive` | vocab, phrase (slot fills) | `true` for a fill whose pronoun refers back to the subject («hvíla mig», rest myself): said by the learner about themself, so it goes only into a template whose subject is «ég» («Ég vil hvíla mig.»). The other person's form («hvíla þig») is not taught, so a sentence that speaks to them is not made |
| `addressee` | construction | its templates whose subject is the person spoken to, by form: `"plain"` («Viltu {inf}?»), `"negative"`, `"question"` («Ætlarðu að {inf}?» of «Ég ætla að {inf}.»). A `reflexive` fill never goes into them. Write it on every pattern a reflexive fill's tag reaches, and on every pattern whose fill has a man's form and agrees with the person spoken to («Ertu {state}?», to a woman): the lesson and the review name no speaker's form for it, the meaning names who is asked |
| `information_probes` | construction | what a listener can pick out of a sentence of the pattern (#248, concept 2): a list of `{ kind, answer, meanings }`. `kind` is `price`, `time`, `count`, `place`, `duration`, `number` (a number used as a name: a room, a bus, a code) or `temperature`; `answer` is the part of the sentence that carries the information, written with the construction's slots («{count} þúsund krónur»); `meanings` has `en` and `ja`, holding the same slots. The second half's *pick out* exercise asks for it. Never inferred from a slot's name: «Hvenær opnar {place}?» has no time in it. `validate` fails a probe that names no slot of the construction or lacks a language |
| `set_reply` | phrase | `true` for a set reply (a thanks, a yes, a no: «Takk.», «Já, takk.»): once learned, a line made only of such items, two words at most, is voiced rather than asked in an exchange played again (#416). Never on a line that does the scene's work |
| `sounds_familiar` | vocab | `true` for a loanword or a name said much as in English or Japanese («latte», «Tókýó»): no slow, split model whatever its letters; it takes no `syllables` (lesson 35) |
| `syllables` | vocab | a one-word target cut into syllables, authored (#212); joined it must make the target. Spoken slowly one by one at the introduction of a hard-to-say word |
| `counts` | phrase, vocab of two words or more, construction | the noun (an item's `noun` key) that a form of 1–4 in the line agrees with (#439 step 1b): `counts = "midi"` on «{count} miða, takk.», `counts = "barn"` on «Ég á tvö börn.», `counts = "nott"` on «fyrir tvær nætur». A phrase's form, or every filler of a one-slot construction that is a form of 1–4, must be that number's form for the noun's gender (`numbers.FORMS`), else the load fails; leave it off a line whose number counts something unsaid («Tvo kaffi, takk.»: «bolla»). The lines that carry it are the ones a lesson sets side by side, one number in nouns of different genders, so the form is said as the noun's choice |
| `said_of`, `said_of_meaning` | phrase with `target_m` | the line's word said of him and of her (#439 step 2): `said_of = { m = "Hann er svangur.", f = "Hún er svöng." }` on «Ég er svöng.», with `said_of_meaning = { m = "He's hungry.", f = "She's hungry." }` and `said_of_meaning_ja`. The line for him starts with «Hann» and says the word `target_m` changes, the line for her starts with «Hún» and says that word of `target`, else the load fails. A lesson sets the two side by side, so the form is said as the choice of the person talked about, not only the speaker's |
| `subjects_base`, `subjects`, `subjects_meaning`, `subject_verbs` | phrase, construction | a sentence the learner says with «ég», said with other subjects (#528 step 1): `subjects_base` the «ég» sentence («Ég fer á morgun.»; for a pattern, one of its sentences), `subjects` the same sentence for `we` / `she` / `he` / `you` / `they` (two or more; each opens with its pronoun), `subjects_meaning` (per language) what each means, `subject_verbs` the verb's form for `i` and for each subject. A lesson plays one such sentence with two of its subjects, names each verb form and asks each. |
| `command` | phrase | the instructor's instruction this phrase says in the target language, by its phrasing key (`content.COMMAND_KEYS`: `repeat`, `listen`, `slowly`, `pick_out_again`, `natural`, `pick_out_answer`, `listening_back`, `conversation_back`, `dialogue_start`, `say_frame`, `how_say_frame`, `cloze_frame`, `new_frame`, `number_choice_say`, `form_back`, `aside`, `aside_end`, `embed_part_words`, `build_up_lead`, `embed_part`, `from_known`, `listening_intro_known`, `pick_out_need_duration`, `pick_out_need_price`, `pick_out_need_number`, `pick_out_need_time`, `pick_out_need_temperature`, `hint_frame`, `listening_line`, `recombine_vocab_again_lead`, `dialogue_start_part`, `conversation_part_back`, `contrast_answer`, `final_block`, `lesson_goal_lead`, `pick_out_need_listen`, `need_question_number`, `need_question_temperature`, `catch_told_he`, `catch_told_she`, `lesson_goal_form_lead`, `closing_form_work`, `dialogue_start_another`, `recombine_turn_lead`, `recombine_build_lead`, `form_work_subjects`, `speak_as_m_lead`, `speak_as_f_lead`, `number_choice_intro`, `contrast_intro`, `subjects_intro`, `subject_verb`, `with_word`, `form_becomes`, `noun_choice_form`, `connect_next`, `embed_known`, `contrast_like`; #429): «Endurtaktu.» has `command = "repeat"`. The planner teaches one such phrase a lesson, first, once the learner has completed `PlanConfig.commands_from` lessons; from then on every «Repeat.» is said as «Endurtaktu.» in the second native voice, with «Repeat.» after it in the lesson that teaches it and the next (owner, after lesson 56: no complaint is understanding, and feedback comes only after a lesson), and again after a failure. The load fails on another key. Its `meaning` names it an instruction and gives its own words (`meaning = 'the instruction "How do you say"'`, `meaning_ja = "指示の「何と言いますか」"`), so a cue that asks it is not read as a second frame (#583), and the written review, which asks what it means, takes those words as its answer (#666); the English line it replaces (`phrasing/en.toml`, `ja.toml`) says the same words («Say each sentence.» for «Segðu hverja setningu.»), so the cue the learner answers from and the line said where the lesson teaches it agree (lessons 67, 68); where the learner's language needs other words (a pick-out's need asks for the answer first, «Listen, then answer: How much does this cost?», #409), an aside in `90-notes.toml` says the phrase literally. Said aloud, `meaning_spoken` puts the label first and a colon before the words (`meaning_spoken = "An instruction: Say each sentence"`, `meaning_spoken_ja = "指示：それぞれの文を言ってください"`): quotation marks are not heard (the owner, 2026-11-26). A taught instruction is one sentence (lesson 75's remark: «too long, split it»): one of several names its sentences in `made_of` (item ids, in order: an instruction taught alone, such as «Hlustaðu og segðu það.», or a line the learner has, such as «Hvað kostar þetta?»; its target is theirs joined by a space, and `validate` fails on a several-sentence instruction without it); it is never taught whole, is said once each is had, and has the English after it while a part taught alone does. `curricula/is-en/28-instructions.toml` holds them |
| `word_syllables` | phrase, vocab of two words or more | the hard words of a phrase (or of a vocab item of two words or more, «í fyrramálið»: #439 step 4) cut into syllables, authored (#337): `word_syllables = { vegurinn = ["veg", "ur", "inn"] }` (a non-ASCII word is a quoted key). Each word is a word of the target, the pieces join to it exactly and keep a cluster whole. Said slowly in pieces once at the phrase's introduction, and again before the practice of a phrase the learner reported hard. A split is authored, never guessed (a rule matched half of the authored splits, which follow a word's parts: «flug·völl·ur·inn»); `validate` lists the words of four syllables or more inside items of two words or more that have none |
| `slows_partner` | phrase | saying it makes the partner slow down (#261): the partner's next line is spoken word by word with gaps |
| `instance_of`, `instance_fill` | phrase | a fixed phrase that is one instance of a pattern (#192): the construction and the fills that make it, one per slot: `instance_of = "count_mida_takk"`, `instance_fill = { count = "thrja_acc" }` for «Þrjá miða, takk.». `validate` fails unless the pattern with those fills says the phrase's `target` exactly. Once the pattern is known, the phrase's later practice in a lesson (past `max_sentence_utterances`) is another sentence of the pattern with other fillers, credited to the pattern and its fillers and never to the phrase. A phrase that is *new* while the pattern and every filler are known (`knows()`) is not introduced: it is played once as a sentence of the pattern and asked the next day (`pattern_instances` in `plan.json`) |
| `variant_of` | phrase, vocab | the item this one is a near form of: another case of a noun («bankanum» for «bankinn»), another gender of an adjective («góð» for «gott»), another gender of a number («tvær» for «tveir»). Items stay ordinary items, but the trip and course orders don't bring a variant in, and it never fills spare time (#218 b1): it comes in only when the theme's next level wants it (#201), or when an unmet item lists it as a prerequisite or a frame's slot needs it (#202). Name the form it varies, not another variant; the words must differ. Give it a `meaning` that tells it from its base ("good (of a man)", `meaning_forms.in_sentence` keeping sentence prompts plain). `validate` warns (it never fails) when the item and its base are not forms of one lemma in the BÍN cache (`curricula/<course>/bin/forms.json`, built by `tools/bin_lookup.py` from BÍN's downloaded data; #218 b2). |
| `refresh` | construction | a number of sentences, 1 to 5: once the learner **knows** the construction and it isn't open, that many sentences of it come in a lesson whose scene uses the construction (#238) as a light review, with the fillers changing (a sentence not heard this lesson, a form too once taught), spread over the lesson's time. Not a drill: for a pattern that is core to what a traveller says (asking permission, saying what you will do). A cheap one (every slot has known fillers, prerequisites known) is also taught ahead of the trip items, one a lesson, as if it were a trip item. The first lesson and a failed construction get the usual practice instead. Set on «Má ég {inf}?», «Ég ætla að {inf}.», «Viltu {inf}?» (3 each) |
| `gender_forms`, and `agreement` with `fills` | vocab (adjective-like); construction | the forms of a word that follows the gender of the noun it is said of (#158): the item's stored target is the masculine form, `gender_forms = { fem = "blá", neut = "blátt" }` the others. A construction whose slot is such a word names its noun slot in `agreement = { colour = { from = "noun", fills = true } }`; the sentence takes the fill's form for the noun's gender («Bíllinn er blár.», «Bókin er blá.», «Húsið er blátt.»), and `validate` fails a fill that lacks a form for a gender its noun slot can take. Without it a slot takes the stored target verbatim (there is no morphology engine), so a construction must not put such a word where its verb or noun asks for another case or gender |
| `negative`, `question` | construction | the construction's other forms, **authored** (never derived), each with the target template (`negative` / `question`) and its meaning (`negative_meaning` / `question_meaning`, with `_ja`): «Það er {weather}.» → «Það er ekki {weather}.» / «Er {weather}?»; «Ég vil {inf}.» → «Ég vil ekki {inf}.» / «Viltu {inf}?». The template uses the construction's slots (and the meaning its slots); an Icelandic `negative` contains «ekki»; a `question` ends with «?». A form that makes no sense for the construction is left out; a construction with `agreement` placeholders takes none. Generated sentences (recombination, sentence practice, substitution runs) may be a form, but only after the note that teaches it (`Note.teaches`) has been heard; the recall cue is the meaning («Say: I don't want to sleep.»). Where a form's gloss depends on the fill's word class («寒くありません» / «雨ではありません»), the template names a `{slot:form}` and every fill carries it in `meaning_forms` (validated). Wordings are candidates for a native speaker (G10) |
| `prompt_by` | phrase | the item whose line the partner says to prompt this one («Hvaðan ert þú?» for «Ég er frá Japan.»). When the learner knows that line and it isn't open (#149), it is this item's situation cue, said in Icelandic by the partner with no English; when it was introduced this lesson, is met but not yet known, or is open, the line is the cue and what it means follows on its first two hearings in the lesson; when it was never met, the authored `situation` is narrated. «Reply.» frames a cue unless the exercise before was one. G12: a scaffold the learner no longer needs fades. A `situation` states the scene and the task, never what the learner has just said |
| `partner_cue_speaker` | phrase | who says `partner_cue`: `native_a` (voiced female in every profile) or `native_b` (male, the default). Match the scene's he/she; the learner's model answers in that exchange take the other voice. A test checks it against the narration |
| `target_m` | phrase, vocab | what a man says when the words follow the speaker's gender (`target` "Ég er sein.", `target_m` "Ég er seinn."). The introduction presents both; recalls alternate between them and announce which ("As a man: …"), in the matching voice, and every written review question names the form its answer expects; in an exchange the learner takes the voice opposite the partner and that form, announced, a theme level's line too (its `say_m`, `docs/TRAVEL-CANDO.md`). On a construction's fill («glöð» / «glaður») it makes the filled sentence gendered for that exercise; a fill with one form for both («einmana») has none |
| `instruction` | transform | known-language prompt, e.g. `"Make it negative:"` |
| `examples` | transform | ≥2 pairs `{ source, source_meaning, result, result_meaning }`; `source_m` / `result_m` give the man's form of a side whose words follow the speaker's gender (announced only when the learner's answer, `result`, changes). The result must not depend on anyone else whose gender the exercise leaves open: «Ég er þreytt. → Þú ert þreytt.» agrees with the unnamed listener, so it gets no `source_m` (listener agreement is not modelled) |
| `answers` | transform | `true` when each result answers its source (a question and its answer: «Hvað kostar kaffi?» → «Það kostar sex hundruð krónur.»). The pairs are introduced as «a question, and its answer» instead of «becomes», and `instruction` may name the answer as `{result_meaning}` («Answer: {result_meaning}»), so the examples can differ in what they answer (draft of lesson 52: every price answer was «þúsund krónur») |

### Kinds

- **vocab** — a word or fixed noun phrase. Climbs intro → meaning → recombine
  (placed inside a known construction whose slot tag matches one of its
  `tags`) → dialogue.
- **phrase** — a fixed sentence. Climbs intro → cloze → hinted → meaning →
  situation → dialogue.
- **construction** — a reusable pattern with slots. Introduced with the
  `example` fill plus a second known fill; later stages fill it with other
  known vocabulary to produce sentences the learner has never heard
  ("generative practice"). Slot fills use the vocab `target` verbatim, so tag
  only items that are grammatical in that slot (article, gender, number).
  A sentence that opens with a slot (`"{thing} virkar ekki."`) gets a capital
  first letter, so fills stay lowercase.
- **transform** — a grammatical operation shown by example pairs, then
  practised: the native voice says `source`, the learner produces `result`.

### The scene check: `[scenes.<pattern>]`

A pattern makes a sentence with every fill its slot's tag allows, and grammatical is not enough: the learner must be
able to picture someone saying it (LEARNING-DESIGN §9 "Good enough overall"). Each fill of a pattern gets one verdict,
all of them in `curricula/is-en/95-scenes.toml`:

```toml
[scenes.eg_nenni_ekki]
fara_ut = "It's raining hard, and your friend suggests a walk."  # a scene: the cue when the sentence is asked
sofa = false                                                      # no scene a traveller is in: never generated

[scenes.klukkan_er]
"*" = "Your friend asks what time it is."                         # the pattern's line: every fill without one of its own
```

A scene is one line in the course's primary language, describing where the sentence is said, not what to say: the
lesson adds «Say: {meaning}». For another learner language write `{ en = "…", ja = "…" }`; without a line in theirs a
learner gets the meaning alone. A verdict is on one fill. When the scene does not depend on the fill, write it once as
the pattern's line, `"*"`: a fill's own line or `false` overrides it, and every other fill takes it, a fill tagged later
included, without a review (LEARNING-DESIGN §9 "The scene check"), so write one only where no fill could change the scene. A sentence takes the line of its one fill that has one, else the pattern's line; in a
several-slot pattern, two fills with lines also give the pattern's line (a verdict is on a fill, not on a combination).
A fill with no verdict is still generated: `audiolesson validate` counts them and
`audiolesson scene-check CURRICULUM [--learner FILE] [--pattern ID] [--judged]` prints the sheet as TOML to fill in
(`docs/SCENE-REVIEW.md`).

## Dialogues

```toml
[[dialogues]]
id = "cafe_seat"
setting = "You are in a café. There is one free chair at a table where a woman is sitting."
topics = ["cafe", "social"]
requires = ["oui", "je_suis_en_vacances"]   # items the expect_text lines rely on
partner_speaker = "native_a"                # the woman: native_a is the female voice (default native_b, male); the learner's lines take the other voice
superseded_by = ["cafe:1"]                  # optional: theme levels that play this scene with varying partner lines; once one has played, the script does not return

  [[dialogues.turns]]
  opener = "Bonjour. Vous désirez ?"        # optional: partner speaks first
  opener_meaning = "Hello. What would you like?"
  cue = "Ask whether this seat is free."    # narrator, known language
  expect = "cette_place_est_libre"          # item id … or:
  # expect_text = "Oui, je suis en vacances."   literal line
  # expect_text_m = "…"                         its man's form, when the words follow the speaker's gender
  # expect_meaning = "Yes, I'm on holiday."
  partner = "Oui, bien sûr. Vous êtes d'où ?"
  partner_meaning = "Yes, of course. Where are you from?"
```

A turn may `expect` a construction when its cue names the fill:
`expect = "thad_kostar_big"` with `expect_fill = { count = "fimm" }` ("Tell him it
costs five thousand krónur.") speaks «Það kostar fimm þúsund krónur.», generated
from the known parts. `expect_fill` must bind **every** slot of the construction, and
the bound fills count as required items, so each spoken part is gated by #27's
durable-learning rule; nothing falls back to the worked example. Validation rejects an
unbound slot, a non-construction `expect`, an unknown slot, or an item that isn't a
fill for that slot.

A dialogue is eligible once every `expect` item, every `expect_fill` item and every
`requires` item is learned. It is replayed without pauses the second time it is practised. Items
that appear in a dialogue gain the *dialogue* stage at the top of their ladder.

## Several learner languages in one file

Any glossed field can carry per-language variants: `meaning_ja`,
`situation_ja`, `instruction_ja`, `source_meaning_ja` / `result_meaning_ja`
inside transform examples, `setting_ja`, `cue_ja`, `opener_meaning_ja`,
`partner_meaning_ja`, `expect_meaning_ja` on dialogues, `text_ja` on notes,
`name_ja` on the curriculum. `load_curriculum(path, known_lang="ja")` promotes
them; `audiolesson validate` reports coverage per language. Write the gloss
from the target-language text, not from the primary gloss — the point of
keeping them side by side is that each language gets the closest natural
rendering. `tools/gloss.py` inserts glosses from a JSON map keyed by id, so the
files stay reviewable line by line.

## Cultural asides

```toml
[[notes]]
id = "pylsa"
items = ["pylsu", "eina_pylsu_med_ollu"]   # play right after one of these
topics = ["food"]
text = "The Icelandic hot dog is mostly lamb, and 'með öllu' means …"
```

Notes are spoken by the instructor in the learner's language, never
required for the lesson, and rationed (about one per 12 minutes). Keep them
to two or three sentences, roughly 15–20 seconds of speech; the best ones
contrast the target culture with the learner's own. Whose own is a learner's
background, not the language they learn in: a note that compares with Japan or
says a Japanese word («ja:…») has `audience = "ja"` and a `text_plain`, the same
point with no comparison. A learner with `generate --background ja`, or taught in
Japanese, hears `text`; any other learner hears `text_plain` (`content.for_background`).
`validate` fails on such a note without an `audience`. Notes with no `items`
are general and only used as filler. As filler, a note with `items` plays only
once one of them has been met, or is at most `note_lookahead` (100) items
ahead, so a note is heard when its topic is near rather than spent in the
first lessons. A heard note may play again after `note_repeat_gap` (20)
lessons.

`items` says what a note is *related to* (and triggers it). When a note recommends
an expression for the learner to *say* ("Saying «ég er að læra íslensku» usually makes
them switch back"), list the item(s) that teach it in `requires`. The note will not
play until each one is learned or introduced earlier in the same lesson. A word the
note only mentions or illustrates («tölva», «Vínbúðin») needs no entry.

Wrap any target-language word or phrase mentioned inside `text`/`text_ja` in
`«...»` so it is actually spoken by the target-language voice instead of
read aloud by the instructor: `In «Góðan daginn», «góðan» is…`. A word in a
third language takes a language code, and optionally a native spelling for the
TTS after `|`: `«ja:sate|さて»` shows "sate" in the transcript and speaks さて.
Validation rejects unpaired or misordered `«`/`»`, and romanized Japanese left
outside a span (#219): an English-voice reading of "gochisōsama" is gibberish.
Two checks, both in `content.unmarked_japanese`: a word made only of Japanese
morae that also has a mark English rarely has (a macron, tsu/shi/chi/fu/ji, an
ending -masu/-desu/-shita, "gozai"), and `ROMAJI_DENIED`, known words that carry
no such mark (genkan, keigo, onsen…; add the next one a note tempts). The few
English lookalikes are `ROMAJI_ALLOWED`. The scan runs over a note's text, every
English field the glossing names (`_GLOSSED_ITEM`, `_GLOSSED_EXAMPLE`, `_GLOSSED_DIALOGUE`, `_GLOSSED_TURN`: items, their examples, dialogues and turns) and a theme's `scene_line` and `setting` and turn
`cue` and `meaning`; only a note can mark a span, so elsewhere reword. The
reading deck is not scanned («gufuba», from «gufubað», would be a false hit).

A note says what changes with words the learner knows, never a grammatical term: «dagur takes góðan, nótt takes góða», not
«masculine», «accusative» or «verb» (nor «男性名詞», «与格», «動詞»). The explanation with terms belongs in the bot's written text, not the audio
(the owner, 2026-11-20 and 2026-11-25; `tests/test_plain_notes.py` checks every note's `text`, `text_ja` and lead lines).

`milestone = true` marks an instructional note that shows a pattern
rather than an optional aside: it fires as soon as the learner has
met every id in `items`, before any plain aside, is never used as filler, and
is followed by two quick contrast recalls of its examples (from their
`situation`s, so give it at least three items that have one).
`transfer_items` lists items that apply the pattern to new words; once known,
the contrast recalls prefer them. They are never needed for the note to fire.

`teaches = "negative"` or `"question"` (#171) marks the note that teaches that form of
the constructions that carry it. It has no `items` and is not a milestone: it plays once the
learner knows two constructions that have the form (`forms_after_constructions`), the negative
first and the question in a later lesson, one a lesson, and is followed by the form on two known
constructions. Until it has been heard the form is not used in generated sentences. One note per
form.

`contrast = true` (#198) marks a note about the contrast between two forms of the same words in its `items` («heitur pottur» / «heiti potturinn»: the definite noun and the weak adjective). It plays once every one of its `items` has been met or was introduced earlier in the lesson, and it outranks the other asides on the same items in the notes cap. Write it as whole sentences with one inline «…» fragment each (`validate` advises), and for speech: no «the word for the» (quotes do not survive TTS); say what is done to the word («Icelandic adds an ending to the noun»). `parts = [["ur", "pottur"], ["inn", "urinn", "potturinn"], ["heitur", "heiti"]]` (any note) is said after the text, once, slowly, piece by piece, the learner repeating each piece, the last piece of a group being the whole form, said again at natural speed (the owner's decision on #198; lesson 46). One group is one build: a group of bare endings is followed by the word they end. `parts_lead` (and `parts_lead_ja`), one line per group, says before it what the group builds («First a hot tub, from its end.»), in the learner's language without a «…» fragment (one voice per line); the loader rejects a `parts_lead` whose length differs from `parts`.
## Languages with cases (Icelandic, German, Russian…)

Slot fills are inserted verbatim, so give each noun in the form the
construction needs and encode the case in the tag: `acc_orderable` for what
follows *Ég ætla að fá …*, `nom_place` for what follows *Hvar er …?*. A noun
that is needed in two cases is two vocab items (`supu` / `supa`) — or, if
the second use is rare, a phrase. Never tag a dictionary form into a slot that
takes an oblique case. See `curricula/is-en/03-cafe.toml` (`acc_orderable`) for the pattern.

A noun carries the tag of **every** pattern a person would plausibly say it in, so a new noun has
sentences to be practised in: a food or shop noun is `acc_orderable` («Ég ætla að fá …», «Mig langar í …»),
a shop good `acc_thing` («Áttu …?», «Ég þarf …») and a thing one asks the clerk for `acc_request`
(«Get ég fengið …?»). Judge it by whether the sentence is said at a counter: «Áttu ost?» and «Get ég
fengið mjólk?» are; «Áttu plokkfisk?» and «Get ég fengið humar?» are not, so the dishes are orderable only
(#171 C; a test pins the sets).

## Guidelines that make lessons good

- **Sequence from learner capabilities outward, not from individual phrases or
  dialogues** (issue #29). Decide the communicative goals, introduce high-value reusable
  material deliberately, then write phrases and dialogues from what has already been
  taught.
  - **Vocabulary and constructions.** A word or pattern that shows up constantly in real
    exchanges (`frábært`, `viltu`, `fara`) deserves an early item of its own, or a
    construction when the reusable unit is a pattern ("need to + infinitive"). If a
    natural dialogue line needs material that isn't taught yet, that is a sequencing gap:
    move the concept earlier or give it its own item. Don't patch it with a late
    prerequisite or a permanent translation. `audiolesson validate <dir>` prints an
    advisory report of this signal: words in dialogue lines whose earliest teaching item
    sits far past what the dialogue otherwise needs. A word that repeats across
    dialogues is a strong candidate. Token counts are one input, not proof of mastery.
  - **Grammatical dimensions** (case, gender, number, tense, person, mood, modality,
    agreement). Name the dimension once enough familiar examples make the contrast
    visible, using a `milestone` note (notice → name → discriminate). Then apply it to
    new words through a construction (`agreement`, `transfer_items`). Tell the learner a
    noun's gender before applying agreement to it. Only generate a form you can verify.
    `docs/AUDIT-29.md` tracks which dimensions are modeled.
- Introduce a construction right after (or together with) two things that fit
  its slot; the planner pulls one extra fill along automatically.
- Give every phrase a `situation` — it is the stage that makes recall
  communicative instead of translational.
- Keep `meaning` short and natural; it is read aloud as the prompt. The English voice guesses a word spelt the same in two tenses
  («I read.» came out as the past, #704): a line that says «read» in the present has an English entry in `RESPELL_FOR_SPEECH`.
- Add `chunks` by hand for phrases with liaison or elision where a naive
  word split would sound wrong.
- Before writing `pronunciation_notes` or a `RESPELL_FOR_SPEECH` override
  (`audiolesson/render/renderer.py`), read the *whole* dictionary entry for
  the word, not just the first result that matches what you already expect.
  A spelling can be a homograph with an unrelated etymology and a different
  pronunciation (Icelandic "halló" the Danish-loan greeting vs. an unrelated
  slang adjective spelled the same way — see `docs/history/sessions.md`, sessions 5–6).
  Citing the general spelling rule isn't the same as citing the specific
  word; if in doubt, check other words with the same risk (e.g. "bolli",
  "galli") before asserting how any of them sound.
- No real personal data. Names in examples are fictional.
