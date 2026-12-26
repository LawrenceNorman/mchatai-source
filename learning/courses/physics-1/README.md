# Learning Physics, Book 1: Mechanics (`physics-1`)

A course that gets you predicting what a thing will do, with numbers and units, a little each day: thirteen units
from measuring to waves. The plan, what each check found and what waits for a person:
`mchatai_macOS/docs/LEARN_PHYSICS_BOOK.md`.

## Files

| File | What it is |
|---|---|
| `course.json` | The one file every format is made from: the constants table (each with its source), the links to *A Pivotal History of Physics*, and the units. Its shape: `schema.json`. |
| `units/<id>/` | Made by the builder, never edited by hand: `chapter.md`, `quiz.json` (quiz-set v2), `days.json` (seven day cards), `figures/*.svg`. |
| `tools/qty.py` | The units engine (pint): works every quantity with its unit, refuses a wrong unit or too many or too few figures, prints the working lines. |
| `tools/figures.py` | The drawings, from worked values: graphs, force diagrams, vectors, levers, circles, a tank, a pendulum. |
| `tools/build.py` | The builder: units, then the map and the materials list. |
| `tools/check.py` | The checks (below); `--blind` adds the local blind reader. |
| `tools/test_physics.py` | Tests of the engine, the built files and the shared shapes. |
| `tools/storymaker.py` | Puts the book in StoryMaker over mChatAI+'s debug tunnel, replaces a chapter, reads one back. |
| `reader-accepted.json` | Blind-reader disputes a person accepted, each with its reason. |
| `../../guides/physics/guide.json`, `materials.json` | The map of ideas and the materials list, made from `course.json`. |

## Commands

Run from `mchatai-source`. Each script carries its own dependencies (`uv run` installs them).

```bash
uv run learning/courses/physics-1/tools/build.py                      # every unit, the map and the materials list
uv run learning/courses/physics-1/tools/build.py --unit u07-friction-circles
uv run learning/courses/physics-1/tools/check.py                      # every check that needs no model; exits 1 on a problem
uv run learning/courses/physics-1/tools/check.py --blind              # + the blind reader (local model, shared lock)
uv run --script learning/courses/physics-1/tools/test_physics.py      # the tests
uv run --with pint==0.24.4 learning/courses/physics-1/tools/storymaker.py push      # needs mChatAI+ running
uv run --with pint==0.24.4 learning/courses/physics-1/tools/storymaker.py replace u07-friction-circles "reason"
```

## What the checks look at

- Every quantity is worked by code with its unit. An answer whose unit comes out wrong, or that keeps more figures
  than its least precise input allows (one more with `guard`), or fewer than one less, stops the build.
- Every number printed in a chapter, outside "Read around this", is one the code worked, a slip the code worked for a
  wrong option, a whole number up to 20, a power of ten, or listed in the unit's `plain` with its reason.
- No unit uses a word, symbol or unit symbol that a later unit teaches.
- Each unit opens with a prediction whose wrong option names the common wrong idea, before any working.
- Every "Read around this" and every repeated fact quotes its chapter word for word (the chapters are read through
  the tunnel into `tools/.cache/history/`, not committed). The *heat is energy* volume has no chapters and is never linked.
- Quizzes: four different options, one key, a named wrong idea on every concept question, three worked slips on every
  procedure question, a quote from the chapter.
- Days: seven, each with something new, a review and a thing to do; no guilt words.
- Ideas: one id per idea, needs that come earlier, no loops, a sentence of the chapter that teaches it, a question
  that checks it.
- Teaching text between 1,500 and 2,200 words.
- `--blind`: a local model of another family (`learning/local-checks.json`) answers every concept question without
  the chapter; a different answer is a dispute until fixed or accepted in `reader-accepted.json`.
