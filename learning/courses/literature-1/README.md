# Learning Literature, Book 1 (course `literature-1`)

How to read a poem, a scene, a story and a long book, and say which lines show it. Thirteen units; each stays on one short
text and ends in a fresh passage that the reader explains in his own words. State and findings:
`mchatai_macOS/docs/LEARN_LITERATURE_BOOK.md`.

| File | What it is |
|---|---|
| `course.json` | The one file everything is made from. Its shape is `schema.json`. Edit this. |
| `sources/<id>.txt` | Every literary text, with where it came from and its date. The chapters print passages from here. |
| `sources/cmudict-words.txt` | Dictionary entries for the words of the lines marked for the beat, and for one rhyme pattern. |
| `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `hear.json` | Words for the audiobook only: the drawings said aloud, and what a voice cannot read as printed. |
| `../../guides/literature/` | The map, the materials and the daily program, made by `tools/build.py`. Not in `guides/index.json`. |

From `mchatai-source/`:

```bash
python3 learning/courses/literature-1/tools/build.py
python3 learning/courses/literature-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/literature-1/tools -p 'test_*.py'
uv run --with simplemma==2.0.0 learning/courses/literature-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py literature            # one known line: index.json does not list the guide
python3 learning/courses/literature-1/tools/storymaker.py   # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/literature-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-literature-1-en   # then the four commands in its docstring
```

- **Quotation marks are checked.** “Curly” marks are for the text's own words, "straight" ones for sentences the book made
  up. A quoted string must be in one of the unit's `texts`, letter for letter, or be listed in its `ownWords`.
- **A new text:** published in 1930 or earlier, and by a writer (and a translator) who died long enough ago that it is free
  outside the United States too: the audiobook goes to every country. Put it in `sources/<id>.txt` (five lines about where
  it is from, `-----`, the passage), add it to `sources` in `course.json` and to the unit's `texts`, and print it with
  `[[text:id]]`. Never type a passage into a chapter.
- **Line numbers, counts, rhymes, beats** each have a row (`lines`, `counts`, `scan`) that code looks up again.
- **"Read this one yourself"** is kind `skill` with `x.task { does, check, points }`. Never quizzed, never graded.
