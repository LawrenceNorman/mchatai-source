# Learning Money, Book 1 (course `money-1`)

Thirteen units of personal money for an adult in the United States: *One household, one year*. Each unit ends in a
number of the reader's own worked out on paper and one small habit. The running example is Rosa Delgado and Ben
Hartley, an invented couple who rent in the invented town of Harlow Bend, through the twelve months of 2026. State
and findings: `mchatai_macOS/docs/LEARN_MONEY_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course/outline.md` | The outline of the thirteen units. The household's carried numbers and the choices made while writing are in the notes doc (§2 and §14). Read both before changing a unit. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. Empty: the blind check has not run. |
| `../../guides/money/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book's own functions: `tools/extra.py`. |

From `mchatai-source/`:

```bash
python3 learning/courses/money-1/tools/build.py
python3 learning/courses/money-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/money-1/tools -p 'test_*.py'
uv run learning/courses/money-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py money
python3 learning/courses/money-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/money-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/money-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-money-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** (`x.gate` in `course/book.json`, eight rules, run on every chapter): no product, fund, company, coin or
  app is named; nothing is recommended as a choice; a return is never promised (a sentence with "if", "suppose" or
  "not" passes); nothing asks the reader to put real figures into an app; the book never asks for a password, a PIN or
  an account number; no "you should"; no word that shames.
- **The levels.** `x.evidence` is true: every unit places at least one finding as settled, promising or not shown, each
  with a quoted line in `sources/`. The book has 23 settled, 3 promising and 12 not shown.
- **Untested.** Nothing is marked untested. Every task is a number of the reader's own on paper, checked against its
  points by the reader.
- **What ages.** `x.dated` is true: every cited figure carries its year, and the household's year is 2026. These go
  stale each year and are fetched again before a new edition: the brackets and the standard deduction (`irs-2026`),
  the payroll tax rates (`irs-fica`), the plan limit (`irs-401k-2026`), the out-of-pocket ceilings (`hc-oop`), the
  inflation figure (`bls-cpi`) and the Social Security adjustment (`ssa-cola`), the savings and loan rates
  (`fdic-rates`, `fed-g19`), the household surveys (`fed-shed-2025`, `bls-cex-2025`) and the deposit insurance limit
  (`fdic-insurance`). The Labor Department's fee example (`dol-fees`) is from 2019 and is recomputed in unit 9.
- **Numbers.** Every worked line, answer and procedure key is recomputed by `tools/check.py`. A number a chapter states
  outside a fenced line (a payment a helper ran, a table cell, a point of a figure) is recomputed in
  `tools/test_extra.py`, one test per unit. Change a household number and both will say where it is used.
- **This book's functions** (`tools/extra.py`): `minimum_path`, `minimum_months`, `minimum_interest` (a card paid at
  its minimum), `balance_after` (a balance after fixed payments), `with_fee` and `fee_share` (growth less a yearly fee).
- **Length.** A chapter must stay between 1,500 and 2,300 words with its lists. Most are within 100 words of the top,
  so a new paragraph needs a cut somewhere else.
