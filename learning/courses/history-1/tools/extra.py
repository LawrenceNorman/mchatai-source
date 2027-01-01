"""This book's own sums: spans of years, across the start of the common era and back from now.

A year before the common era is a negative number in an expression: 3200 BCE is -3200. There is no year zero:
1 BCE is followed by 1 CE, so a span that crosses that line is one year shorter than plain subtraction gives.

    span(-206, 220)      the Han dynasty, 206 BCE to 220 CE: 425 years
    years_ago(-3200)     how long before 2026 the year 3200 BCE was: 5,225 years
    on_wall(11500, 65000, 26)   where 11,500 years ago falls on a 26-foot wall that holds 65,000 years: 4.6 feet
"""

NOW = 2026      # the year the book was written; a chapter that counts back from "now" says so


def span(first, last):
    """Whole years from one year to another, by the calendar (no year zero)."""
    if first == 0 or last == 0:
        raise ValueError("there is no year 0")
    years = last - first
    if first < 0 < last:
        return years - 1
    if last < 0 < first:
        return years + 1
    return years


def years_ago(year, now=NOW):
    """How many years before `now` a calendar year was."""
    return span(year, now)


def on_wall(years_back, wall_years, wall_length):
    """How far from the "today" end of a true-scale wall a moment sits, in the wall's own unit of length."""
    return years_back * wall_length / wall_years
