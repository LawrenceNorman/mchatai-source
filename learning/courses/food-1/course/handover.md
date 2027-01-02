# Handover from leg 2 (u01 to u09 written and clean on 2027-01-01)

**People and place.** Alder Court, Larkspur Bend. Rosa Ibarra (school bus driver), Dev (hardware store, weeknight cook), son Teo (9), Rosa's mother Ines Duarte (74, kidney disease, eats by her dietitian's plan, never set it; she "asks on Tuesday"). Saturdays at Alder Street Market. Teo's friend Nia has a peanut allergy (u09).
**So far.** u01 6 Mar beans and rice. u02 8 Mar lentil soup carton (per cup 190 kcal, 690 mg sodium). u03 13 Mar Rosa buys loaf B. u04 17 Mar yogurt and juice drink. u05 20 Mar butter and sunflower oil (fries with oil). u06 23 Mar Rosa's bus lunch 1,630 mg, day 2,520; she tries apple and unsalted nuts. u07 27 Mar multivitamin, 18 mg iron, she puts it back to ask. u08 Sat 8 May hot day, coffee 150 mg + tea 50 mg caffeine, tea 32 g sugar, Dev's 12 oz 7% beer 1.4 standard drinks, no lecture. u09 Sat 15 May "7 Grain Natural" cereal (11 g added, 210 mg sodium), Sunday box; not sent to school for Nia.
**Voice.** "This book" marks its own cautions. A cited `shown` figure needs a year in its own paragraph ("read in 2027"). No food good or bad. Invented packs say so. Safety line first (salt substitutes, alcohol withdrawal).
**Need ids.** u01.calorie/three/grams/need; u02.serving/percent/fivetwenty/nopercent; u03.whole/check/amount/slowly/gluten; u04.added/spoons/lines/sweet; u05.kinds/limit/trans/chol; u06.limit/where/add/sub; u07.what/who/limit/mix/multi; u08.water/caffeine/standard/who; u09.order/allergen/rules/weak.
**Terms taught.** calorie, glucose, nutrients, serving size, Daily Value, percent Daily Value, fiber, whole grain, refined grain, celiac disease, added sugars, free sugars, non-sugar sweetener, saturated/unsaturated/trans fat, cholesterol, sodium, salt substitute, Supplement Facts, upper limit, standard drink, caffeine, withdrawal, allergen, natural.
**Sources.** All keys are in book.json; reuse them. Added by leg 2 include dga (sat fat, sodium, alcohol lines), mp-satfat, uf-satfat, who-diet, who-sodium, mp-aha (AHA sodium), niddk-ckd, mp-potassium, ods-*, uspstf, mp-poison, poison-org (911), fda-caffeine, mp-alcohol, mp-withdraw, samhsa (1-800-662-4357, page fetched 2027-01-01), fda-allergy, mp-anaph, fda-healthy, fr-healthy, fda-natural, ams-organic, fda-gluten, cfr-* (claims), harvard-grain.
**Dietary Guidelines 2025-2030** (https://realfood.gov/documents/DGA.pdf): sodium <2,300 mg from 14; sat fat <=10%; no added sugar amount recommended, <=10 g a meal; protein 1.2-1.6 g per kg per day (label DV 50 g; older RDA not yet fetched: u13 needs it, and kidney disease asks); whole grains 2-4, vegetables 3, fruit 2, dairy 3 servings on 2,000 kcal; full-fat dairy, butter or tallow as options; alcohol "consume less". Life-stage pages exist. Disputed points go in "Where people disagree", no person or party.
**Outline notes.** u11 help line: check it is in service today (NEDA's old helpline closed; try ANAD or NIMH pages; 988 from its own page; samhsa.gov/find-help/988 hung for the tool, use another 988 page and `timeout`). heart.org and professional.heart.org refuse the script (403). u10 DASH: nhlbi-dash saved (sodium line only). Materials so far: body-1-u10, bio-1-u03, cooking-1-u06 (add money-1, philosophy-1-u06/u07, psych-1-u06, firstaid-1, gardening-1 as units arrive).
**Pitfalls.** DGA.pdf two columns: re-cache with scratch `rawpdf.py` if quotes fail. `bars` figures need max, ticks, parts. `shown` must match the saved line exactly. A term taught late flags earlier units (use `allowEarly`; source titles count, e.g. "Supplement Facts"). Gate trips on "Stop the medicine" even in a wrong quiz option. Units 5 and 6 sit near the 2,300 word cap: cites, notes and quiz count. zsh: wrap fetch calls in a function, not a "$F" string with spaces. Europe PMC search URL for abstracts.

## Figures a reader might act on (figure | unit | key | exact words saved | year)
| 4 / 4 / 9 kcal per g | u01 | fnic | "Carbohydrates provide 4 calories per gram, protein provides 4 calories per gram, and fat provides 9" | read 2027 |
| 2,000 kcal general guide | u01,u02 | fda-calories | "2,000 calories a day is used as a general guide for nutrition advice, but your calorie needs may be higher or lower" | read 2027 |
| DV sodium 2300mg, sat fat 20g, added 50g, fiber 28g | u02,u03 | fda-dv | table cells "2300mg" "20g" "50g" "28g" | page 2024, read 2027 |
| 5% low, 20% high | u02 | fda-label | "5% DV or less of a nutrient per serving is considered low" / "20% DV or more ... is considered high" | read 2027 |
| sodium age 9-13 under 1,800 mg | u02 | dga | "Ages 9–13: less than 1,800 mg per day" | 2026 |
| carb ÷ fiber under 10 | u03 | hsph-grains | "the carbohydrate-to-fiber ratio of less than 10:1 proved to be the most effective measure of healthfulness" | read 2027 |
| fiber 22 to 34 g adults | u03 | niddk-fiber | "adults should get 22 to 34 grams of fiber a day." | read 2027 |
| fiber at least 25 g, over age 10 | u03 | who-diet | "at least 25 grams of naturally-occurring dietary fibre" | read 2027 |
| whole grains 2 to 4 servings | u03 | dga | "Whole grains serving goals: 2–4 servings" | 2026 |
| 4 g sugar = 1 teaspoon | u04 | mp-substitutes | "1 teaspoon or 4 grams of sugar" | read 2027 |
| added sugar DV 50 g; under 10% kcal | u04 | fda-sugars | "The Daily Value for added sugars is 50 grams per day based on a 2,000 calorie daily diet." | read 2027 |
| 10 g added sugar a meal; none recommended 5-10 | u04 | dga | "one meal should contain no more than 10 grams of added sugars." / "No amount of added sugars is recommended." | 2026 |
| free sugars <10% energy, 50 g, 12 tsp | u04 | who-diet | "equivalent to 50 g (or about 12 level teaspoons)" | read 2027 |
| UK adults 30 g free sugars | u04 | nhs-sugar | "Adults should have no more than 30g of free sugars a day" | read 2027 |
| saturated fat <10% kcal; 22 g on 2,000 | u05 | dga, mp-satfat | "should not exceed 10% of total daily" / "that is 200 calories or 22 grams (g) of saturated fats a day." | 2026 |
| sat fat 10%, trans 1% (WHO) | u05 | who-diet | "No more than 10% of total energy intake should come from saturated fat and no more than 1% of total energy from trans fat of any type." | read 2027 |
| AHA 5-6%, about 13 g | u05 | uf-satfat | "achieves 5% to 6% of calories from saturated fat." / "about 13 grams of saturated fat." | reviewed 2026 |
| trans under 0.5 g shows 0 | u05 | cfr-label | "less than 0.5 gram, the content, when declared, shall be expressed as zero." | read 2027 |
| cholesterol DV 300 mg; sat fat DV 20 g | u05 | fda-dv | "300mg" "20g" | read 2027 |
| sodium <2,300 mg from 14; 1-3 <1,200; 4-8 <1,500; 9-13 <1,800 | u06 | dga | "above, should consume less than 2,300 mg per day of sodium." / "Ages 1–3: less than 1,200 mg per day" etc. | 2026 |
| WHO adults <2,000 mg; children 2-15 lower | u06 | who-sodium | "less than 2000 mg/day of sodium" | read 2027 |
| AHA <=2,300, ideal <=1,500 | u06 | mp-aha | "with an ideal limit of no more than 1,500 mg per day for most adults." | read 2027 |
| DASH 1,500 lowers pressure more | u06 | nhlbi-dash | "1,500 milligrams (mg) sodium lowers blood pressure even further than 2,300 mg sodium daily." | read 2027 |
| 2,300 mg = about 1 tsp salt; over 70% from packaged | u06 | fda-sodium, mp-aha | "most dietary sodium (over 70%) comes from eating packaged and prepared foods" | read 2027 |
| vitamin D 600 IU to 70, 800 after; upper 100 mcg (4,000 IU) adults | u07 | ods-vitd | "15 mcg (600 IU)" "20 mcg (800 IU)" "100 mcg (4,000 IU)" | read 2027 |
| milk about 3 mcg vitamin D a cup | u07 | ods-vitd | "fortified with about 3 mcg (120 IU) vitamin D per cup." | read 2027 |
| iron upper 45 mg adults (14+) | u07 | ods-iron | "45 mg" (upper limit table) | read 2027 |
| folic acid 400 mcg if could become pregnant; upper 1,000 mcg | u07 | ods-folate | "should consume 400 mcg of folic acid daily" / "upper limit of 1,000 mcg" | read 2027 |
| Poison Control 1-800-222-1222 | u07 | mp-poison | "call your local poison control center at 1-800-222-1222 right away." | read 2027 |
| 13 vitamins | u07 | mp-vitamins | "There are 13 vitamins your body needs." | read 2027 |
| caffeine 400 mg most adults | u08 | fda-caffeine | "For most adults, the FDA has cited 400 milligrams* a day" | read 2027 |
| standard drink 14 g, 0.6 fl oz | u08 | niaaa-std | "0.6 fl oz or 14 grams of pure alcohol." | read 2027 |
| SAMHSA helpline 1-800-662-4357 | u08 | samhsa | "SAMHSA's National Helpline, 1-800-662-HELP (4357)" | read 2027 |
| "healthy" compliance 25 Feb 2028 | u09 | fr-healthy | "The compliance date of this final rule is February 25, 2028." | 2024 |
| gluten-free under 20 ppm | u09 | fda-gluten | "must be less than 20 ppm." | read 2027 |
| low sodium 140 mg per reference amount | u09 | cfr-sodium | "140 mg or less sodium per reference amount customarily consumed" | read 2027 |
| light: 1/3 fewer calories, or 50% less fat | u09 | cfr-light | "reduced by at least one-third" / "fat content is reduced by 50 percent or more" | read 2027 |
| organic 95%; made with organic 70% | u09 | ams-organic | "minimum of 95 percent organic ingredients" / "at least 70 percent organically produced ingredients" | read 2027 |
| nine major allergens | u09 | fda-allergy | "The major food allergens are milk, eggs, fish, Crustacean shellfish, tree nuts, peanuts, wheat, soybeans, and sesame." | read 2027 |
