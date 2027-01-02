# Love and Partnership, Book 1 (course `love-1`)

Thirteen units on the one person you share a life with, followed through one year of an invented couple, Nadia and
Tom, on Alder Street in the invented town of Larkmoor. State and findings: `mchatai_macOS/docs/LEARN_LOVE_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/love/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/love-1/tools/build.py
python3 learning/courses/love-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/love-1/tools -p 'test_*.py'
uv run learning/courses/love-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py love
python3 learning/courses/love-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/love-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/love-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-love-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The safety gate** is `x.gate` in `course/book.json`: no technique of pressure, no checking or tracking a partner,
  no stay-or-leave, no diagnosis, no legal or medical advice, nothing explicit, no list of red flags, no score.
  It reads source titles too, so a title with the word for the end of a marriage needs "study" in its line.
- **Levels:** every unit places at least one finding as settled, promising or not shown.
- **Unit 13 is the safety unit.** Re-read its sources before any change: hotline wording and numbers age.
- No person has tried any of the thirteen tasks.
