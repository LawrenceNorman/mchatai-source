# Sleep and Waking, Book 1 (course `sleep-1`)

Your evenings, your clock, and when to ask a doctor. The running example is the invented Bell household on Cobden
Street in the invented town of Larkmoor, autumn and December 2027. State and findings:
`mchatai_macOS/docs/LEARN_SLEEP_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/sleep/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/sleep-1/tools/build.py
python3 learning/courses/sleep-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/sleep-1/tools -p 'test_*.py'
uv run learning/courses/sleep-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py sleep
python3 learning/courses/sleep-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/sleep-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/sleep-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-sleep-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** (`x.gate` in `course/book.json`): no medicine or supplement dose or recommendation, nobody told to
  stop or change a medicine, time in bed cut only by a clinician, no lost-sleep task, nobody drives sleepy, no
  diagnosis, no promise, a baby's sleep only in its source's words, nothing frightening.
- **Levels:** every finding is `settled`, `promising` or `notShown`. Every task is `tested: false`.
- **What ages:** all cited figures, help lines, guidance pages and medicine warnings. No qualified person has read
  the book yet.
