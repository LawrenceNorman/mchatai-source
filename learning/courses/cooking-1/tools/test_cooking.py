"""python3 -m unittest learning/courses/cooking-1/tools/test_cooking.py   Each test plants the mistake a check exists for."""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import calc  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402
import nutrition  # noqa: E402
import recipes  # noqa: E402

COURSE = build.load()


def recipe_problems(r):
    report = check.Report()
    check.check_recipe(r, COURSE, report)
    return " | ".join(report.problems)


def planted(rid, change, again=True):
    """A recipe with a mistake in it; its computed part is made again, so only the planted mistake is left to find."""
    r = copy.deepcopy(recipes.load(rid))
    change(r)
    if again:
        r["x"] = nutrition.compute(r)
    return recipe_problems(r)


def ingredient(r, food):
    return next(i for i in r["ingredients"] if i["food"] == food)


def unit_problems(uid, change):
    course = copy.deepcopy(COURSE)
    before, report = set(), check.Report()
    for unit in course["units"]:
        if unit["id"] == uid:
            change(unit)
            check.check_unit(course, unit, build.chapter_markdown(course, unit), before, report)
            return " | ".join(report.problems)
        before |= {i["id"] for i in unit["ideas"]}


class Worked(unittest.TestCase):
    def test_lines(self):
        for text, bad in (("in a bowl = 1,456 ÷ 4 = 364 mg", 0), ("in a bowl = 1,456 ÷ 4 = 354 mg", 1),
                          ("rice on = 6:30 pm − 50 min = 5:40 pm", 0), ("rice on = 6:30 pm − 50 min = 5:50 pm", 1)):
            c = calc.Calc()
            c.line(text)
            self.assertEqual(len(c.problems), bad, text)


class Recipes(unittest.TestCase):
    def test_every_recipe_as_it_stands(self):
        for r in recipes.everything():
            self.assertEqual(recipe_problems(r), "", r["id"])

    def test_a_typed_nutrition_line_is_found(self):
        def change(r):
            r["x"]["facts"] = r["x"]["facts"].replace("290 calories", "240 calories")
        self.assertIn("facts is not what", planted("u09-chicken-lemon", change, again=False))

    def test_a_dropped_note_is_found(self):
        self.assertIn("note is not what", planted("u11-mac-cheese", lambda r: r["x"].update(note=""), again=False))

    def test_a_dropped_allergen_is_found(self):
        self.assertIn("contains is not what", planted("u12-yogurt-flatbread", lambda r: r["x"].update(contains=["milk"]), again=False))

    def test_grams_that_do_not_match_the_spoon(self):
        self.assertIn("printed 60", planted("u11-big-salad", lambda r: ingredient(r, "olive-oil").update(grams=60, qty=2)))

    def test_undercooked_chicken(self):
        self.assertIn("165°F", planted("u09-chicken-lemon", lambda r: r.update(steps=[s.replace("165°F", "150°F") for s in r["steps"]])))
        self.assertIn("needs 165°F", planted("u09-chicken-lemon", lambda r: r.update(safeTemp=[145])))

    def test_kidney_beans_without_the_boil(self):
        self.assertIn("30-minute boil", planted("u07-bean-chili", lambda r: r.update(steps=[s.replace("boil hard for thirty minutes", "simmer") for s in r["steps"]])))
        self.assertIn("slow cooker", planted("u07-bean-chili", lambda r: r["steps"].append("Or use a slow cooker all day.")))

    def test_dry_rice(self):
        self.assertIn("cups of water", planted("u08-chickpea-curry", lambda r: ingredient(r, "water").update(qty=1, grams=237)))

    def test_an_ingredient_nobody_uses(self):
        self.assertIn("never used", planted("u06-risotto", lambda r: r.update(steps=[s.replace("lemon juice", "salt") for s in r["steps"]])))

    def test_a_way_down_that_exaggerates(self):
        self.assertIn("way down", planted("u06-risotto", lambda r: r["wayDown"]["satfat"].update(drop=60)))

    def test_a_scolding_note(self):
        def change(r):
            r["wayDown"]["satfat"]["text"] = "This is unhealthy, so be careful!"
        self.assertIn("scolding", planted("u11-mac-cheese", change))

    def test_a_recipe_that_says_it_was_cooked(self):
        self.assertIn("says it was cooked", planted("u03-omelette", lambda r: r.update(tested=True)))

    def test_added_sugar_and_the_sweet_side(self):
        r = copy.deepcopy(recipes.load("u13-pan-apples"))
        ingredient(r, "maple-syrup").update(qty=6, grams=120)
        self.assertIn("addedSugars", nutrition.CEILING["dish"])
        self.assertGreater(100 * sum(nutrition.amount(i, "addedSugars") for i in r["ingredients"]) / 4 / 50, 15)

    def test_seafood_and_nuts_do_not_count_as_rich(self):
        salmon = recipes.load("u09-salmon-peas")
        self.assertLess(salmon["x"]["percentDV"]["satfatCounted"], salmon["x"]["percentDV"]["satfat"])

    def test_diet_words(self):
        self.assertEqual(recipes.load("u06-pasta-greens")["x"]["diet"], [])          # Parmesan is set with rennet
        self.assertIn("vegan", recipes.load("u08-chickpea-curry")["x"]["diet"])
        self.assertIn("pescatarian", recipes.load("u09-salmon-peas")["x"]["diet"])


