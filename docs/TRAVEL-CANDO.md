# Travel can-do list (issue #131)

The course's near-term outcome is travel readiness, not item counts:

- reading signs, shop words and place names, and enjoying it;
- greeting, shopping, ordering and paying, and handling simple conversation;
- showing respect for the people and the culture.

The scenarios that define it live in `curricula/is-en/cando/travel.toml`. It sits in a
subdirectory, so `load_curriculum` never reads it as a module. The planner's trip ordering
(#132) aims at these scenarios, and the scenario cards in the Discord review (#129) check
them.

## Tiers and milestones

Milestones are relative to departure, with one lesson a day:

| tier | meaning | items met by |
|---|---|---|
| A | must: greetings incl. the season's, thanks, supermarket, café, bar, public pool, staying in the conversation, excuse me / toilet, essential signs, place names | T−7 weeks |
| B | should: museum, day tours, small talk, taxi and bus, numbers by ear, winter talk and safety, the hotel desk | T−4 weeks |
| C | nice to have: place-name parts, holiday traditions, restaurant basics, emergencies, farewell | no milestone |

The default tiers suit a budget traveller: supermarket and café before restaurant.

## Scenario fields

| field | meaning |
|---|---|
| `id`, `tier`, `title`, `title_ja` | identity |
| `setting`, `success` | where it happens; an observable success criterion (what a scenario card checks) |
| `items` | curriculum ids the scenario needs. They are validated: an unknown id fails loading |
| `missing` | what the scenario needs that the curriculum lacks, pointing at the issue that adds it |
| `reading` | texts to read. They feed the reading track (#133) |
| `clerk_lines` | lines to understand. They feed the listening track (#134) and the scenario cards. Wordings are candidates |
| `respect` | respect markers the scenario checks: `greet`, `thanks`, `farewell`, `stayed_icelandic`, `shower_rule`, … |

## Lesson themes (#149 1b-ii)

`curricula/is-en/cando/themes-NN-<id>.toml`, one file a theme in the order the lessons rank them (`audiolesson/themes.py` documents the format), hold the scenes a lesson can
consolidate: per theme (`scenario`: the can-do scenario it serves), levels of an exchange, each a list of `partner`
turns (with their meaning) and `you` turns (a cue, its `aim`/`aim_ja`: its part of the goal, said when the lesson leaves the line heard, #327; the model line, the `items` it needs, optional `alts`). A `you` line whose words
follow the speaker's gender (an item of it has a `target_m`) carries its man's form, `say_m` («Afsakið, ég er týnd.» / «Afsakið, ég er
týndur.»): the learner's voice is the one opposite the partner's, the line is said in that voice's form, and the cue names it («As a
woman: …», owner after #381, as the review does, #375). `validate` checks every item and scenario, and that a gendered line has its
`say_m` and only such a line does. It also prints how many of the Tier A and B scenarios' `items` a `you` line says in some level of
a theme that serves a Tier A or B scenario, naming the scenarios none of whose items is said yet (#327), and warns about a theme whose
scenario is Tier C: `scenario_order` ranks it only when the trip profile boosts that scenario. Unranked, it never decides which new material
comes, and it is played once the learner can say its next level, after every ranked scenario at that level (`PlanConfig.play_unranked`,
#579): the course order teaches its lines for everyone, and a level plays in the lesson that teaches its lines. The
lesson picks one theme (`Planner.pick_theme`; H4 in docs/LEARNING-DESIGN.md) and plays
its exchange twice; `plan.json` names the theme and level. A partner line carries `variants`: one or two other wordings (how another clerk says
the same thing, #134) and, where it says a number, two other values (another price, time or length of a walk, #451: every number a partner says in an exchange has them, except a line that says the learner's own order back); the early (translated) play uses a variant; the late play says the line as written; the transcript marks the lines used. The wordings are
candidates for native-speaker correction. General content only: the private trip profile decides which
scenarios come first and never appears here.

A theme names its scene twice (#278): `setting` / `setting_ja` is a written synopsis (a list of places or of what happens) and is never spoken; `scene_line` / `scene_line_ja` (required, checked by `validate` like other narration) is the one sentence the narrator says to put the learner there («You're at a busy café.»). Speech uses only `scene_line`: a conversation's scene line, the scene heard again, and the lead-in of a pick-out or catch task from another theme. A level that happens elsewhere, or with someone the theme's line doesn't name, has its own `scene_line` / `scene_line_ja`, said in its place wherever the level or a line of it is played (#427: small talk's fourth level is a coffee with Anna, its fifth a coach ride). A level where the learner would act first, not stop to ask about a word (someone lies hurt, a call for help), is marked `urgent = true`: no catch task draws on its partner lines (#599; the accident's first level).

A partner line, or one of its variants, may carry `word_glosses = { word = { en, ja } }`: the meaning of a word in it
the learner may not know (#248). The second half's *catch the unknown word* exercise uses a line whose words hold exactly
one unknown word with a gloss; the learner asks «Hvað þýðir {word}?». A gloss is authored, never guessed
from the line's translation; `validate` fails a gloss whose word is not in the line.

A partner turn `{ who = "partner", repeat = true }` says again the partner line before it, as it was played (the variant
picked included), with no line of its own; after the learner asks to speak slower («Gætirðu talað hægar?», #261) it is said
word by word. `validate` fails a repeat with a line of its own or with no partner line before it.

## Coverage report

```sh
python -m audiolesson.cli validate curricula/is-en --known ja --cando [--lessons 84] [--paces 6,8,10]
```

For each simulated pace, the report takes a new learner through `--lessons` daily lessons,
presuming every retrieval succeeds. That is optimistic, because real pace is lower. It then
lists for each scenario:

- its items;
- the latest curriculum order among them;
- the items not met by the tier's milestone at each pace (`late at pace …`);
- what is still `missing`.

It takes a few seconds per pace.

## Reading deck (#133)

The audio never shows spelling, so reading is taught by cards in
`curricula/is-en/reading/deck.toml` (a subdirectory, so it is not a module). The stages
run in this order:

1. `letters`: the sounds, anchored in words the audio already taught.
2. `signs`: doors, pools, roads, holiday opening hours.
3. `shop`
4. `places`: well-known sights, with the parts they're made of.
5. `parts`: foss, jökull, vík, …

Each card has the text, a meaning in English and Japanese, a katakana `hint_ja` (IPA with a
Japanese note for a word whose sound katakana cannot write, `reading.kana_cannot_write`, #586), and
`parts` for compounds. A card listing several expressions with «·» may gloss each one in
`words` (`[[word, gloss], …]`, in the text's order). A `letters` card must: its `meaning`
is the spelling rule, so without `words` the words themselves would go unexplained. The
hint is an approximation: the Discord review's 🔊 plays the real pronunciation.

A `letters` card also names the letters or digraphs it teaches in `graphemes`, and `validate`
checks them: each must show in a listed word (a rule never goes without an example) and each
word must show one of them (a word never stands under a rule it doesn't illustrate). A card
once stated the rule for «au» under «Góða nótt · Sjáumst», where «sjáumst» is á + u.

`python -m audiolesson.cli reading curricula/is-en [--trip <profile>]` prints the deck as
JSON for the bot. With a profile, each of its `places` not already in the deck becomes a
card (`own: true`), built at run time and never stored.

Every can-do scenario's `reading` text is in the deck; a test pins this.

## Scenario cards (#129)

A scenario card is one scripted beat of a can-do scenario, for the Discord review. They
replace the GPT Voice role-play, which did not follow a script and whose transcripts did
not match what was said. Cards live in `curricula/is-en/cando/scenes.toml` (`load_cando`
reads only `[[scenarios]]`, so the files share the directory).

| field | meaning |
|---|---|
| `scenario` | the can-do scenario it belongs to (`A3`) |
| `kind` | `respond`: hear the partner, answer. `initiate`: no partner line, start the exchange. `repair`: a partner line beyond the learner; keep the conversation going |
| `situation`, `situation_ja` | the situation, shown as text before anything is heard |
| `partner`, `partner_meaning(_ja)` | the local's line: heard (🔊) before answering, shown with its meaning afterwards. Required for `respond` and `repair`, absent for `initiate` |
| `replies` | model replies, the first being the one `items` describes |
| `items` | curriculum items the first reply needs: the card is shown only once the learner has met them all |
| `note_ja`, `season` | an optional note; a seasonal card appears only for that trip-profile season |
| `level` | optional: the theme level whose goal the card asks, `"<theme>:<n>"` with `n` from 1 (`"cafe:2"`; #327) |

A partner line may go beyond the course: clerks say «Viltu poka?» whether or not the
lesson taught it, and the clerk-side lines (#134) are exactly what these cards practise.
Its meaning is revealed with the answer.

`validate` checks every card's items, scenario and `level` (a level that does not exist fails),
and that every Tier A scenario has a card; it lists the theme levels no card asks, as an
advisory. `python -m audiolesson.cli scenes curricula/is-en [--learner <learner.json>]
[--trip <profile>]` prints, as JSON, the cards the learner can take now: every item met,
the season applied. Each card comes with its scenario's tier and title.

## Trip ordering and the private profile (#132)

```sh
python -m audiolesson.cli generate … --trip <LESSON_ROOT>/<name>/trip.toml
python -m audiolesson.cli validate curricula/is-en --cando --trip <profile>
```

`--trip` puts the can-do items (`cando.priority_items`) ahead of the rest of the
curriculum:

- the profile's `boost` scenarios first, then every Tier A item, then every Tier B item;
- curriculum order within each group;
- each item brings its prereqs along, ahead of it;
- the existing arc rules still apply (a construction waits for two fills, and so on).

Without `--trip`, the order is unchanged. An empty profile gives the default A-then-B
ordering. The pace never depends on the departure date: lessons go on at the learner's pace
up to and through the trip, throttled only by what the learner reports.

**Seasonal content** follows the profile's `season`:

- A scenario with `season = "…"` applies only in that season.
- A scenario's `seasonal = { "<season>" = [ids] }` items are added only for that season.

With no profile, or no season, seasonal content is left out of the ordering and the report.
So holiday greetings are Tier A for a winter-holidays trip and nothing for a summer one.

Simulated at pace 6 over 84 daily lessons, the trip ordering (232 items; 236 for a
winter-holidays season) meets every Tier A item by lesson 35 and every Tier B item by
lesson 56, except «Hvenær er útritun?», which the trust check holds back (#631). Without it, both tiers miss
their milestone. The total reached stays about the same (~720 items).

A scenario's `items` hold what a traveller says or hears in its setting, not only the minimum its `success` names: the trip
ordering teaches nothing else first, and once a learner has met every Tier A and B item the curriculum order takes over (the
home, work and paperwork of living in Iceland). So the tour desk's questions are B2's, the thanks for a meal or a stay A2's, a
charger B7's, and Tier C's lines for a traveller (the New Year greeting, «Takk fyrir mig», «Góða ferð!», «Hverju mælir þú
með?», place-name parts seen on a tour) are in the A or B scenario whose setting they are said in, as well as in their own.

Profile keys, all optional:

- `departure`: a date. It sets the horizon of `validate --cando --trip` when `--lessons` is
  not given.
- `boost`: scenario ids.
- `places`: the learner's own place names, for the reading track (#133).
- `season`: which seasonal content applies.

## Privacy

Personal trip details are never written here, in issues, or in exports: dates, itinerary,
lodging, and how the scenarios are weighted. They belong in a private profile next to the
learner file on the machine that generates lessons (#132).

- `generate` prints only that a trip ordering is in use, and how many items it holds.
- `plan.json` records only that count (`priority_items`).
- A lesson record may keep the profile's sha256 (`TripProfile.digest`) and nothing else.
- Tests check that no date appears in the scenario files, and that the profile's places,
  date and boost ids never reach the output or the plan.
