# Learning Civics and Law, Book 1: Who decides, and how you take part (course `civics-1`)

How public decisions are made in the United States, and how a person takes part. The running example is one question
before the council of Brindle Fork, an invented town: a traffic signal where Lena Ortiz walks her son to school. State and findings:
`mchatai_macOS/docs/LEARN_CIVICS_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/civics/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book added no functions of its own. |

From `mchatai-source/`:

```bash
python3 learning/courses/civics-1/tools/build.py
python3 learning/courses/civics-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/civics-1/tools -p 'test_*.py'
uv run learning/courses/civics-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py civics
python3 learning/courses/civics-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/civics-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/civics-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-civics-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** is `x.gate` in `course/book.json`: no party, no living office-holder, no side on a contested case or
  policy, no election rule stated from memory, no legal advice. It reads cites, quiz and day cards too.
- **It ages.** The book is `dated`: every cited figure carries its year. What to look at again first: the grant program
  (paid for through fiscal 2026), the signal manual's edition, the Census counts, the federal juror's pay, and the
  Washington State sections quoted in units 11 to 13. The table is in the notes doc.
- **After editing a unit, run `check.py` for the whole book**, not only `--unit`: a term that turns up in an earlier
  chapter is charged to the earlier unit.
