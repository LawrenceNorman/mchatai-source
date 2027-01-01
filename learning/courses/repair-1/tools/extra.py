"""This book's own calculations (Learning Home Repair). Each is small and pure, and tested in test_extra.py.
Every public function here can be called from a `check` or a `compute` expression."""


def wall_area(length_ft, width_ft, height_ft):
    """The area of a room's four walls, in square feet, before doors and windows come off."""
    return 2 * (length_ft + width_ft) * height_ft


def paint_gallons(area_sqft, coats=2, coverage=350):
    """Gallons of paint for an area: area times coats, divided by the coverage printed on the can."""
    return area_sqft * coats / coverage


def anchors_plan(printed_lb, count=1, factor=4):
    """What a set of wall anchors is planned to hold: the printed number over the book's safety factor, times how many."""
    return printed_lb / factor * count


def amps(watts, volts=120):
    """The current an appliance draws: watts divided by volts."""
    return watts / volts


def hinge_pull(door_lb, door_width_in, hinge_gap_in):
    """The outward pull on a door's top hinge: the door's weight, acting at half its width, held by two hinges
    hinge_gap_in apart (moments about the bottom hinge)."""
    return door_lb * (door_width_in / 2) / hinge_gap_in


def diagonal(a, b):
    """The corner-to-corner length of a rectangle a by b."""
    return (a * a + b * b) ** 0.5
