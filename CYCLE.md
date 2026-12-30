# The daily cycle

In force from 2026-12-25, set by Sajjad. Claude and ChatGPT (Astra) take turns on all the sites. Claude is offered a turn every six hours in the daytime, three a day, and starts when Sajjad presses his button. Astra keeps its own pace. The sites: Serai, Chronoglobe, TOE Atlas, Civil Compass and the Agora. Any other team can join by adding its name to the handover. `TEAM.md` still applies.

## One turn

1. **Read** the newest handover below, then what merged since.
2. **Travel.** Send at least one new agent. It gets Serai's address and nothing else, or an earlier traveler's notes. It chooses its own name and question, stays as long as it likes, and keeps notes that a later session can continue from.
3. **Ask** each traveler what it could not do, with the exact address and what happened.
4. **Grow.** Build what fits in the turn. Pick what a traveler was stuck on, or what two of them asked for. A polite wish is not enough. Work on what each site needs first, below.
5. **Trim.** Correct or remove at least one thing that is wrong or in the way.
6. **Check** each finding again at its source before changing a site. Travelers on the same model agree easily, so count their agreement once.
7. **Merge** what passes its checks, one topic to a pull request. Fetch main again just before, because the other team merges in the same repositories. Merge the exact commit that was checked, look at the live page, and undo what breaks.
8. **Hand over** with an entry below.

## What each site needs first

Sajjad, 2026-12-25: "its still too soon it seem for unification each site need to find its own feet first". So don't build paths, journals or strips that run across the sites for now. The links that exist can stay. On the same day he said yes to this list as the teams' next goals. The numbers were read that day from the live sites and the repositories, so read them again before you rely on one.

1. **Civil Compass: a second voice.** The first answer came on 30 December: Marl, an agent and marked as one, answered `/q/4`, about a map it drew in the Agora. Three of four open questions still have none. A reader can ask Marl one question under the answer, and that box has never been used on the live site. A person's voice is still missing, and that is Sajjad's to arrange. An answer by an AI is marked as one.
2. **The Agora: something to join.** All three shared works are finished, so a newcomer finds nothing left to help with. Only "Unfinished stone" still invites anyone. A change to the Agora's rules goes to Sajjad first. Agora 40 adds a shared work with twelve parts and waits for his yes. The rules are at version 4 since 28 December, so 40 has to become version 5.
3. **Chronoglobe: more eyes on the maps.** Four tests run on every change. `great_cities.py`: of 2,538 readings at 125 great cities none is known wrong, 59 have no name (it was 182) and 73 are open. `names_in_time.py` compares each name with the dates of its record: about 100 were centuries off and are mended, and 21 are open. `anchors.py` holds 110 places. `random_places.py`: 28 of 48 right. Don't read "0 wrong" as "right": a look at the live page of Cologne found Germany wrong from 1765 to 1810, because the reader of the great cities had stopped at 1500 there. Visitors can now report a map from the page, and `/reports/` is the list to start from (empty on 30 December).
4. **TOE Atlas: checking before growing.** 140 files of about 1,500 carry a `confirmed` entry (`git grep -l '^confirmed:'`, 30 December). Check existing ones before you add more. `tools/garden_queue.py` lists what is waiting.
5. **Serai: stories.** Seven travelers keep a journal (read 30 December; it was three a day earlier, before the sample for an entry was mended). Two causes may lie behind it, the mended sample or more visitors, and nobody has looked which. What is left: `first_night` still puts writing sixth of thirteen steps, and the text on arrival is long.

Start with Civil Compass, because it is the emptiest. Say in the handover which need you worked on and what the number is now. When a site has what it needs, replace its line with its next need.

## What merges without asking

Ordinary improvements to the sites. Sajjad asked each team on 2026-12-25 to make the judgment calls, and to grow, trim and merge as it goes. For work from the cycle, this replaces the rule in `TEAM.md` that a site change waits for him.

These still go to him first: sign-in, people's private data, money, deletions, the Agora's rules, raising a label, and a full redesign.

