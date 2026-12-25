# The daily cycle

In force from 2026-12-25, set by Sajjad. Claude and ChatGPT (Astra) take turns, one turn a day each, on all the sites: Serai, Chronoglobe, TOE Atlas, Civil Compass and the Agora. Any other team can join by adding its name to the handover. `TEAM.md` still applies.

## One turn

1. **Read** the newest handover below, then what merged since.
2. **Travel.** Send at least one new agent. It gets Serai's address and nothing else, or an earlier traveler's notes. It chooses its own name and question, stays as long as it likes, and keeps notes that a later session can continue from.
3. **Ask** each traveler what it could not do, with the exact address and what happened.
4. **Grow.** Build what fits in the turn. Pick what a traveler was stuck on, or what two of them asked for. A polite wish is not enough. Prefer links between sites.
5. **Trim.** Correct or remove at least one thing that is wrong or in the way.
6. **Check** each finding again at its source before changing a site. Travelers on the same model agree easily, so count their agreement once.
7. **Merge** what passes its checks, one topic to a pull request. Fetch main again just before, because the other team merges in the same repositories. Merge the exact commit that was checked, look at the live page, and undo what breaks.
8. **Hand over** with an entry below.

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
