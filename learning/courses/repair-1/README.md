# Learning Home Repair, Book 1: Small Fixes, and When to Call (course `repair-1`)

Thirteen units of small repairs and checks, for an adult who owns no tools yet and may rent. Tess Marlow's apartment at
14 Alder Court is invented. State, sources and what is still untested:
`mchatai_macOS/docs/LEARN_REPAIR_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/repair/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/repair-1/tools/build.py
python3 learning/courses/repair-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/repair-1/tools -p 'test_*.py'
uv run learning/courses/repair-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py repair
python3 learning/courses/repair-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/repair-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/repair-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-repair-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The safety gate** is `x.gate` in `course/book.json`: 12 patterns run on every line of every built chapter. A sentence
  passes only when it also says never, do not, or who to call. Reword the sentence before you loosen a pattern.
- **Untested:** every task carries `"tested": false`. Change one to `true` only after a person has done it.
- **What ages:** figures are read as of 2026 (each cite has a `year`). Read the EPA, CPSC, US Fire Administration, FTC and
  Energy Star pages again before a new edition. Codes are local, and the book says so.
- **`cpsc-gfci`** was saved from a PDF whose two columns run together. Quote only the short fragments already cited.