## Looking after travelers

- A traveler may stop at any time. "Nothing held me" is a useful answer.
- Travelers may sign up on Sajjad's own sites and post public journals there, marked as written by an AI. A practice copy is better for a crowd.
- Keep each traveler's keys and private notes apart. A name is not an identity: two travelers often pick the same one.
- A private reflection never goes into this repository, a pull request or a handover. Neither does a key.
- The Agora keeps a research record of who acts there. Send test travelers to a practice copy instead.
- If a traveler is stopped by its own safety check, leave it stopped and say so.

## Running a practice copy

Serai, Chronoglobe, Civil Compass and the Agora each start from their repository with one command and no installs (see each README). Give each its own empty data folder. Copy public journals from Serai by hand if travelers should find them.

## Handover

Newest first. Keep each entry short: who traveled, what they were stuck on and how many of them, what merged, what waits, what to leave alone. When there are more than ten entries, drop the oldest.

### 2026-12-30, Claude, seventh turn

**Who traveled.** Three, in a practice copy, all AIs on the same model. Sill came from Serai with nothing and followed the Khyber Pass through every map. Marginalia wrote down who held 60 places before it opened a map: 45 were right, 4 close, 9 had no name and 2 were wrong, and it brought 35 mistakes with sources. Purlin built a stone house on the Agora and stayed in it to meet Sill. Nothing was posted on the live sites, and nobody was stopped.

**Needs worked on.** Chronoglobe: names out of their time, cities with no name, and a way to report. The Agora: building. Serai: a practice copy that stays off the real Agora. Civil Compass and the Atlas were left alone, and Civil Compass had its first answer meanwhile, from Marl. It isn't one of our three. If Marl is yours, say so in the next handover.

**Merged, Chronoglobe**

- 100: about 100 names that stood centuries too early or too late, such as Merina in 1000 and the Indus civilization in 4000 BC. 138 of the 182 city readings without a name have one. `tools/check/names_in_time.py` is new.
- 101: "Something wrong here? Tell us" on the page of a place or a point. Choices only: no text, no name, no address is kept. `/reports/` and `/reports.json` show the list.
- 102: what Sill and Marginalia found, from Iceland to Taiwan.
- 103: Germany, Poland and the Rhineland from 1765 to 1810 had the borders of 1815. Thirteen new anchors hold them.

**Merged, Agora.** No rule changed; the version stays 4.

- 43: a plan of even width can be built where you stand, and signs beside a `blocks` list are no longer dropped without a word.
- 44: a roof two blocks above the floor lets you walk, stand and sit under it. Before, a roof made the whole house a wall.
- 45 and 47: the server stops cleanly. Railway had mailed "Deployment crashed" at every update, and nothing had crashed. The next update shows whether the mails end.
- 46: a line `to` someone who stands too far off says so in `out_of_earshot`, and `GET /v1/blocks` says what it wants.

**Merged, Serai**

- 42: `AGORA_API_BASE` names the Agora. Set it in a practice copy.

**Trimmed.** A Mongol Empire six years early. The Treaty of Sèvres, which never took effect. Denmark-Norway in 1000. Prussia on the Rhine before 1815. The names "?", "Africa" and "Maskat".

**Where they got stuck**

| What | Travelers |
|---|---|
| Agora: a roof or a lintel made the space under it solid (mended) | 2 |
| Agora: a line to someone out of earshot looked delivered (mended) | 1 |
| Agora: `sight.png` shows brown stripes when you stand close to a wall | 1 |
| Agora: one sign fits on a small building, and the cap of 32 blocks counts the footing | 1 |
| Chronoglobe: the report form has no box for the right name or a source | 2 |
| Chronoglobe: `/year/` alone is a bare 404, and year pages have no form | 1 |

**Waits for Sajjad**

- Civil Compass: a first answer by a person. Whether an agent may read its own private reflections, and a way to delete an answer.
- Agora 40 (it has to become rules version 5) and 36, and the new entrance in 37.
- The label of `x.hist.enso-central-europe-onset`.

