# Writing and Speaking, Book 1 (course `writing-1`)

Thirteen units on saying the point and then stopping, in writing and aloud. The running example is Nadia Ferris,
front desk at the invented Larkin Street Pool in Brindle Harbor, through one year. State and findings:
`mchatai_macOS/docs/LEARN_WRITING_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/writing/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/writing-1/tools/build.py
python3 learning/courses/writing-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/writing-1/tools -p 'test_*.py'
uv run learning/courses/writing-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py writing
python3 learning/courses/writing-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/writing-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/writing-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-writing-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **This book obeys itself.** `tools/test_extra.py` holds the built chapters to the rules the book teaches (no own
  sentence past 25 words, the point in the first paragraph, no exclamation marks or em dashes, every draft's counts
  recomputed). Run it after any edit; `check.py` does not see these.
- **Drafts** are the `>` blocks in a unit's worked example. Each needs a matching entry in the unit json's `drafts`
  (words, sentences, longest) and its word count stated in the prose. `tools/extra.py` does the counting.
- **Gate:** `x.gate` in `course/book.json`. It also reads source titles, addresses and quoted lines, so a product
  name in a web address trips it.
- **No findings levels** (not an `evidence` book). All 13 tasks are `"tested": false`.
- **What ages:** the web pages quoted; the town year 2027 in the example.
