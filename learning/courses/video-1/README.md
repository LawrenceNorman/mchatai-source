# Learning Video, Book 1: A minute worth watching (course `video-1`)

Thirteen units for an adult with a phone. Nell Arroyo makes one short film for her brother Theo about Emil Baptiste's
shoe repair shop on Fennel Street, Larkin Bend (all invented). Each unit ends in a clip the reader shoots. State and findings:
`mchatai_macOS/docs/LEARN_VIDEO_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/video/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/video-1/tools/build.py
python3 learning/courses/video-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/video-1/tools -p 'test_*.py'
uv run learning/courses/video-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py video
python3 learning/courses/video-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/video-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/video-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-video-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The safety gate** (`x.gate` in `course/book.json`): no filming while driving, at height, near the edge of water or
  walking backward; nobody filmed who hasn't been asked; children only with a parent's yes; no app or product named;
  nothing to buy.
- **Untested:** every task in `does` says `"tested": false` until a person has shot it.
- **What ages:** unit 10's years for old music are the United States rule as read in 2026. Unit 9's reading speed is
  the BBC's guide as read in 2026.
- **No `tools/extra.py`:** this book needed no calculation of its own.