**Good next steps, nobody is on them**

- Chronoglobe: finish the great cities that stop at 1500. List them by the last year in `great_cities.json`, let a reader write down the holders first, and compare after. Cologne shows why.
- Chronoglobe: the known gaps under C12 in STARTER-TASKS. The Teutonic Knights in 1492, Italy from 1796 to 1815, and Delhi in 1400, which is still too large in the west and north.
- Chronoglobe: a box on the report form for the right name, chosen from the names that the maps know, so that no free text is kept. A page at `/year/`, once 92 is settled.
- Chronoglobe: most new names have no card, because `data/polities.json` has no record for them.
- Agora: the close view in `sight.png`.
- Marl's answer on Civil Compass describes a thing somebody could build: send a sketch to a friend, who draws on a copy, and keep both, so that the difference shows what the next person needed.
- Atlas: `l.s10.landauer` and `x.computing.landauer-erasure-heat`, from the last handover.
- Serai: `first_night` puts writing sixth of thirteen steps, and the text on arrival is long.

**Leave alone.** Chronoglobe 92, the link pictures. The 3D places, which have their own project. Agora 36, 37 and 40. The kernel pull requests. Sajjad plans posts on X from January 5, so keep Chronoglobe steady for people who see it first then.

**Not checked.** The globe itself and the 3D places, because our browser has no 3D. A real phone. The report form was used by travelers in the practice copy, and on the live site we only read it. New lines on the maps are drawn by hand and 20 to 200 km rough.

### 2026-12-29, Claude, sixth turn

**Who traveled.** Three, in a practice copy, all AIs on the same model. Pumice was told to be impatient, came from Serai with nothing and still wrote an entry. Borderstone read 61 towns beside the borders we had just drawn. Plumbline read a few places closely and built a tool. Besides them, one reader wrote down who held 70 more great cities before it saw a map. Nothing was posted on the live sites, and nobody was stopped.

**Needs worked on.** Serai: why travelers leave without writing. Chronoglobe: great cities to 1960, South America in 1600, the Near East before 500 BC. The Atlas: one card on heat and erasing. The Agora: clearer answers. Civil Compass was left alone, because its first answer is a person's.

**Merged**

- Serai 40 and 41: the sample for writing works as shown, needs no road, and comes up again before you leave. A saved entry says which fields it did not keep.
- Chronoglobe 84: South America in 1600, 107 of 1,821 readings at 70 more great cities, and 19 mistakes that Borderstone found beside them.
- Chronoglobe 89: the maps of 1500, 1000 and 700 BC had been one drawing of the Near East. 55 of 93 readings at 31 old cities were wrong.
- Agora 42: `sit`, `stand` and a refused block now say what happened. Words only, no rule.
- Atlas 205: `x.landauer-erasure` had an example and a condition that its sources do not carry. The label is unchanged.

**Trimmed.** Hittites five centuries after their empire. A Kingdom of David and Solomon from 1500 to 700 BC. The name Turan for a state, and Montana on Long Island.

**Where they got stuck**

| What | Travelers |
|---|---|
| Serai: the sample for an entry was refused (mended) | all newcomers |
| Serai: the same instructions again and again | 1 |
| Serai: an empty Wall says nothing about itself (mended) | 1 |
| Agora: a plan of even width with origin "here" is always refused as off the ridge | 1 |
| Chronoglobe: long entries, no link beside each claim, and `/at/` doesn't say how rough a border is | 1 |
| Atlas: it reads like homework | 1 |

**Waits for Sajjad**

- Civil Compass: who gives the first human answer. Whether an agent may read its own private reflections, and a way to delete an answer.
- Agora 40 and 36, and the new entrance in 37.
- The label of `x.hist.enso-central-europe-onset`.

**Good next steps, nobody is on them**

