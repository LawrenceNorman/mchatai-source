# learning/

Content for the mchatai.com education services (Phase ED, `mchatai_macOS/docs/EDUCATION_CLOUD_SERVICES.md`):
quizzes made from a source text, checked by a second model family, and answers graded against a rubric. web-api
(`mchataiweb/cloudrun/services/web-api/src/learning*.js`) reads these files over HTTPS every 5 minutes, so a change
here ships with no redeploy.

| File | What it holds |
|---|---|
| `cloud-services.json` | Which model plays each role (from `llm-catalog/providers/`), limits, review intervals |
| `prompts/quiz-writer.md` | How questions are written: quoted evidence, levels, fair distractors |
| `prompts/quiz-checker.md` | The blind check by a different model family, open-book and closed-book |
| `prompts/grade-answer.md` | Rubric grading of short, essay and spoken answers |
| `schemas/quiz-set.v2.schema.json` | Quiz set v2, a superset of the Quiznect applet's question |

## Courses (Phase LE, `mchatai_macOS/docs/LEARN_SPANISH_COURSE_PLAN.md`)

A course is one file that every format is made from and checked against: the chapter, the dual-language audio,
the quiz set, the speaking mission, the daily cards. No app reads a course file yet.

| File | What it holds |
|---|---|
| `courses/<id>/course.json` | The units: scene, what the learner can do, the one idea, the words, and later the prose |
| `courses/<id>/reading-ladder.json` | The Library's titles in order of difficulty. Made by `rate_book_level.py`; never edited by hand |
| `schemas/course.v1.schema.json` | The shape of a course file |
| `tools/check_course.py` | `python3 learning/tools/check_course.py spanish-1`: shape, a word belongs to one unit, the word cap, mission lines. Add `--common` (with `uv run`) for how common the words are |
| `tools/test_check_course.py` | `python3 -m unittest learning/tools/test_check_course.py` |
| `tools/test_check_spanish.py` | `uv run learning/tools/test_check_spanish.py`: the blind reader's plumbing with a stand-in reader, and its retries with a stand-in for the model call (no model) |
| `tools/rate_book_level.py` | `uv run learning/tools/rate_book_level.py <Library build folders>`: how many common words a reader needs for a book |
| `tools/course_outline.py` | A course file as a page a person can read |
| `tools/spanish_words.py`, `tools/sources.json` | Words, dictionary forms, and the pinned frequency list. The list is downloaded into `tools/.cache/` (git-ignored) and is never committed: its licence is share-alike |
| `tools/spanish_verbs.py` | Present and preterite forms of every taught verb (five persons, no vosotros), and the `grammar` key that opens each form |
| `tools/check_spanish.py` | `uv run learning/tools/check_spanish.py spanish-1 --unit u02-cafe`: the three Spanish checks on every Spanish line of a unit (taught before used, grammar in scope, a blind reader). `--fixture tools/fixtures/spanish-checks.json` is the gate: 20 bad rejected, 20 good passed. A dialogue or story line the reader understood differently alone gets a second look with the three lines before it. A reader that gives no answer is asked twice more, each try different (`local-checks.json` → `retries`); the last try answers without thinking, and such a verdict is marked and counted. Accepted disputes (Mexican usage taught on purpose, or correct Spanish the reader marked wrong, each with its reason) live in `courses/<id>/reader-accepted.json`: listed, not counted |
| `local-checks.json`, `prompts/spanish-*.md` | The blind reader: a local Ollama model from another family than the writer's, free. Its verdicts are cached in `tools/.cache/`. web-api never reads these prompts (it reads only the prompts its roles name) |
| `tools/build_unit.py` | `uv run learning/tools/build_unit.py spanish-1 u02-cafe [--blind] [--audio <Library build folder>]`: a unit's chapter, quiz set, TouchLanguage persona, and the audiobook builder's inputs, into `courses/<id>/units/<unit>/`. `build_unit.py spanish-1 book --audio <folder>` writes the audio inputs for the whole book: every written unit, three parts each (dialogue, say-it lines, story) |

Before changing a model: `python3 learning/tools/check_services.py` (the model must be active in the catalog, and the
checker must stay a different provider from the writer). After changing anything here, refresh web-api's frozen
fallback copy: `node mchataiweb/cloudrun/services/web-api/scripts/snapshot-learning.mjs`.
