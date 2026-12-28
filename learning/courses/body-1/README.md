# Learning Health and Fitness (body-1)

The first book of the Care quadrant: *A week that keeps you well*. Thirteen units for an adult with no training
plan and no gym, on movement, strength, mobility, rest, sleep and food. Nora, an invented example person, fills in
her ordinary week unit by unit.

Each unit has the problem, before you start (safety), the example, the idea, a worked example, your turn, the habit,
today, where this comes from (each source quoted and dated), check yourself, your week (seven day cards) and answers.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book. Edit this and nothing made from it. Shape: `schema.json` |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines the book quotes |
| `units/<id>/` | `chapter.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/body/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes a person accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/calc.py` | Recomputes a line of arithmetic as printed, clock times included |
| `tools/figures.py` | Draws the pictures |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/test_body.py` | Tests: each plants the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/body-1/tools/build.py
python3 learning/courses/body-1/tools/check.py          # no model
uv run learning/courses/body-1/tools/check.py --blind   # + the local blind reader, one run at a time across sessions
python3 learning/courses/body-1/tools/test_body.py
python3 learning/tools/check_guide.py body
python3 learning/courses/body-1/tools/storymaker.py --course body-1 --dry-run
python3 learning/courses/body-1/tools/storymaker.py --course body-1                      # send new or changed chapters
python3 learning/courses/body-1/tools/storymaker.py --course body-1 --read u04-strength  # read one back
```

## Rules this book adds

- **A habit is an idea of kind `skill` with `x.habit`** (`does`, `times`, `every`, `log`). It is offered and marked,
  never quizzed. `log` is `self`, or an Apple Health measure such as `health:steps`.
- **Safety comes before the work** in every unit, and the book sends the reader to a doctor instead of guessing.
- **No weight goals, diets or supplements.** A claim says no more than its source does.
- **Sources go out of date.** The Physical Activity Guidelines' supplement on steps and strength is due in 2027:
  read units 1, 4 and 12 again when it appears.
