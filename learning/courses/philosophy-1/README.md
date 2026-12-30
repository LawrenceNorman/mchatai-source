# Learning Philosophy, Book 1 (course `philosophy-1`)

Clear thinking: arguments, logic, evidence and ethics. Thirteen units; each ends in an argument that the reader takes
apart in his own words. One invented town and one quarrel run through the book. State and findings:
`mchatai_macOS/docs/LEARN_PHILOSOPHY_BOOK.md`.

| File | What it is |
|---|---|
| `course.json` | The one file everything is made from. Its shape is `schema.json`. Edit this. |
| `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<id>.txt` | The quoted lines of each source, with a few words around them. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `hear.json` | Words for the ear: each drawing and table as the audiobook says it. Change it when they change. |
| `../../guides/philosophy/` | The map, the materials and the daily program, made by `tools/build.py`. Listed in `guides/index.json`. |
| `tools/pictures.py` | Draws the figures as PNGs and, on the owner's word, uploads them |

From `mchatai-source/`:

```bash
python3 learning/courses/philosophy-1/tools/build.py
python3 learning/courses/philosophy-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/philosophy-1/tools -p 'test_*.py'
uv run --with simplemma==2.0.0 learning/courses/philosophy-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py philosophy
python3 learning/courses/philosophy-1/tools/pictures.py DIR [--upload]   # after a drawing changes
python3 learning/courses/philosophy-1/tools/storymaker.py   # sends new and changed chapters; --dry-run | --read <unit>
```

- **Logic:** an argument that the book judges has a `logic` row. `tools/logic.py` tries every case. `L -> B`, `~B`, `&`,
  `|` for if-then; `all A B`, `no A B`, `some A B`, `is x A` for kinds of thing. `[[truth:name]]` prints a truth table.
- **Tasks** ("In your own words") are kind `skill` with `x.task { does, check, points }`. Never quizzed, never graded.
- **A new source:** add it to `sources` in `course.json`, and put the quoted line, copied from the page, in
  `sources/<id>.txt`. Translations must be in the public domain.
- **Audiobook:** `tools/audiobook.py` writes its script and stops at any symbol; the docstring has the build, check and
  publish commands. A test fails if a sentence of a chapter is not read.
