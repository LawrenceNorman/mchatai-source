"""Food and Nutrition's own calculations, callable from `check` and `compute`."""


def percent_dv(amount, daily_value):
    """Percent Daily Value, as a whole number: 690 of 2,300 mg is 30."""
    return round(amount * 100 / daily_value)


def teaspoons(grams_of_sugar, grams_per_teaspoon=4):
    """Sugar in teaspoons, at 4 grams a teaspoon (MedlinePlus, sugar substitutes)."""
    return grams_of_sugar / grams_per_teaspoon


def energy(carbohydrate, protein, fat):
    """Calories from grams, at 4, 4 and 9 (USDA National Agricultural Library)."""
    return 4 * carbohydrate + 4 * protein + 9 * fat


def per_thousand(percent):
    """A risk given as a percent, as how many people in a thousand."""
    return percent * 10


def unit_price(price, units):
    """Price for one unit: dollars for one ounce, one serving and so on."""
    return price / units


def relative_change(before, after):
    """How much a risk fell, as a share of where it started, in whole percent: 44 to 38 is 14."""
    return round((before - after) * 100 / before)


def protein_grams(kilograms, grams_per_kilogram):
    """Protein for a day at a source's figure per kilogram of body weight, as whole grams."""
    return round(kilograms * grams_per_kilogram)
