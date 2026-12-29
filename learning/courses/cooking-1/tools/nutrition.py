"""What a recipe's numbers, tags, facts line and little note are, all computed from its ingredients (cooking-1).

Nothing here is typed into a recipe: `compute(recipe)` returns it, build.py stores it in recipes/<id>.json and prints it,
and check.py computes it again. The rules, each with its source:

  amounts     grams × USDA FoodData Central values per 100 g (sources/fdc/foods.json). An ingredient that is partly thrown
              away (blanching water's salt, a pickle's brine) carries `kept`, the share that is eaten, with `keptWhy`.
  vitamins    USDA's values are for raw food. Cooking loses some of the vitamins that dissolve in water, so a cooked
              ingredient counts HALF its vitamin C and folate, and a boiled-and-drained one also half its potassium and
              magnesium. That is this book's own careful rule, not a measurement. An ingredient eaten raw says "raw".
  the words   "a good source of" at 10 to 19% of the Daily Value in a serving, "high in" at 20% or more (21 CFR 101.54).
              The FDA's rule is for one food's label, not for a cooked meal; the book borrows the cutoffs. Protein is left
              out, because the FDA's protein claim needs a correction for protein quality.
  the note    FDA's ceilings for food that may be called "healthy" (21 CFR 101.65): a meal 30% of the Daily Value for
              sodium, 20% for saturated fat and for added sugars; a dish that is not the whole meal 20%, 15% and 15%. As in
              the FDA's rule, saturated fat that belongs to nuts, seeds, soy and seafood is not counted against a recipe.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parents[1]
FOODS = json.loads((HERE / "sources" / "fdc" / "foods.json").read_text())["foods"]
# FDA Daily Values (sources/fdadv.txt)
DV = {"fiber": 28, "sodium": 2300, "satfat": 20, "addedSugars": 50, "vitaminA": 900, "vitaminC": 90, "vitaminK": 120, "folate": 400,
      "vitaminB12": 2.4, "vitaminD": 20, "calcium": 1300, "iron": 18, "potassium": 4700, "magnesium": 420}
GOOD = {"fiber": "fiber", "vitaminA": "vitamin A", "vitaminC": "vitamin C", "vitaminK": "vitamin K", "folate": "folate", "vitaminB12": "vitamin B12",
        "vitaminD": "vitamin D", "calcium": "calcium", "iron": "iron", "potassium": "potassium", "magnesium": "magnesium"}
CEILING = {"meal": {"sodium": 30, "satfat": 20, "addedSugars": 20}, "dish": {"sodium": 20, "satfat": 15, "addedSugars": 15}}
HALVED = {"raw": (), "cooked": ("vitaminC", "folate"), "drained": ("vitaminC", "folate", "potassium", "magnesium")}
SIDE = {"sodium": ("salty", "it"), "satfat": ("rich", "the saturated fat"), "addedSugars": ("sweet", "the added sugar")}
ALLERGENS = ["milk", "eggs", "fish", "shellfish", "tree nuts", "peanuts", "wheat", "soy", "sesame"]
SHOWN = 4            # the most nutrients the printed sentence names


def eaten(ing):
    return ing["grams"] * ing.get("kept", 1)


def amount(ing, nutrient):
    """What one ingredient brings to the whole pot."""
    food = FOODS[ing["food"]]
    if nutrient == "addedSugars":
        return eaten(ing) * food["per100g"].get("sugars", 0) / 100 if food.get("flag") == "added sugar" else 0
    v = eaten(ing) * food["per100g"].get(nutrient, 0) / 100
    return v / 2 if nutrient in HALVED[ing.get("how", "cooked")] else v


def counted(ing, nutrient):
    """The part the note's ceiling counts: the FDA leaves out saturated fat from nuts, seeds, soy and seafood."""
    if nutrient == "satfat" and FOODS[ing["food"]].get("flag") in ("nut", "soy", "seafood"):
        return 0
    return amount(ing, nutrient)


def short_name(food):
    names = {"salt": "the salt", "egg": "the eggs", "chickpeas": "the canned chickpeas", "italian-bread": "the bread", "whole-wheat-bread": "the bread",
             "butter": "the butter", "coconut-milk": "the coconut milk", "cheddar": "the cheddar", "parmesan": "the Parmesan", "soy-sauce": "the soy sauce",
             "chicken-thigh": "the chicken", "beef-chuck": "the beef", "olive-oil": "the olive oil", "hominy": "the hominy", "sugar": "the sugar",
             "honey": "the honey", "maple-syrup": "the maple syrup", "milk": "the milk", "baking-powder": "the baking powder", "yogurt": "the yogurt"}
    return names[food]


