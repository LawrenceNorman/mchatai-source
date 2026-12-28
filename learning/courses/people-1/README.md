# Staying Close, Book 1 (course `people-1`)

Keeping in touch, listening, and a hard conversation. Thirteen units; each ends in one small thing done with a real
person. Every person in it is invented. State and findings: `mchatai_macOS/docs/LEARN_PEOPLE_BOOK.md`.

| File | What it is |
|---|---|
| `course.json` | The one file everything is made from. Its shape is `schema.json`. Edit this. |
| `units/<unit>/chapter.md`, `quiz.json`, `days.json` | Made by `tools/build.py`. Do not edit. |
| `sources/<id>.txt` | The quoted lines of each source, with a few words around them. Not whole pages. |
| `reader-accepted.json` | Disputes with the blind reader that were accepted, each with its reason. |
| `hear.json` | Words for the ear: each drawing and table as the audiobook says it. |
| `../../guides/people/` | The map, the materials and the daily program, made by `tools/build.py`. Not in `guides/index.json`. |

From `mchatai-source/`:

```bash
python3 learning/courses/people-1/tools/build.py
python3 learning/courses/people-1/tools/check.py --notes          # --help-lines lists every "where to turn" line
python3 -m unittest discover -s learning/courses/people-1/tools -p 'test_*.py'
uv run --with simplemma==2.0.0 learning/courses/people-1/tools/check.py --blind      # local model, waits for the lock
python3 learning/tools/check_guide.py people                      # one known line: index.json does not list the guide
python3 learning/courses/people-1/tools/storymaker.py status      # push | replace <unit> "<reason>" | read <unit>
```

- **Audiobook:** `tools/audiobook.py` writes its script; the docstring has the build, check and publish commands.
- **Habits** are kind `skill` with `x.habit { does, times, every, log }`. They are never quizzed.
- **Numbers:** the book has almost no arithmetic, so nothing is recomputed. Its few numbers are facts, checked by quote.
- **A new source:** add it to `sources` in `course.json`, and put the quoted line, copied from the page, in `sources/<id>.txt`.
