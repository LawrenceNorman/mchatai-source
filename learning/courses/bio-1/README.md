# Learning Biology (bio-1)

The first book of *Learning Biology*: *One ordinary day*. Thirteen units for an adult with no science behind them, on
how a body works from the cell up: food, energy, blood, breath, movement, nerves, hormones, microbes, immunity, genes
and evolution. Mina, an invented letter carrier, goes through one day, and each unit explains one thing that happens
in it.

Each unit has the problem, the example, the idea, a worked example, the steps to put in order, your turn, today, where
this comes from (each source quoted and dated), check yourself, your week (seven day cards) and answers.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book. Edit this and nothing made from it. Shape: `schema.json` |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines the book quotes |
| `units/<id>/` | `chapter.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/biology/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes a person accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/calc.py` | Recomputes a line of arithmetic as printed; copies DNA, reads codons, works crosses |
| `tools/figures.py` | Draws the pictures |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/pictures.py` | Draws the figures as PNGs and, on the owner's word, uploads them |
| `tools/audiobook.py` | Makes the audiobook builder's script; the voice is a free local one |
| `tools/test_bio.py` | Tests: each plants the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/bio-1/tools/build.py
uv run learning/courses/bio-1/tools/check.py            # no model
uv run learning/courses/bio-1/tools/check.py --notes    # + word counts and the lines a person should read
uv run learning/courses/bio-1/tools/check.py --blind    # + the local blind reader, one run at a time across sessions
python3 learning/courses/bio-1/tools/test_bio.py
python3 learning/tools/check_guide.py biology
python3 learning/courses/bio-1/tools/storymaker.py --course bio-1 --dry-run
python3 learning/courses/bio-1/tools/storymaker.py --course bio-1                 # send new or changed chapters
python3 learning/courses/bio-1/tools/storymaker.py --course bio-1 --read u02-dna  # read one back
python3 learning/courses/bio-1/tools/pictures.py DIR [--upload]                   # after a drawing changes
python3 learning/courses/bio-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-bio-1-en
```

## Rules this book adds

- **A mechanism is a sequence.** Each unit has a `sequence`: the steps in the right order. The chapter prints them
  shuffled, and the blind reader has to order them too.
- **What is not arithmetic is still computed.** A DNA copy, a protein or a cross printed in a chapter has a `verify`
  entry, and `calc.py` works it out from the genetic code or the parents.
- **It explains, it does not advise.** No diagnosis, treatment, supplement, or claim to boost immunity. Where a
  reader might have a problem of their own, the book sends them to a doctor.
- **Vaccines and evolution are taught as settled science**, each claim with its source.
- **No OpenStax.** Its pages forbid use with generative AI without permission, so the book neither quotes nor cites it.
