# Food and Nutrition, Book 1 (course `food-1`)

Read the label, weigh the headline, plan the week: thirteen units around one invented household on Alder Court,
Larkspur Bend, spring 2027. No qualified person has read it yet. State and findings:
`mchatai_macOS/docs/LEARN_FOOD_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/food/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/food-1/tools/build.py
python3 learning/courses/food-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/food-1/tools -p 'test_*.py'
uv run learning/courses/food-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py food
python3 learning/courses/food-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/food-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/food-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-food-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **Gate** (`course/book.json`, `x.gate`): no diagnosis, calorie or weight target, fast, cleanse, dose of the book's own,
  medicine change, home allergy test, or weighing task. Findings carry a level. Every task is untested.
- **What ages:** the Dietary Guidelines (2025 to 2030), the FDA "healthy" compliance date (25 February 2028), the
  help lines and their hours, and sources dated "read 2027".