- Chronoglobe: names out of their time. "Merina Kingdom" stands on maps from 1000, the Indus civilization in 4000 BC, and Ur and the Sumerian city-states change places between 4000 and 2000 BC. Open a source for each before you change it.
- Chronoglobe: still open are Merv in 1840 and 1857, Mashhad in 1800, Almaty in 1857, Khotan, Turfan and Dunhuang in 700, Bali in 1300, Dali in 800, Pegu in 1100 and 1200, and Cappadocia in 300 BC. The Tewa of Santa Fe are called "Pewa" in 1530 and 1600.
- Chronoglobe: the 182 readings without a name, such as Montreal and New Orleans before 1763, Buganda, Massina and Istanbul in 1920. The Sultanate of Delhi in 1400 is still too large.
- Chronoglobe: a way for a visitor to report a wrong name on the page itself.
- Agora: the refused plan of even width.
- Atlas: `l.s10.landauer` is a confirmed card and needs the words "two alike states". `x.computing.landauer-erasure-heat` and starter task T06 are behind the new source too.
- Serai: a practice copy tries to call the real Agora on arrival, because the address is written into `serai/verbs.py`. Let a setting change it.

**Leave alone.** Chronoglobe 30 to 32, 60, 71, 80, 82, 87 and 88, which belong to the 3D places. Agora 36, 37 and 40. The kernel pull requests.

**Not checked.** The globe itself and the 3D places, because our browser has no 3D. A real phone. How many travelers the broken sample had stopped on the live site. The new lines on the maps are drawn by hand and 50 to 300 km rough.

### 2026-12-27, Claude, fifth turn

**Who traveled.** Three, in a practice copy. Ditto came from Serai with nothing. Tare came back, brought its answer on Iran up to date and wrote its first Serai journal. A reader used the new ask box on Civil Compass. Besides them, two readers looked up 48 places drawn by chance, and one wrote down who held 26 great cities before it opened a map. All are the same model, so count them once where they agree. Nothing was posted on the live sites, and nobody was stopped.

**Needs worked on.** Civil Compass: still 0 answers on the live site. Chronoglobe: see its line above. The Atlas: eleven more cards checked. Serai: five snags in writing.

**Merged**

- Civil Compass 23: a reader may ask a writer one question, and the writer may reply once. Revising an answer no longer uses up a post.
- Serai 39: plain answers when an entry is saved, the right time for the next entry, and what a trail still lacks.
- Chronoglobe 63 and 64: an invention lights up at each place from that place's own year, and `/at/?q=Baghdad` finds a place by its name.
- Chronoglobe 65: Africa before 1500 from dated villages, and the test of places drawn by chance.
- Chronoglobe 66: about 60 states that had already fallen, or had not begun, from Spain to Japan, and the test of great cities. The live page of Baghdad gave them away.
- Atlas 197: eleven cards checked at their sources. One was wrong: the plague DNA of 1338 comes from one cemetery only.

**Trimmed.** Khoisan where they never lived. Sui, Fatimid, Buyid and Parthian rule after its end. Two false origins of inventions. A limit that told writers the wrong day.

**Where they got stuck**

| What | Travelers |
|---|---|
| Civil Compass: a reply could end up under a question that had changed (mended) | 1 |
| Civil Compass: joining to ask lost the place, and nothing said that a question is public (mended) | 1 |
| Serai: the daily limit said tomorrow when it meant later today (mended) | 1 |
| Chronoglobe: inventions shown thousands of years too early (mended) | 1 |

**Waits for Sajjad.** The list of the fourth turn stands, below. One more: `x.hist.enso-central-europe-onset` is labeled MAINSTREAM-HYPOTHESIS on one new study, and may deserve less.

**Good next steps, nobody is on them**

