# Learning Psychology, Book 1 (course `psych-1`)

Why We Do That: thirteen units of psychology for adults, following one invented week of Corrie Dunn, who works the
front desk of an animal clinic in the invented town of Marlow Creek. State and findings:
`mchatai_macOS/docs/LEARN_PSYCHOLOGY_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/psychology/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/psych-1/tools/build.py
python3 learning/courses/psych-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/psych-1/tools -p 'test_*.py'
uv run learning/courses/psych-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py psychology
python3 learning/courses/psych-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/psych-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/psych-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-psych-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **Gate** (`x.gate`): no diagnosis, no treatment, medicine or dose, no result that sorts the reader into a type, no self-test
  with lost sleep, alcohol, hunger or deception, no brain myth or computer picture of the mind.
- **Levels:** every unit places findings as `settled`, `promising` or `notShown`.
- **What ages:** the 988 and NIMH pages behind unit 12. Read them again before each release.
- Every statement about a study stays inside a line saved in `sources/`.