class Foods(unittest.TestCase):
    CUPS = {"cup": 1, "tbsp": 1 / 16, "tsp": 1 / 48}

    def test_unit_weights_agree_with_usda(self):
        """A spoon or cup weight is one USDA prints for that food, or follows from one (1 cup = 16 tbsp = 48 tsp), within 15%."""
        checked = 0
        for key, f in nutrition.FOODS.items():
            per_cup = [p["grams"] / p["amount"] / self.CUPS[p["unit"].split(",")[0].split(" ")[0]] for p in f["usdaPortions"]
                       if p["unit"].split(",")[0].split(" ")[0] in self.CUPS and p["amount"]]
            for unit, grams in f["units"].items():
                if unit in self.CUPS and per_cup:
                    checked += 1
                    self.assertTrue(any(abs(grams / self.CUPS[unit] - c) <= 0.15 * c for c in per_cup), f"{key} {unit} {grams} {per_cup}")
        self.assertGreater(checked, 40)


class Chapters(unittest.TestCase):
    def test_built_files_are_up_to_date(self):
        for unit in COURSE["units"]:
            folder = build.COURSE_DIR / "units" / unit["id"]
            self.assertEqual((folder / "chapter.md").read_text(), build.chapter_markdown(COURSE, unit), unit["id"])
            self.assertEqual((folder / "recipes.md").read_text(), build.recipes_markdown(COURSE, unit), unit["id"])

    def test_every_figure_is_drawn(self):
        for unit in COURSE["units"]:
            for name, spec in unit["figures"].items():
                self.assertTrue(figures.draw(spec).startswith("<svg"), f"{unit['id']} {name}")

    def test_a_habit_is_never_quizzed(self):
        for unit in COURSE["units"]:
            habits = {i["id"] for i in unit["ideas"] if "habit" in i.get("x", {})}
            self.assertFalse(habits & {q["concept"] for q in unit["quiz"]}, unit["id"])

    def test_a_wellness_line_under_the_wrong_level(self):
        self.assertIn("printed under settled", unit_problems("u08-spices", lambda u: u["forYou"][0].update(level="settled")))

    def test_a_wellness_fact_without_a_source(self):
        def change(u):
            u["cites"] = [c for c in u["cites"] if "u04.memory" not in c["ideas"]]
        self.assertIn("no source quote", unit_problems("u04-greens", change))

    def test_an_invented_quote(self):
        self.assertIn("quote not in", unit_problems("u08-spices", lambda u: u["cites"][0].update(quote="Turmeric is good for the brain.")))

    def test_a_banned_claim(self):
        def change(u):
            u["forYou"][0]["text"] += " This superfood protects your brain."
        self.assertIn("claim: 'superfood'", unit_problems("u08-spices", change))

    def test_a_wrong_food_value(self):
        self.assertIn("spinach vitaminK", unit_problems("u04-greens", lambda u: u["usda"][0].update(prints="502%")))


class Audiobook(unittest.TestCase):
    """body-1's first audiobook left out a line in every unit and no check of the audio noticed."""

    def test_every_sentence_of_the_chapter_is_read(self):
        import json, re, audiobook
        flat = lambda s: re.sub(r"\W+", "", re.sub(r"\]\([^)]*\)", "", s))
        for unit in json.loads((audiobook.COURSE / "course.json").read_text())["units"]:
            chapter = audiobook.chapter(unit)
            read, rest = chapter.split("## Where this comes from")
            read += rest.split("\n## Next")[1].split("\n## ")[0]
            read = re.sub(r"<!--.*?-->|^# .*$|^\*\*What this unit uses.*$|^```.*$|←.*$", "", read, flags=re.M)
            said = flat(" ".join(s for para in audiobook.script(chapter) for s in para))
            missing = [x for line in read.split("\n") if not line.startswith("|")
                       for x in re.split(r"(?<=[.!?])\s+", line.lstrip("-#!0123456789. ")) if flat(x) not in said]
            missing += [c for line in read.split("\n") if line.startswith("|") and "---" not in line
                        for c in line.strip("|").split("|") if flat(c).lower() not in said.lower()]
            self.assertEqual(missing, [], unit["id"])

    def test_the_voice(self):
        import audiobook
        for text, said in {"1⅔ cups canned tomatoes (400 g)": "one and two thirds cups canned tomatoes.",
                           "¾ cup yogurt (184 g)": "three quarters of a cup yogurt.", "165°F": "one hundred and sixty-five degrees.",
                           "Serves 4 · 25 minutes": "Serves four. twenty-five minutes."}.items():
            self.assertEqual(audiobook.voice(audiobook.plain(text)), said)


if __name__ == "__main__":
    unittest.main()
