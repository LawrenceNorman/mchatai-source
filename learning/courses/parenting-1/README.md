# Raising Children, Book 1: Warm, steady and curious (course `parenting-1`)

Thirteen units for anyone with a child in their life, from birth to the teens. The running example is an invented family,
Priya Rao and Joel Marsh with Zoe, Caleb, Mina and Otis, in the invented town of Alder Falls. State and findings:
`mchatai_macOS/docs/LEARN_PARENTING_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/parenting/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book has no `extra.py`; its own test is `tools/test_extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/parenting-1/tools/build.py
python3 learning/courses/parenting-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/parenting-1/tools -p 'test_*.py'
uv run learning/courses/parenting-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py parenting
python3 learning/courses/parenting-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/parenting-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/parenting-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-parenting-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **Safety lines** (sleep, choking, water, car seats, driving, medicine, fever, crying, a crisis) are quoted word for word with
  their year. `tools/test_extra.py` fails if one is not. When a unit cites a new safety source, add its key to `SAFETY` there.
- **The gate** in `course/book.json` (14 patterns): no dose, no diagnosis, no milestone as a deadline, no score on a child or a
  parent, nothing soft in a baby's bed, no brand. A sentence that says "never" is allowed.
- **Every unit places a finding** with its level: `settled`, `promising` or `notShown`. The words are explained in unit 1.
- **What ages first:** the pages of the American Academy of Pediatrics and MedlinePlus (units 2, 3, 6, 7 and 9 to 13), and the
  phone numbers in units 11 to 13 (988, 1-833-852-6262, 1-800-222-1222). Read them again before a new edition.
