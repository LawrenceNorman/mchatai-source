# First Aid and Emergencies, Book 1 (course `firstaid-1`)

What to do in the first minutes until help arrives, and how a household gets ready. One invented household on Sorrel Street, Quillan Falls. No qualified person has read it yet. State and findings:
`mchatai_macOS/docs/LEARN_FIRSTAID_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/firstaid/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book has no `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/firstaid-1/tools/build.py
python3 learning/courses/firstaid-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/firstaid-1/tools -p 'test_*.py'
uv run learning/courses/firstaid-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py firstaid
python3 learning/courses/firstaid-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/firstaid-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/firstaid-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-firstaid-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **This book can hurt someone if wrong.** Every step of care quotes a saved source line; the full table is in the notes doc. The safety gate is `x.gate` in `course/book.json`. Findings carry `settled`, `promising` or `notShown`. Every task is untested. Guidance ages: re-fetch the sources before each new printing.
