# Calm and Attention, Book 1: One crowded week (course `calm-1`)

Meditation and attention taught as a practice, in thirteen units. The example is one invented week of June Calder, who runs
the front desk of a school in the invented town of Ferncastle. State and findings:
`mchatai_macOS/docs/LEARN_CALM_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/calm/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/calm-1/tools/build.py
python3 learning/courses/calm-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/calm-1/tools -p 'test_*.py'
uv run learning/courses/calm-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py calm
python3 learning/courses/calm-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/calm-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/calm-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-calm-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** (`x.gate` in `course/book.json`): no breath held, nothing fast, nothing in water, driving or at height, closed
  eyes always a choice, stopping always allowed, no cure, no change of medicine, no religious claim. `test_extra.py` tests it.
- **A guided script** stands under `### The script: five minutes`, one `- ` line at a time, each pause as `*Wait 40 seconds.*`.
  `test_extra.py` recomputes its length: words at 100 a minute, plus the pauses. Change a word and the pauses change too.
- **Every finding has a level** (`settled`, `promising`, `notShown`). For the studies only the PubMed abstract was read.
- **What ages:** the help lines in units 1, 10 and 12 (988, 911, United States), and the reviews. Check them once a year.
- **Not tried:** no person has yet done the practices with the printed timings.
