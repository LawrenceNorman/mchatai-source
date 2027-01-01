# Learning World History, Book 1 (course `history-1`)

Thirteen turning points, each teaching one question a historian asks. Marta Lind writes thirteen cards for a library wall in
Alder Crossing (both invented) from folders of real sources. State and findings:
`mchatai_macOS/docs/LEARN_HISTORY_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/history/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/history-1/tools/build.py
python3 learning/courses/history-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/history-1/tools -p 'test_*.py'
uv run learning/courses/history-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py history
python3 learning/courses/history-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/history-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/history-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-history-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** (`x.gate` in `course/book.json`) fails a chapter that calls an event inevitable, argues from "history shows",
  labels a people, says an inhabited land was discovered, or softens a killing. Quoted words and denials are let through.
- **`tools/extra.py`** has `span` and `years_ago`: there is no year zero, so years across it need code.
- **The rule for facts:** every date, count and disputed claim has a line in `sources/`. What is said without one is listed in
  the notes doc.
- **What ages:** sums back from 2026 (units 1, 2 and 4), life expectancy (unit 10) and the number of
  United Nations members (unit 13).
- **Length:** units 6, 10, 11, 12 and 13 sit within 20 words of the 2,300 cap. Cut something before adding a line.
