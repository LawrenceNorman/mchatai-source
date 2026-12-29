# Learning Cooking (cooking-1)

The first cooking book: *Twelve techniques and a table*. Thirteen units for an adult who can follow a recipe and was
never taught why it works. Theo, an invented example person, cooks for three in a small rented kitchen.

Each unit has the problem, before you start (safety), the example, the idea, one dish, a worked example, your turn, the
habit, the story, what it does for you, today, where this comes from (each source quoted and dated), check yourself, your
week (seven day cards) and answers. A second book, *The Recipes*, holds two more recipes for each unit.

**No recipe here has been cooked as written.** They are checked by arithmetic, the books say so, and each record carries
`"tested": false`. Set it to true only when a person has cooked it and says so.

## Files

| Path | What it is |
|---|---|
| `course.json` | The one source of the book's text. Edit this and nothing made from it. Shape: `schema.json` |
| `recipes/<id>.json` | One record for each of the 39 recipes. Edit everything but `x`, which is computed |
| `sources/<key>.txt` | For each source: title, publisher, date, address, and only the lines the book quotes |
| `sources/fdc/foods.json` | The USDA values and household weights of the foods used (made by `tools/make_foods.py`) |
| `units/<id>/` | `chapter.md`, `recipes.md`, `quiz.json`, `days.json`, `figures/*.svg` (made) |
| `../../guides/cooking/` | `guide.json`, `materials.json`, `program.json` (made) |
| `reader-accepted.json` | Blind-reader disputes that were accepted, each with its reason |
| `tools/build.py` | Makes every made file |
| `tools/check.py` | The checks |
| `tools/nutrition.py` | A recipe's facts line, good-source words, diet, allergens and small note, from its ingredients |
| `tools/recipes.py` | Prints a recipe; run it to compute `x` again after an edit |
| `tools/calc.py` | Recomputes a line of arithmetic as printed, clock times included |
| `tools/figures.py` | Draws the pictures |
| `tools/storymaker.py` | Puts the chapters in StoryMaker, or replaces the ones that changed |
| `tools/test_cooking.py` | Tests: each plants the mistake a check exists for |

## Commands

Run from `mchatai-source/`:

```bash
python3 learning/courses/cooking-1/tools/recipes.py        # after editing a recipe: compute its x again
python3 learning/courses/cooking-1/tools/build.py
python3 learning/courses/cooking-1/tools/check.py          # no model
uv run learning/courses/cooking-1/tools/check.py --blind   # + the local blind reader, one run at a time across sessions
python3 learning/courses/cooking-1/tools/test_cooking.py
python3 learning/tools/check_guide.py cooking
python3 learning/courses/cooking-1/tools/storymaker.py --dry-run
python3 learning/courses/cooking-1/tools/storymaker.py                      # send new or changed chapters
python3 learning/courses/cooking-1/tools/storymaker.py --recipes            # the same for The Recipes
python3 learning/courses/cooking-1/tools/storymaker.py --read u08-spices    # read one back
```

## Rules this book adds

- **A wellness statement has a level and a source.** It is a `fact` idea with `x.evidence` (`settled`, `promising`,
  `notShown`) and is printed under that level. A popular claim the evidence doesn't support is said once, kindly.
- **A recipe's numbers are computed, never typed.** "A good source of" and "high in" borrow the FDA's 10% and 20% cutoffs.
- **The small note is one gray line, and it never scolds.** It appears when a serving passes the FDA's ceilings for food
  called "healthy" (21 CFR 101.65), says what the number comes from, and gives one way down that the checker computes. If
  more than a third of the recipes carry one, change the food.
- **Safety before flavor:** the temperature is in the method, dried beans are soaked and boiled hard for 30 minutes, and
  eggs are cooked until set.
- **Sources go out of date.** Read units 3, 8, 9, 12 and 13 again when a large new trial or new guidelines appear.

## The audiobook

`python3 learning/courses/cooking-1/tools/audiobook.py DIR` writes the script and the config for the Library's builder; its
docstring has the rest of the steps. Local voice only. Run it again after any change to a chapter.
