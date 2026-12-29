"""A recipe as a record, and as the text a chapter prints (cooking-1). Amounts are printed from the record."""
import json
import pathlib
import re

import nutrition

FOLDER = pathlib.Path(__file__).resolve().parents[1] / "recipes"
FRACTIONS = [(0.0625, "1/16"), (0.125, "⅛"), (0.25, "¼"), (0.333, "⅓"), (0.375, "⅜"), (0.5, "½"), (0.625, "⅝"), (0.667, "⅔"), (0.75, "¾")]
UNITS = {"tsp": ("teaspoon", "teaspoons"), "tbsp": ("tablespoon", "tablespoons"), "cup": ("cup", "cups"), "cup, chopped": ("cup chopped", "cups chopped"),
         "clove": ("clove", "cloves"), "stalk": ("stalk", "stalks"), "oz": ("ounce", "ounces"), "lb": ("pound", "pounds"),
         "medium head": ("medium head", "medium heads"), "medium": ("medium", "medium"), "large": ("large", "large"), "count": ("", ""),
         "whole": ("", ""), "leaves": ("", "")}
TRACKS = {"healthy": "everyday healthy", "pleasure": "for pleasure", "regional": "regional"}


def load(rid):
    return json.loads((FOLDER / f"{rid}.json").read_text())


def everything():
    return [json.loads(p.read_text()) for p in sorted(FOLDER.glob("*.json"))]


def number(q):
    whole = int(q + 1e-6)
    rest = q - whole
    if rest < 0.02:
        return str(whole)
    f = min(FRACTIONS, key=lambda t: abs(t[0] - rest))
    if abs(f[0] - rest) > 0.02:
        raise ValueError(f"no kitchen fraction for {q}")
    return (str(whole) if whole else "") + f[1]


def line(ing):
    food = nutrition.FOODS[ing["food"]]
    if ing["food"] == "water":
        text = f"{number(ing['qty'])} {UNITS[ing['unit']][ing['qty'] > 1]} water"
    else:
        unit = UNITS[ing["unit"]][ing["qty"] > 1]
        name = food.get("plural", food["name"]) if ing["qty"] > 1 or (ing["unit"] in ("lb", "oz", "cup") and "plural" in food) else food["name"]
        name = ing.get("called", name)
        grams = f"{ing['grams']:g}" if ing["grams"] < 10 else f"{ing['grams']:.0f}"
        text = " ".join(x for x in (number(ing["qty"]), unit, name) if x) + f" ({grams} g)"
    return text + (f", {ing['prep']}" if ing.get("prep") else "")


def markdown(r, level="###"):
    x = r["x"]
    diet = next((d for d in ("vegan", "vegetarian", "pescatarian") if d in x["diet"]), None)
    meta = [f"Serves {r['serves']}", f"{r['minutes']} minutes" + (f" ({r['handsOn']} at the stove or the board)" if r.get("handsOn") else ""), r["region"], TRACKS[r["track"]]]
    meta += [diet] if diet else []
    out = [f"{level} {r['title']}", "", " · ".join(meta), "", r["about"], ""]
    if len(r["equipment"]):
        out += [f"**You need:** {', '.join(r['equipment'])}.", ""]
    out += ["**Ingredients**", ""] + [f"- {line(i)}" for i in r["ingredients"]] + ["", "**Method**", ""]
    out += [f"{n}. {s}" for n, s in enumerate(r["steps"], 1)] + [""]
    contains = f"Contains {nutrition.listed(x["contains"])}. Read the label of every packet." if x["contains"] else \
        "None of the nine major US allergens is in the ingredients. Read the label of every packet."
    out += [contains, "", " ".join(s for s in (x["facts"], x["good"]) if s)]
    if x["note"]:
        out += ["", x["note"]]
    return "\n".join(out)


def words(r):
    return len(re.findall(r"\w+", " ".join(r["steps"]) + r["about"]))


if __name__ == "__main__":                                      # after an edit: compute every recipe's `x` again
    for path in sorted(FOLDER.glob("*.json")):
        record = json.loads(path.read_text())
        x = nutrition.compute(record)
        if record.get("x") != x:
            record["x"] = x
            path.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
            print("computed again:", path.stem)