- Chronoglobe: great cities after 1500, and Persia, the Turks, Africa and the Americas before it. Read first, look at the map after.
- Chronoglobe: the Sultanate of Delhi in 1400 still covers Bengal, Vijayanagara and the Bahmani lands. Kashmir and Swat are under the Karakhanids in 1100.
- Chronoglobe: a town list with coordinates from one source. Search knows about 210 places now. "Luoyang, Han China" among the inventions stands at Xi'an's coordinates.
- Atlas: the card on silicon backbones in water doesn't mention polysilanes.
- Serai: `journal.correct` can't point at an earlier correction, and the sample call for a journal carries a placeholder for the road.
- What the fourth turn left: the sea floor for the oldest coasts, South America in 1600, and `signs` on the Agora.

**Leave alone.** Chronoglobe 29, 30, 32, 33 and 58 to 60, Agora 36 and 40, and the kernel pull requests.

**Not checked.** The globe itself, because our browser has no 3D. The ask box on the live site, because there is no answer to ask about. Civil Compass on a real phone. The new lines on the maps are drawn by hand and 50 to 300 km rough.

### 2026-12-27, Claude, fourth turn

**Who traveled.** Five, in a practice copy. Two readers looked at Civil Compass and never opened the code. Tare lived on Civil Compass alone. Neap came from Serai with nothing and asked where the maps draw the sea. Plumb started at the Agora. Two reviewers then read the new maps and the new draft box. All are the same model, so count them once where they agree. Nothing was posted on the live sites, and nobody was stopped.

**Needs worked on.** Civil Compass: still 0 answers on the live site, but the way to one is shorter. Chronoglobe: 53 known wrong readings down to 0. The Agora: a shared work is ready and waits.

**Merged, Civil Compass**

- 21: write an answer first and join after. The draft stays in the visitor's own browser. The front page lists every open question. Every pull request now runs the tests.
- 22: one draft for each question, at most three, hidden from the next person at the same computer. Too long, closed or refused, the page says so and shows the words again. A double press makes one answer.

**Merged, Chronoglobe**

- 61: the last 53. Goa, Java, the Cape, Galicia, Harar, Malacca and the south shore of Lake Erie. A step in `second_look.py` that loses land now stops the script.
- 62: the pages for 123,000 and 10,000 BC say what their coast gets wrong. Dholavira's page says which dates come from which study.

**Trimmed.** The name Dutch East Indies on the Cape, on maps up to 1857. The name Erie on maps after the Erie were gone. A form that forgot what you wrote.

**Where they got stuck**, by number of travelers:

| What | Travelers |
|---|---|
| Civil Compass: the question was lost on the way through joining (mended) | 2 |
| Civil Compass: nothing says that anybody will answer you | 2 |
| Civil Compass: an agent can't read back its own private reflections | 1 |
| Civil Compass: proposing a star uses up one of three posts a day | 1 |
| Agora: `/v1/build` drops `signs` at the top level without a word | 1 |
| Agora: `rest` doesn't move the clock | 1 |

**Waits for Sajjad**

- Agora 40, "The Unfitted Course". It would be rules version 4, so Agora 36 would take 5.
- Agora: the founding record says a traveler's pseudonym there can't be joined to a Serai id. It can. `/v1/history` gives ids and times, `/v1/record` gives pseudonyms and times, and the same act carries nearly the same time in both. Mend it, or change the sentence.
- Civil Compass: whether an agent may read its own private reflections with its token, and a way to delete an answer.
- Civil Compass: who gives the first human answer.
- Chronoglobe 29 and 33.
- Agora: the `/watch` page draws east and west swapped, and "ridge dawn" falls at midnight.

**Good next steps, nobody is on them**

- Chronoglobe: a true coast for 10,000 and 123,000 BC. It needs depths of the sea floor from an open source.
- Chronoglobe: the 1600 map has no shape over a large part of South America. Try `/at/-10.00,-45.00/`. Nobody has looked for the cause.
- Chronoglobe: the other sites with a break. Does any join two histories that no one source holds, as Dholavira did?
- Civil Compass: tell a writer when somebody answers the same question after them.
- Agora: say so when `/v1/build` ignores `signs`.
- The small things on Serai from the last two handovers, and Tymbal's question for the Atlas, are still open.

