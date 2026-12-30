# Learning Economics (econ-1)

The first economics book: *The price of a loaf*. Thirteen units for an adult who hears economic news every day and was
never shown how the numbers work. The running example is Halden's, an invented bakery in an invented town, Perrin Falls.

Each unit has the problem, the example, the idea, a worked example, your turn, say it in your own words, where economists
stand (units 3, 5, 11 and 12), today, where this comes from (each source quoted and dated), check yourself, your week
(seven day cards) and answers.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book. Edit this and nothing made from it. Shape: `schema.json` |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines and figures the book uses |
| `units/<id>/` | `chapter.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/economics/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes that were accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/calc.py` | Recomputes a line of arithmetic as printed: dollars, percents and powers |
| `tools/figures.py` | Draws the pictures: bars, lines over time, a market, balance sheets, a chain of steps |
| `tools/pictures.py` | Draws the pictures as PNGs and, with `--upload`, makes them public for StoryMaker on every device |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/test_econ.py` | Tests: each plants the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/econ-1/tools/build.py
python3 learning/courses/econ-1/tools/check.py          # no model
uv run learning/courses/econ-1/tools/check.py --blind   # + the local blind reader, one run at a time across sessions
python3 learning/courses/econ-1/tools/test_econ.py
python3 learning/tools/check_guide.py economics
python3 learning/courses/econ-1/tools/storymaker.py --dry-run
python3 learning/courses/econ-1/tools/storymaker.py                     # send new or changed chapters
python3 learning/courses/econ-1/tools/storymaker.py --read u07-banks    # read one back
```

## Rules this book adds

- **Every unit ends in an explanation** (`explain`: a prompt and three to six points). It is an idea of kind `skill`,
  `uNN.explain`. It is never quizzed and nothing scores it.
- **A real figure is cited with `shown`.** The checker finds it in the source's saved extract and in the chapter.
- **A contested question gets a `stand` section:** each side at its strongest, who was asked, when, and how they voted. The
  votes are counted by script from the poll's own table. No living politician and no party is named.
- **No advice on investing or taxes.** Personal money belongs to the Care quadrant.
- **The numbers are from November and December 2026.** Each is printed with its month, so an old one is dated and not
  wrong. Units 1, 2, 5, 6, 7, 8, 9, 10, 12 and 13 use them.

## The audiobook

`python3 learning/courses/econ-1/tools/audiobook.py DIR` writes the script and the config for the Library's builder; its
docstring has the rest of the steps. Local voice only. Run it again after any change to a chapter.
