# TITLE, Book 1 (course `COURSE_ID`)

ONE OR TWO LINES: what the book is, who and where the running example is. State and findings:
`mchatai_macOS/docs/LEARN_SUBJECT_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/GUIDE/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/COURSE_ID/tools/build.py
python3 learning/courses/COURSE_ID/tools/check.py --notes
python3 -m unittest discover -s learning/courses/COURSE_ID/tools -p 'test_*.py'
uv run learning/courses/COURSE_ID/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py GUIDE
python3 learning/courses/COURSE_ID/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/COURSE_ID/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/COURSE_ID/tools/audiobook.py ~/mystuff/mchatai-library/learning-COURSE_ID-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- BOOK-SPECIFIC NOTES: the gate, the levels, what is untested, what ages.
