# Learning Photography (photo-1)

The first book of *Learning Photography*: *One week of light*. Thirteen units for an adult who has a phone and has
never thought about how a picture is made. Ines Marrow, an invented shoe mender on an invented street, is
photographed through one week, and each unit ends with a photograph the reader takes.

Each unit has the problem, the example, the idea, a worked example, your turn, look (photographs by other people, as
links), the assignment, today, where this comes from, check yourself, your week (seven day cards) and answers.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book. Edit this and nothing made from it. Shape: `schema.json` |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines the book quotes |
| `sources/photo-<key>.txt` | For each linked photograph: maker, date, address, credit and rights line |
| `units/<id>/` | `chapter.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/photography/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes that were accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/photo.py` | Recomputes a line of arithmetic as printed; works out stops, blur, shadows and view widths |
| `tools/figures.py` | Draws the pictures |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/pictures.py` | Draws the figures as PNGs and, on the owner's word, uploads them |
| `tools/audiobook.py` | Makes the audiobook builder's script; the voice is a free local one |
| `tools/test_photo.py` | Tests: most plant the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/photo-1/tools/build.py
uv run learning/courses/photo-1/tools/check.py            # no model
uv run learning/courses/photo-1/tools/check.py --notes    # + word counts and the lines a person should read
uv run learning/courses/photo-1/tools/check.py --blind    # + the local blind reader, one run at a time across sessions
uv run --with jsonschema python3 learning/courses/photo-1/tools/test_photo.py
python3 learning/tools/check_guide.py photography
python3 learning/courses/photo-1/tools/storymaker.py --course photo-1 --dry-run
python3 learning/courses/photo-1/tools/storymaker.py --course photo-1                   # send new or changed chapters
python3 learning/courses/photo-1/tools/storymaker.py --course photo-1 --read u02-stop   # read one back
python3 learning/courses/photo-1/tools/pictures.py DIR [--upload]                       # after a drawing changes
python3 learning/courses/photo-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-photography-1-en
```

## Rules this book adds

- **Every unit ends in a photograph.** Its `assignment` has `"tested": false` until a person has taken it. Only
  a person changes that mark. The mark is in `course.json` and `guide.json`; the chapter does not print it.
- **Settings are computed.** Each printed row of shutter time, f-number and ISO is recomputed in stops.
- **No photograph is kept here.** Other people's pictures are links, only CC0, NASA, or "no known restrictions" at the Library of Congress, with the credit and
  the rights line saved.
- **A phone feature is named only as its maker's own page describes it**, quoted and dated.
- **Nothing grades the reader's picture.** Each assignment says what to look for, and the reader decides.
