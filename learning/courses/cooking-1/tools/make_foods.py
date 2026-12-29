#!/usr/bin/env python3
"""Take the foods this book uses out of USDA FoodData Central (SR Legacy, public data) into sources/fdc/foods.json.

    python3 learning/courses/cooking-1/tools/make_foods.py <FoodData_Central_sr_legacy_food_json_2018-04.json>

The download is https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip (13 MB; not kept
in the repo). PICK says, for each food: its FDC id, the name a recipe prints (and its plural), what it is made from, which
of the nine US major allergens it contains, and the gram weight of each household unit a recipe may use. test_cooking.py
holds every unit to USDA's own portion weights. A nutrient USDA does not give for a food is left out and counts as none.
"""
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[1] / "sources" / "fdc" / "foods.json"
NUTRIENTS = {1008: "calories", 1003: "protein", 1004: "fat", 1258: "satfat", 1005: "carbohydrate", 1079: "fiber", 2000: "sugars",
             1093: "sodium", 1092: "potassium", 1087: "calcium", 1089: "iron", 1090: "magnesium", 1106: "vitaminA",
             1162: "vitaminC", 1185: "vitaminK", 1190: "folate", 1178: "vitaminB12", 1114: "vitaminD"}
# key: (fdc id, name, plural, animal, allergens, {unit: grams}, flags)
# animal: "" plant, dairy, egg, honey, fish, meat, rennet (a hard cheese that is usually set with animal rennet)
P = {
    "water": (173647, "water", None, "", [], {"cup": 237}, ""),
    "olive-oil": (171413, "olive oil", None, "", [], {"tbsp": 13.5, "tsp": 4.5}, ""),
    "canola-oil": (172336, "canola or other plain oil", None, "", [], {"tbsp": 14, "tsp": 4.5}, ""),
    "sesame-oil": (171016, "toasted sesame oil", None, "", ["sesame"], {"tsp": 4.5}, ""),
    "butter": (173430, "unsalted butter", None, "dairy", ["milk"], {"tbsp": 14.2, "tsp": 4.7}, ""),
    "salt": (173468, "fine salt", None, "", [], {"tsp": 6, "tbsp": 18}, ""),
    "black-pepper": (170931, "ground black pepper", None, "", [], {"tsp": 2.3}, ""),
    "cumin-seed": (170923, "cumin seeds", None, "", [], {"tsp": 2.1}, ""),
    "coriander-seed": (170922, "ground coriander", None, "", [], {"tsp": 1.8, "tbsp": 5}, ""),
    "turmeric": (172231, "ground turmeric", None, "", [], {"tsp": 3}, ""),
    "paprika": (171329, "paprika", None, "", [], {"tsp": 2.3}, ""),
    "chili-powder": (171319, "chili powder", None, "", [], {"tsp": 2.7, "tbsp": 8}, ""),
    "cayenne": (170932, "cayenne or chili flakes", None, "", [], {"tsp": 1.8}, ""),
    "cinnamon": (171320, "ground cinnamon", None, "", [], {"tsp": 2.6}, ""),
    "oregano": (171328, "dried oregano", None, "", [], {"tsp": 1}, ""),
    "onion": (170000, "onion", "onions", "", [], {"medium": 110, "cup, chopped": 160}, ""),
    "scallion": (170005, "scallion", "scallions", "", [], {"medium": 15}, ""),
    "garlic": (169230, "garlic", None, "", [], {"clove": 3}, ""),
    "ginger": (169231, "fresh ginger", None, "", [], {"tsp": 2, "tbsp": 6}, ""),
    "tomato": (170457, "tomato", "tomatoes", "", [], {"medium": 123}, ""),
    "canned-tomato": (170138, "canned tomatoes, no salt added", None, "", [], {"cup": 240}, ""),
    "tomato-paste": (170459, "tomato paste, no salt added", None, "", [], {"tbsp": 16}, ""),
    "cucumber": (168409, "cucumber", "cucumbers", "", [], {"large": 301}, ""),
    "red-pepper": (170108, "red bell pepper", "red bell peppers", "", [], {"large": 164}, ""),
    "green-pepper": (170427, "green bell pepper", "green bell peppers", "", [], {"large": 164}, ""),
    "jalapeno": (168576, "jalapeño", "jalapeños", "", [], {"whole": 14}, ""),
    "ancho": (169396, "dried ancho chile", "dried ancho chiles", "", [], {"whole": 17}, ""),
    "avocado": (171706, "avocado", "avocados", "", [], {"whole": 136}, ""),
    "parsley": (170416, "parsley", None, "", [], {"cup, chopped": 60, "tbsp": 3.8}, ""),
    "cilantro": (169997, "cilantro leaves", None, "", [], {"cup": 16}, ""),
    "basil": (172232, "basil leaves", None, "", [], {"leaves": 0.5}, ""),
    "chives": (169994, "chives", None, "", [], {"tbsp": 3}, ""),
    "dill": (172233, "fresh dill", None, "", [], {"tbsp": 0.6}, ""),
    "rosemary": (173473, "fresh rosemary leaves", None, "", [], {"tbsp": 1.7}, ""),
    "thyme": (173470, "fresh thyme leaves", None, "", [], {"tsp": 0.8}, ""),
    "lemon-juice": (167747, "lemon juice", None, "", [], {"tbsp": 15.25, "tsp": 5.1}, ""),
    "lime-juice": (168156, "lime juice", None, "", [], {"tbsp": 15.1}, ""),
    "red-wine-vinegar": (172240, "red wine vinegar", None, "", [], {"tbsp": 14.9, "tsp": 5}, ""),
    "cider-vinegar": (173469, "cider vinegar", None, "", [], {"tbsp": 14.9, "cup": 239}, ""),
    "italian-bread": (174913, "slice Italian bread", "slices Italian bread", "", ["wheat"], {"count": 29}, ""),
    "whole-wheat-bread": (172688, "slice whole-wheat bread", "slices whole-wheat bread", "", ["wheat"], {"count": 32}, ""),
    "popcorn": (170246, "plain popped popcorn", None, "", [], {"cup": 8}, ""),
    "egg": (171287, "egg", "eggs", "egg", ["eggs"], {"large": 50}, ""),
    "milk": (171267, "2% milk", None, "dairy", ["milk"], {"cup": 244}, ""),
    "yogurt": (170886, "plain low-fat yogurt", None, "dairy", ["milk"], {"cup": 245, "tbsp": 15.3}, ""),
    "greek-yogurt": (170903, "plain low-fat Greek yogurt", None, "dairy", ["milk"], {"cup": 245}, ""),
    "parmesan": (171247, "grated Parmesan", None, "rennet", ["milk"], {"cup": 100, "tbsp": 5}, ""),
    "cheddar": (170899, "sharp cheddar, grated", None, "dairy", ["milk"], {"oz": 28.35}, ""),
    "sour-cream": (171257, "sour cream", None, "dairy", ["milk"], {"tbsp": 12}, ""),
    "spinach": (168462, "spinach", None, "", [], {"cup": 30, "oz": 28.35}, ""),
    "kale": (168421, "kale, stems out", None, "", [], {"cup": 21, "lb": 453.6}, ""),
    "bok-choy": (170390, "bok choy", None, "", [], {"lb": 453.6}, ""),
    "cabbage": (169975, "green cabbage, shredded", None, "", [], {"cup": 70}, ""),
    "romaine": (169247, "romaine lettuce, torn", None, "", [], {"cup": 47}, ""),
    "green-beans": (169961, "green beans", None, "", [], {"lb": 453.6}, ""),
    "carrot": (170393, "carrot", "carrots", "", [], {"medium": 61, "lb": 453.6}, ""),
    "broccoli": (170379, "broccoli", None, "", [], {"lb": 453.6}, ""),
    "cauliflower": (169986, "cauliflower", "cauliflowers", "", [], {"medium head": 588}, ""),
    "mushroom": (169251, "white mushrooms", None, "", [], {"oz": 28.35}, ""),
    "celery": (169988, "celery", None, "", [], {"stalk": 40}, ""),
    "parsnip": (170417, "parsnips", None, "", [], {"lb": 453.6}, ""),
    "potato": (170026, "potatoes", None, "", [], {"lb": 453.6}, ""),
    "sweet-potato": (168482, "sweet potatoes", None, "", [], {"lb": 453.6}, ""),
    "peas": (170016, "frozen green peas", None, "", [], {"cup": 134}, ""),
    "radish": (169276, "radishes, sliced", None, "", [], {"cup": 116}, ""),
    "apple": (171688, "apple", "apples", "", [], {"medium": 182}, ""),
    "blueberries": (173950, "frozen blueberries, unsweetened", None, "", [], {"cup": 155}, ""),
    "almonds": (170567, "slivered almonds", None, "", ["tree nuts"], {"cup": 108}, "nut"),
    "walnuts": (170187, "walnuts, chopped", None, "", ["tree nuts"], {"cup": 117}, "nut"),
    "sesame-seeds": (170150, "sesame seeds", None, "", ["sesame"], {"tbsp": 9}, "nut"),
    "pasta": (169736, "dry pasta", None, "", ["wheat"], {"oz": 28.35}, ""),
    "whole-wheat-pasta": (169738, "dry whole-wheat pasta", None, "", ["wheat"], {"oz": 28.35}, ""),
    "white-rice": (169756, "long-grain white rice", None, "", [], {"cup": 185}, ""),
    "brown-rice": (169703, "long-grain brown rice", None, "", [], {"cup": 185}, ""),
    "risotto-rice": (169760, "arborio or other medium-grain rice", None, "", [], {"cup": 195}, ""),
    "barley": (170284, "pearled barley", None, "", [], {"cup": 200}, ""),
    "oats": (173904, "rolled oats", None, "", [], {"cup": 81}, ""),
    "hominy": (169701, "canned hominy, drained", None, "", [], {"cup": 165}, ""),
    "whole-wheat-flour": (168893, "whole-wheat flour", None, "", ["wheat"], {"cup": 120}, ""),
    "flour": (169761, "all-purpose flour", None, "", ["wheat"], {"cup": 125, "tbsp": 7.8}, ""),
    "cornstarch": (169698, "cornstarch", None, "", [], {"tbsp": 8, "tsp": 2.7}, ""),
    "baking-powder": (172804, "baking powder", None, "", [], {"tsp": 4.6}, ""),
    "red-lentils": (174284, "split red lentils", None, "", [], {"cup": 192}, ""),
    "lentils": (172420, "brown or green lentils", None, "", [], {"cup": 192}, ""),
    "pinto-beans": (175199, "dried pinto beans", None, "", [], {"cup": 193}, ""),
    "kidney-beans": (173744, "dried red kidney beans", None, "", [], {"cup": 184}, ""),
    "white-beans": (175202, "dried white beans", None, "", [], {"cup": 202}, ""),
    "chickpeas": (173801, "can (15 oz) chickpeas, drained and rinsed", "cans (15 oz) chickpeas, drained and rinsed", "", [], {"count": 254}, ""),
    "tofu": (172475, "firm tofu", None, "", ["soy"], {"oz": 28.35}, "soy"),
    "soy-sauce": (174277, "soy sauce", None, "", ["soy", "wheat"], {"tbsp": 16, "tsp": 5.3}, "soy"),
    "mustard": (172234, "prepared mustard", None, "", [], {"tsp": 5, "tbsp": 15}, ""),
    "coconut-milk": (170173, "canned coconut milk", None, "", [], {"cup": 226}, ""),
    "chicken-broth": (171609, "low-sodium chicken broth", None, "meat", [], {"cup": 240}, ""),
    "chicken-thigh": (173627, "boneless, skinless chicken thighs", None, "meat", [], {"lb": 453.6}, ""),
    "beef-chuck": (171206, "beef chuck, in 1½-inch pieces", None, "meat", [], {"lb": 453.6}, ""),
    "salmon": (175167, "salmon fillets", None, "fish", ["fish"], {"oz": 28.35, "lb": 453.6}, "seafood"),
    "cod": (171955, "cod fillets", None, "fish", ["fish"], {"oz": 28.35, "lb": 453.6}, "seafood"),
    "sugar": (169655, "sugar", None, "", [], {"tsp": 4.2, "tbsp": 12.5}, "added sugar"),
    "honey": (169640, "honey", None, "honey", [], {"tsp": 7, "tbsp": 21}, "added sugar"),
    "maple-syrup": (169661, "maple syrup", None, "", [], {"tbsp": 20}, "added sugar"),
}


