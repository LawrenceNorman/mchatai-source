# Working with People, Book 1 (course `work-1`)

A year at one job: how people work together, in thirteen units. Amara, her colleagues and Wrenfield Paper Goods are invented.
State and findings:
`mchatai_macOS/docs/LEARN_WORK_BOOK.md`.

| File | What it is |
|---|---|
| `course/book.json` | The book: title, sources, the safety gate, what the audiobook needs. Edit this. |
| `course/uNN-<slug>.md`, `.json` | A unit's prose and its lists. Edit these. |
| `course.json`, `units/<unit>/chapter.md`, `quiz.json`, `days.json`, `figures/` | Made by `tools/build.py`. Do not edit. |
| `sources/<key>.txt` | The quoted lines of each source, written by `tools/fetch.py` from the page. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `../../guides/work/` | The map, the materials and the daily program, made by `tools/build.py`. |
| `tools/` | The kit shared by the nine books of 2026-12-30 (same files in each). This book adds no functions of its own. |

From `mchatai-source/`:

```bash
python3 learning/courses/work-1/tools/build.py
python3 learning/courses/work-1/tools/check.py --notes
python3 -m unittest discover -s learning/courses/work-1/tools -p 'test_*.py'
uv run learning/courses/work-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py work
python3 learning/courses/work-1/tools/pictures.py DIR [--upload]   # after a drawing changes; --upload publishes
python3 learning/courses/work-1/tools/storymaker.py        # sends new and changed chapters; --dry-run | --read <unit>
python3 learning/courses/work-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-work-1-en   # its docstring has the rest
```

- **A new source:** `tools/fetch.py URL --save <key> "exact words"`, then add `<key>` to `sources` in `course/book.json`.
- **The gate** (`x.gate` in `course/book.json`): no employment-law, contract, pay-law or immigration advice. A sentence that touches one of these, or harassment or a health need, must name who to ask in the same sentence.
- **Levels:** every unit places at least one finding as `settled`, `promising` or `notShown`. For the journal studies only the PubMed abstract was read.
- **PubMed** refuses the script. Fetch the same record from `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=PMID&rettype=abstract&retmode=text`; `--save` takes only words that stand on one line of it. Look for a correction or a retraction before you use a study.
- **What ages:** four figures: job tenure (unit 1), the count of studies in the feedback review (3), working at home (7), clerks' pay (9). Also the agency pages, read in 2026.
