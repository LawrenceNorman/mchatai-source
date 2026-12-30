# Learning Geography (geography-1)

The first geography book: *Once around, going east*. Thirteen units for an adult who can't quite place the countries in the
news and would like to know why places are the way they are. The running example is Ofelia Brandt, who is invented. She goes
around the world in a year, always eastward, and sends a postcard from each stop to Teo, the nephew at home in Quito.

Each unit has the problem, the postcard, the idea, a worked example, your turn, say it in your own words, where people
disagree (units 8, 10 and 12), today, read around this (units 3, 4, 7 and 12: one line of an audiobook that the unit explains),
where this comes from, check yourself, your week (seven day cards) and answers.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book. Edit this and nothing made from it. Shape: `schema.json` |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines and figures the book uses |
| `sources/map/` | What the maps are drawn from: Natural Earth outlines, USGS earthquakes, climate averages, Mexico's 2020 census |
| `units/<id>/` | `chapter.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/geography/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes that were accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/calc.py` | Recomputes a line of arithmetic as printed: degrees, cosines, clock times, percents |
| `tools/figures.py` | Draws the maps and pictures |
| `tools/mapdata.py` | Made `sources/map/` from the downloads, once. Run it again only for new data |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/pictures.py` | Draws the figures as PNGs and, on the owner's word, uploads them (needs Chrome) |
| `tools/audiobook.py` | Makes the audiobook builder's script; the voice is a free local one |
| `tools/test_geography.py` | Tests: each plants the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/geography-1/tools/build.py
python3 learning/courses/geography-1/tools/check.py          # no model
uv run learning/courses/geography-1/tools/check.py --blind   # + the local blind reader, one run at a time across sessions
python3 learning/courses/geography-1/tools/test_geography.py
python3 learning/tools/check_guide.py geography
python3 learning/courses/geography-1/tools/storymaker.py --dry-run
python3 learning/courses/geography-1/tools/storymaker.py                        # send new or changed chapters
python3 learning/courses/geography-1/tools/storymaker.py --read u08-rivers      # read one back
python3 learning/courses/geography-1/tools/pictures.py DIR [--upload]            # after a drawing changes
python3 learning/courses/geography-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-geography-1-en   # its docstring has the rest
```

## Rules this book adds

- **A number taken off a map is `measured`.** A distance, an area, a noon sun or a count from `sources/map/` is worked out
  again by the checker (`"expr": "dist(\"Midway\",\"Honolulu\")"`) and has to be in the chapter as printed.
- **Every map is drawn here**, from Natural Earth (public domain). No map tiles and no screenshots.
- **Country names follow the United Nations' list of members.** Unit 12 says so. The maps draw no land borders between
  countries. The checker refuses a verdict on whose land something is.
- **A contested question gets a `stand` section:** each side at its strongest, no side taken, and where the evidence stops.
  No living politician and no party is named. That the Earth is warming is stated as measured, with its source.
- **The numbers are dated.** Population is for 2025, births and deaths for 2024, minerals for 2025. The Ganges treaty in
  unit 8 ended on December 12, 2026: look again before a new edition.
