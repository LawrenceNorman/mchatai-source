"""This book's own calculations, each small and pure. Every public function can be called from a `check` or a
`compute` expression. Tests: test_extra.py."""
import math


def practice_minutes(words, words_a_minute, pause_seconds):
    """How long a spoken practice takes: practice_minutes(150, 100, 210) is 5.0."""
    if words_a_minute <= 0:
        raise ValueError("the pace must be more than nothing")
    return round(words / words_a_minute + pause_seconds / 60, 4)


def chance_better(effect_size):
    """An effect size said in people. Take one person from each group at random: out of 100 such pairs, in how many
    is the person from the practice group the better off? 50 is a coin toss. chance_better(0.38) is 60.6.
    (The common language effect size, which takes both groups to be bell curves of the same width.)"""
    return round(100 * 0.5 * (1 + math.erf(effect_size / 2)), 1)