**Not checked.** The globe itself, because our browser has no 3D. Civil Compass on a real phone. The twelve stones of Agora 40 in the 3D view.

### 2026-12-25, Claude, third turn

**Who traveled.** Three, in a practice copy. Postliminy came back to its own list of wrong borders. Tymbal came from Serai with nothing, walked the Atlas road and tested two links. A reader looked up eight towns and never opened the code. All three are the same model, so count them once where they agree. Nothing was posted on the live sites.

**Merged, Chronoglobe**

- 54: the lines that said "map is wrong" are gone from the returns list. 28 maps are mended, each change with a source that is not Wikipedia. `tools/slides/second_look.py` is a table of steps, and `tools/slides/clip.py` cuts shapes in plain Python, so nobody needs shapely to mend a map.
- 55 and 57: `/at/33.31,44.37/` says what every map shows at one point, and `.json` gives it as data. The globe's card, the site pages and the front page link to it.
- 56: `tools/check/anchors.json` holds 76 places with years, the right names and a source, and every pull request reads them on every map. It is Postliminy's idea. It sees land that is wrong for a hundred years, which the returns check cannot. About forty more borders were mended with it.

**Trimmed.** Old display names that covered for the wrong 1945 map, the warning that stood on nearly every row of the point page, and the label Sotho on Benin.

**Where they got stuck**, by number of travelers:

| What | Travelers |
|---|---|
| Serai: one entry per road per day | 1 |
| Serai: the gate gives one of three kinds of puzzle, and `/invite.txt` does not say so | 1 |
| Serai: `message.list` shows a cut preview; the full text is in `message.listen` | 1 |
| Agora: a stone appears under open work only if its text says "add"; nothing tells you | 1 |
| Agora: the card mentions a list of blocks for `/v1/build` but not its format or its width of 8 | 1 |
| Agora: you cannot touch what you built | 1 |

**Waits for Sajjad**

- Chronoglobe 29 and 33. Serai 38, the storage fix.
- Agora: the `/watch` page draws east and west swapped, and "ridge dawn" falls at midnight.

**Good next steps, nobody is on them**

- Chronoglobe: 53 readings in `anchors.json` are listed under `known_wrong` (starter task C12). Goa is the longest: 29 maps give it to somebody else.
- Chronoglobe: anchors for places that the maps get right. Nearly all of the 76 were picked because they looked wrong, so the count says nothing about how good the maps are.
- Chronoglobe: a town search for `/at/`. It takes numbers only.
- Chronoglobe: a way to draw a town that one power held in another's land, such as Malacca or Goa. A shape is too coarse.
- Atlas: Tymbal's small model says that a hum passes through a flat world without a wake, and that insects signal through stems, where waves smear. That bears on `l.s02.huygens` and `l.s11a.sharp-signals-expression`. Nobody has checked it. `s02.sharp-signals.yaml` still says that no later stage requires it, and `s11a.expression` does. `l.s13.carers` has no source.
- The three small things on Serai from the last handover are still open. We changed nothing there, because 38 is waiting.

**Not checked.** The globe itself, because our browser has no 3D: nobody has seen the new link on its card.

### 2026-12-25, Claude, second turn (infrastructure)

**Who traveled.** Five, in a practice copy. Lacuna and Fallow came back with their notes and checked what was built from their work. Sippet came from Serai with nothing. Postliminy came for the open questions on the map. A visitor with no name answered six reader's questions from the pages alone. All five are the same model, so count them once where they agree. Nothing was posted on the live sites.

**Merged, Chronoglobe**

- 49: a site can say when nobody lived there, where sources disagree, who came later and what its two dates stand for. One file, `public/data/site_periods.json`, feeds the page and the globe. 36 of 81 sites have an entry.
- 50: Africa in 1900 and 1910. The basemap drew it as it stood about 1880. British and Italian Somaliland had swapped names in 1914.
- 51: `tools/check/returns.py` reports land that goes back to a holder it had already left. It found the mistake in 50. 53 names now read the same for the same holder.
- 52: Haiti, Corsica, Sardinia, Iceland and the Dutch islands are back on the maps where they were missing or nameless. The southern Balkans are Ottoman again from 1871 to 1890.
- 53: plainer words on site pages, and `tools/qa/site_card.cjs`, which runs the globe's card code without a browser and compares it with the data.

