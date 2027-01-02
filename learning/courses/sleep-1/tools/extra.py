"""Calculations for the sleep book that the kit's calc.py does not have. All pure."""


def _minutes(text):
    """'11:30 pm' or '6:45 am' as minutes after midnight."""
    body, half = text.strip().lower().rsplit(" ", 1)
    hour, _, minute = body.partition(":")
    hour = int(hour) % 12 + (12 if half == "pm" else 0)
    return hour * 60 + int(minute or 0)


def midpoint(fell_asleep, woke):
    """The middle of a night, in minutes after midnight."""
    start, end = _minutes(fell_asleep), _minutes(woke)
    span = (end - start) % 1440
    return (start + span / 2) % 1440


def caffeine_left(amount, hours, half_life):
    """How much of an amount remains after `hours`, when half goes every `half_life` hours."""
    return amount * 0.5 ** (hours / half_life)


def share_asleep(asleep_minutes, in_bed_minutes):
    """Time asleep as a percent of time in bed."""
    return 100 * asleep_minutes / in_bed_minutes


def week_average(values):
    """The average of the nights written down. A night with no entry is left out, not counted as zero."""
    written = [v for v in values if v is not None]
    return sum(written) / len(written)


def days_to_adjust(zones, zones_per_day):
    """Days for the body clock to move across `zones` at the source's rate, rounded up."""
    whole = int(zones // zones_per_day)
    return whole + (1 if zones % zones_per_day else 0)
