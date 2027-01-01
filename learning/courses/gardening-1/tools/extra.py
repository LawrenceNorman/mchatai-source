"""Learning Gardening's own arithmetic, for a `check` or `compute` expression. Each is a small pure function with a
test in test_extra.py. Lengths are in inches unless a name says feet.

    pot_cubic_inches(7, 6)        the mix in a round pot: its width halfway up, and the depth of the mix
    pot_quarts(7, 6)              the same in US dry quarts, the unit on a bag of potting mix
    bed_cubic_feet(8, 4, 2)       a layer 2 inches deep on a bed 8 feet by 4 feet
    water_gallons(32, 1)          one inch of water on 32 square feet, in US gallons
    plants_in_row(96, 8)          plants along a 96-inch row, one every 8 inches, the first half a space in
    plants_in_bed(96, 48, 12)     rows and plants on a square grid
    feed(1, 2, 0.5)               a feed of 1 spoon a gallon, for 2 gallons, at half strength: spoons
    nutrient_pounds(4, 5)         pounds of a nutrient in a 4-pound bag whose number for it is 5
    percent(8, 10)                8 of 10 as a share: 0.8
    day_after('2027-05-10', -42)  the day of the month that many days later (or earlier): 29
    date_after('2027-05-10', -42) the same as a date: '2027-03-29'
"""
import datetime
import math

DRY_QUART = 67.2          # cubic inches in a US dry quart (67.200625)
GALLON = 231              # cubic inches in a US gallon, exactly
CUBIC_FOOT = 1728         # cubic inches in a cubic foot


def pot_cubic_inches(width, depth):
    """The volume of a round pot taken as a cylinder: width is measured halfway up, depth is the depth of the mix."""
    return math.pi * (width / 2) ** 2 * depth


def pot_quarts(width, depth):
    """US dry quarts of mix in a round pot."""
    return pot_cubic_inches(width, depth) / DRY_QUART


def box_quarts(length, width, depth):
    """US dry quarts of mix in a straight-sided box or trough."""
    return length * width * depth / DRY_QUART


def bed_cubic_feet(length_feet, width_feet, depth_inches):
    """Cubic feet in a layer on a bed: feet by feet, the layer in inches."""
    return length_feet * width_feet * depth_inches / 12


def water_gallons(square_feet, inches=1):
    """US gallons in a layer of water that deep on that area."""
    return square_feet * 144 * inches / GALLON


def plants_in_row(length, spacing):
    """Whole plants along a row: one every `spacing`, the first and last half a space from the ends."""
    return math.floor(length / spacing)


def plants_in_bed(length, width, spacing):
    """Whole plants on a square grid: rows `spacing` apart, plants `spacing` apart in the row."""
    return plants_in_row(length, spacing) * plants_in_row(width, spacing)


def feed(rate_per_gallon, gallons, strength=1):
    """Spoons (or any measure) of a feed for a can: the label's rate a gallon, the gallons, and the strength wanted."""
    return rate_per_gallon * gallons * strength


def nutrient_pounds(bag_pounds, number):
    """Pounds of a nutrient in a bag: the bag's weight times the label's number for it, read as a percent."""
    return bag_pounds * number / 100


def percent(part, whole):
    """A part of a whole as a share: percent(8, 10) is 0.8, which a printed 80% matches."""
    return part / whole


def date_after(date, days):
    """The date that many days after 'YYYY-MM-DD' (before it, when days is negative), as 'YYYY-MM-DD'."""
    return (datetime.date.fromisoformat(date) + datetime.timedelta(days=days)).isoformat()


def day_after(date, days):
    """The day of the month of date_after: day_after('2027-05-10', -42) is 29 (March 29)."""
    return datetime.date.fromisoformat(date_after(date, days)).day


def shadow_feet(height_feet, sun_degrees):
    """The length of a shadow on level ground: the height of the thing, and the sun's height above the horizon in degrees."""
    return height_feet / math.tan(math.radians(sun_degrees))