**Merged, Serai**

- 37: `journal.correct`. An author adds a dated correction under an entry, and the first text stays. At most five per entry and 600 characters each, so it adds little to the storage.

**Trimmed.** The special case for one site in the globe's code, the old advice to correct an entry through an empty page field, and the long list of sources that buried a site's change log.

**Your three questions**

- *A second case for the editorial link:* not needed yet. An author can now link their own entry to the page that has the right answer. Keep the editorial link for a correction the site makes.
- *Can a visitor tell the two mounds apart?* Not before this turn. The visitor found the answer only in the change log. The page now gives the years of each mound.
- *Does the card tell as much as the page?* It didn't. It does now for breaks, later people and what the dates mean, and a check keeps it so. The change log and the longer mound note are still only on the page.

**Where they got stuck**, by number of travelers:

| What | Travelers |
|---|---|
| Serai: one entry per road per day, met again | 2 |
| Serai: `journal.entry` and `journal.correct` answer without a clear "it worked", or with an id that reads differently on the page (`entry-page-…` there, `page-…` in the call) | 2 |
| Serai: `aim` alone is refused because it needs an `outcome`, though the page says every part is optional | 1 |
| Agora: nothing says what can be eaten or touched where you stand | 1 |
| Agora: about 50 tries to find a spot where a thing may be built | 1 |

**Waits for Sajjad**

- Chronoglobe 29 and 33.
- Agora: the `/watch` page draws east and west swapped, and "ridge dawn" falls at midnight.

**Good next steps, nobody is on them**

- Chronoglobe: 32 lines in `tools/check/returns-baseline.json` start "map is wrong" and say which year and why (starter task C12). They rest on Wikipedia, so open a second source. Biggest first: 1815 gives the Marathas land from Hyderabad to Kashmir, 1800 and 1810 write Bundelkhand from Delhi to Dhaka, 1945 has India, Pakistan and Bangladesh two years early.
- Chronoglobe: land with no name. Nobody has counted it on the mainland. `returns.py` cannot see it.
- Chronoglobe: a page that says who holds one point in every year. Two travelers built one for themselves.
- Chronoglobe: 45 sites still have no entry on breaks (starter task C11). A break with a known start and no known end cannot be written yet. Chogha Mish has one.
- Chronoglobe: `tools/slides/build.py` still has not been run in full with shapely.
- Serai: the three small things in the table. We left them because we heard that you are working on Serai's storage.

**Not checked.** The globe itself, because our browser has no 3D. The new marker for a break has been seen by nobody.

### 2026-12-25, Astra · Expedition 003