def main():
    foods = {f["fdcId"]: f for f in json.load(open(sys.argv[1]))["SRLegacyFoods"]}
    out = {}
    for key, (fdc, name, plural, animal, allergens, units, flag) in P.items():
        f = foods[fdc]
        per = {NUTRIENTS[n["nutrient"]["id"]]: n.get("amount", 0) for n in f["foodNutrients"] if n["nutrient"]["id"] in NUTRIENTS}
        portions = [{"amount": p.get("amount", 1), "unit": p.get("modifier") or p["measureUnit"].get("name"), "grams": p["gramWeight"]}
                    for p in f.get("foodPortions", [])]
        out[key] = {"fdcId": fdc, "usda": f["description"], "name": name, **({"plural": plural} if plural else {}), "animal": animal,
                    "contains": allergens, **({"flag": flag} if flag else {}), "units": units, "usdaPortions": portions, "per100g": per}
    body = {"_comment": "Made by tools/make_foods.py from USDA FoodData Central, SR Legacy, April 2018 (public domain). Values are per 100 g.",
            "source": "https://fdc.nal.usda.gov/", "foods": out}
    OUT.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n")
    for k, v in out.items():
        print(f"{k:18} {v['usda'][:70]:70} sat {v['per100g'].get('satfat','-')} Na {v['per100g'].get('sodium','-')} missing {[n for n in NUTRIENTS.values() if n not in v['per100g']]}")


if __name__ == "__main__":
    main()