def compute(recipe):
    n = recipe["serves"]
    ings = recipe["ingredients"]
    total = {k: sum(amount(i, k) for i in ings) / n for k in ["calories", "protein", "fat", "satfat", "carbohydrate", "fiber", "sodium", "addedSugars", *GOOD]}
    percent = {k: 100 * total[k] / DV[k] for k in DV}
    percent["satfatCounted"] = 100 * sum(counted(i, "satfat") for i in ings) / n / DV["satfat"]
    limit = CEILING[recipe["role"]]
    higher = [k for k in ("sodium", "satfat", "addedSugars") if percent["satfatCounted" if k == "satfat" else k] > limit[k]]
    source = {k: ("high" if percent[k] >= 20 else "good") for k in GOOD if percent[k] >= 10}
    animals = {FOODS[i["food"]]["animal"] for i in ings} - {""}
    diet = (["vegan"] if not animals else []) + (["vegetarian"] if animals <= {"dairy", "egg", "honey"} else []) \
        + (["pescatarian"] if animals <= {"dairy", "egg", "honey", "fish"} else [])
    contains = {a for i in ings for a in FOODS[i["food"]]["contains"]}
    raw = sum(i["grams"] for i in ings if i["food"] not in ("water",))
    return {"nutrition": {k: round(v, 2) for k, v in total.items()}, "percentDV": {k: round(v, 1) for k, v in percent.items()},
            "higherIn": higher, "sourceOf": source, "goodSourceOf": [k for k in GOOD if source.get(k) == "good"], "highIn": [k for k in GOOD if source.get(k) == "high"],
            "diet": diet, "contains": [a for a in ALLERGENS if a in contains],
            "facts": facts_line(total), "good": good_line(percent), "note": note(recipe, higher), "foodGrams": round(raw)}


def near(v, step):
    return f"{int(step * round(v / step)):,}"


def facts_line(t):
    """Calories and sodium to the nearest 10, grams to the nearest whole gram; saturated fat to the half gram under 5 g."""
    sat = f"{round(t['satfat'] * 2) / 2:g}" if t["satfat"] < 5 else f"{t['satfat']:.0f}"
    sugar = f" · added sugar {t['addedSugars']:.0f} g" if t["addedSugars"] >= 0.5 else ""
    return (f"A serving: {near(t['calories'], 10)} calories · protein {t['protein']:.0f} g · fiber {t['fiber']:.0f} g · "
            f"sodium {near(t['sodium'], 10)} mg · saturated fat {sat} g{sugar}.")


def listed(words):
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def good_line(percent):
    ranked = sorted((k for k in GOOD if percent[k] >= 10), key=lambda k: -percent[k])
    high, good = [GOOD[k] for k in ranked if percent[k] >= 20][:SHOWN], [GOOD[k] for k in ranked if percent[k] < 20]
    if high:
        return f"High in {listed(high)}."
    return f"A good source of {listed(good[:SHOWN])}." if good else ""


def note(recipe, higher):
    """One grey sentence or two for each ceiling passed: which side, what most of it is, and the recipe's own way down."""
    out = []
    for k in higher:
        side, what = SIDE[k]
        parts = sorted(((counted(i, k), i["food"]) for i in recipe["ingredients"]), reverse=True)
        whole = sum(v for v, _ in parts)
        by = {}
        for v, f in parts:
            by[f] = by.get(f, 0) + v
        food, most = max(by.items(), key=lambda t: t[1])
        share = "most of" if most > whole / 2 else "the biggest share of"
        verb = "are" if food in ("egg", "chickpeas") and share == "most of" else "is"
        out.append(f"On the {side} side: {share} {what} {verb} {short_name(food)}. {recipe['wayDown'][k]['text']}")
    return " ".join(out)


def changed(recipe, change):
    """The recipe with some ingredients scaled or swapped, to hold a way down to its word. {food: factor} or {food: [other, factor]}"""
    ings = []
    for i in recipe["ingredients"]:
        c = change.get(i["food"], 1)
        i = dict(i)
        if isinstance(c, list):
            i["food"], c = c
        i["grams"] *= c
        ings.append(i)
    return {**recipe, "ingredients": ings}