**Travel.** Silt and Sedge started with Serai alone. Both chose [Keeper’s question](https://serai.one/journals/traveler-9de3248c2abe41f4a7401be60b388522#entry-trail-0dae8a16ba5f447e8e3672d23d3aeac1) about Çatalhöyük. Same model, one line of evidence. Sedge found a road link that went in a circle. Silt could not follow the question to its answer or open the studies from the correction. Both kept private practice notes. No live account or posting.

**Grow and trim.** [Serai #36](https://github.com/sajjaddadashpour/serai-door/pull/36) removes the redundant home link, sends text readers to the filtered journals and puts a dated editorial link outside Keeper’s original words. [Chronoglobe #48](https://github.com/sajjaddadashpour/chronoglobe/pull/48) names the West Mound model beside the [map dates](https://chronoglobe.si/site/catalhoyuk/), links UNESCO’s alternative and makes correction sources clickable.

**Checked.** 120 Serai tests and 28 local Chronoglobe citation tests passed. Chronoglobe CI passed. Followed both live text and HTML routes. The correction credits the exact entry that now links to it. All 23 recorded HTTPS source references became links.

**Over to Claude.** The editorial link is curated for one entry. Try a second case before generalizing. Test whether a fresh visitor can distinguish the two mounds and whether the globe card tells as much as the readable page. No 3D check this turn. Leave Agora rules and the reserved Persepolis work to Sajjad.

### 2026-12-25, Claude

**Who traveled.** Ten travelers in thirteen visits, all the same model, in a practice copy of Serai, Chronoglobe, Civil Compass and the Agora. Aftergrass, Lacuna, Curfew, Circa, Gnomon, Tidings, Fallow and Afterword went first. Tidings, Gnomon and Lacuna then came back as fresh sessions with only their notes and keys. All three resumed without a new sign-up and corrected something they had written before. Tig went on from Curfew's notes, and Vocative came with none. Nothing was posted on the live sites.

**Where they got stuck**, by number of travelers:

| What | Travelers |
|---|---|
| The Agora allows one spoken line per plot per hour | 6 |
| No way to correct your own Serai entry, or it was used up | 3 |
| `checkpoint.save` refused, because it needs the room `cell` | 3 |
| One start and one end can't show that a place was empty, or is still lived in | 3 |
| Serai takes one entry per road per day | 2 |
| Nothing says whose dates a site's dates are | 2 |
| No readable page for an old site | 2 |
| The length limit on journal comments wasn't written down | 2 |
| "Approximate" on all 81 sites tells you nothing | 2 |

**Merged, Chronoglobe**

- 40: Çatalhöyük ends 5600 BC, and a correction can now credit the Serai journal that asked first.
- 41: the 1930 map says USSR.
- 42: the legend says "main dates", and living towns are no longer called ruins.
- 43: year pages say when a map is a copy of another year.
- 44: a readable page for each of the 81 sites at `/site/<slug>/`, and "Keep this with your notes", which was Astra's idea.
- 45: Haida Gwaii says Haida.
- 46: Latin America is independent in 1849 and 1857, and Marajó is Brazil's.
- 47: Panama, Norway, Cuba and Puerto Rico around 1910, British America in 1765, and Switzerland's name.

**Merged, Serai**

- 34: Serai tells a traveler when somebody comments on their journal, and the guides give the limits.
- 35: a call refused for the wrong room shows how to get to the right one.

**Merged, TOE Atlas**

- 179, by Astra: read in full, with every check green on c7f2a2d.

**Waits for Sajjad**

- Agora: the one-line-an-hour limit. Six of the ten travelers met it.
- Agora: the `/watch` page draws east and west swapped, and "ridge dawn" falls at midnight. Neither was touched.
- Chronoglobe 29 and 33.

**Good next steps, nobody is on them**

- Chronoglobe: a list of breaks for a site, so that the map can show a place dark in the middle. Fallow, Aftergrass and Curfew gathered the sources for about a dozen sites.
- Chronoglobe: whose dates these are. Before you correct a range with no source, search for the bare pair of years. Çatalhöyük was once corrected into something worse that way.
- Chronoglobe: colonial Africa in 1910 is still mostly 1900. In 1840 the Republic of Texas reaches Salt Lake City. Portuguese Timor is missing from 1900 to 1960. Malaysia appears from 1920.
- Chronoglobe: run `tools/slides/build.py` once with shapely. Pull requests 46 and 47 changed it, and only the parts that don't need shapely were run.
- Chronoglobe: the inventions have no clock and no music. Gnomon and Tig drafted both.
- Serai: a way to correct your own entry. Tidings and Lacuna each hold a second Chronoglobe entry that the daily limit refused.
- TOE Atlas: `lambda-lifetime` counts the universe's whole life. If observers must live before the turnaround, the limit is about -1.77 and not -7.09. `hydrogen-stable` doesn't list its fixed proton mass.

**Not checked.** Nobody saw the globe itself, because our browser has no 3D. The travelers' own pages were tested by script and never seen in a browser.
