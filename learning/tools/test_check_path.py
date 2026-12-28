#!/usr/bin/env python3
"""python3 -m unittest learning/tools/test_check_path.py

A small path that passes, then one mistake at a time: each must be named by check_path.check().
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_path  # noqa: E402

GUIDES = {"words": {
    "ideas": {
        "u00.idea": {"id": "u00.idea", "needs": []},
        "u01.idea": {"id": "u01.idea", "needs": ["u00.idea"]},
        "u02.idea": {"id": "u02.idea", "needs": ["u01.idea"]},
    },
    "materials": {
        "u01.tutor": {"id": "u01.tutor", "covers": ["u01.idea"]},
        "u02.tutor": {"id": "u02.tutor", "covers": ["u02.idea"]},
    },
}}
AREAS = {"travel", "learning"}
ASSISTANTS = {"travel": False, "music": True}


def good():
    return {
        "schema": "mchatai.path/1", "id": "a-trip", "title": "Words for a trip",
        "goal": {"outcome": "Order a meal with no English", "areas": ["travel"],
                 "checkIn": {"every": "week", "ask": "What did you say out loud?"}},
        "draws": ["words"],
        "steps": [
            {"id": "u00", "stage": "learn", "when": "before", "idea": "words/u00.idea"},
            {"id": "u01", "stage": "learn", "when": "before", "idea": "words/u01.idea"},
            {"id": "say-it", "stage": "make", "when": "before", "quadrant": "craft", "title": "Say hello",
             "after": "u01", "proves": ["words/u01.idea"], "opens": "words/u01.tutor",
             "check": {"by": "self", "result": "They answered"}},
            {"id": "there-it", "stage": "meet", "when": "there", "quadrant": "people", "title": "Say hello there",
             "after": "u01", "proves": ["words/u01.idea"], "check": {"by": "log"}},
            {"id": "tell-it", "stage": "show", "when": "after", "quadrant": "people", "title": "Tell someone",
             "check": {"by": "shown"}},
        ],
        "touches": [
            {"id": "read-it", "quadrant": "story", "title": "Read about the place", "near": "u01",
             "opens": "https://example.org/place", "checkedByUs": False},
        ],
    }


def problems(path, folder="a-trip"):
    return check_path.check(path, GUIDES, AREAS, ASSISTANTS, folder=folder)[0]


class CheckPath(unittest.TestCase):
    def named(self, path, words, **kw):
        found = problems(path, **kw)
        self.assertTrue(any(words in line for line in found), f"{words!r} not in {found}")

    def test_the_good_path_passes(self):
        self.assertEqual(check_path.check(good(), GUIDES, AREAS, ASSISTANTS, folder="a-trip"), ([], []))

    def test_id_matches_folder(self):
        self.named(good(), "does not match its folder", folder="other")

    def test_goal_needs_an_outcome_and_a_real_area(self):
        path = good(); path["goal"]["outcome"] = " "
        self.named(path, "goal.outcome is missing")
        path = good(); path["goal"]["areas"] = ["moon"]
        self.named(path, "is not a Home area")
        path = good(); path["goal"]["areas"] = []
        self.named(path, "goal.areas is empty")

    def test_check_in_is_daily_or_weekly_and_asks_something(self):
        path = good(); path["goal"]["checkIn"]["every"] = "hour"
        self.named(path, "goal.checkIn.every")
        path = good(); path["goal"]["checkIn"]["ask"] = ""
        self.named(path, "goal.checkIn.ask is missing")

    def test_an_idea_must_be_on_a_map_the_path_draws_on(self):
        path = good(); path["steps"][1]["idea"] = "words/u09.idea"
        self.named(path, "is not on the words map")
        path = good(); path["steps"][1]["idea"] = "sums/u01.idea"
        self.named(path, "names a guide the path does not draw on")
        path = good(); path["draws"] = ["words", "sums"]
        self.named(path, "there is no guide 'sums'")

    def test_taught_before_used_across_the_path(self):
        path = good(); del path["steps"][0]                      # u01 with no u00 before it
        self.named(path, "needs u00.idea, which no earlier step teaches")

    def test_a_step_proves_only_what_was_taught(self):
        path = good(); path["steps"][2]["proves"] = ["words/u02.idea"]
        self.named(path, "proves words/u02.idea, which no earlier step teaches")

    def test_a_step_never_opens_a_unit_the_path_has_not_reached(self):
        path = good(); path["steps"][2]["opens"] = "words/u02.tutor"
        self.named(path, "before the path has taught that unit")
        path = good(); path["steps"][2]["opens"] = "words/u05.tutor"
        self.named(path, "is not in the words materials list")

    def test_a_doing_step_has_a_title_a_quadrant_and_a_check(self):
        path = good(); path["steps"][2]["title"] = ""
        self.named(path, "needs a title")
        path = good(); path["steps"][2]["quadrant"] = "luck"
        self.named(path, "quadrant must be one of")
        path = good(); path["steps"][2]["check"] = {"by": "quiz"}
        self.named(path, "check.by must be one of")
        path = good(); path["steps"][2]["check"] = {"by": "self"}
        self.named(path, "states the result to judge against")

    def test_a_title_with_the_goals_day_names_its_place_once_and_never_a_date(self):
        path = good(); path["steps"][2]["titleWithDay"] = "Say hello before {day}"
        self.assertEqual(problems(path), [])
        path = good(); path["steps"][2]["titleWithDay"] = "Say hello before the trip"
        self.named(path, "titleWithDay is the title with the goal's day in it")
        path = good(); path["steps"][2]["titleWithDay"] = "Say hello on {day}, or the day after {day}"
        self.named(path, "titleWithDay is the title with the goal's day in it")
        path = good(); path["steps"][2]["titleWithDay"] = "Say hello before {day} 2027"
        self.named(path, "say-it: titleWithDay")

    def test_after_names_an_earlier_step(self):
        path = good(); path["steps"][2]["after"] = "there-it"
        self.named(path, "is not an earlier step")

    def test_before_then_there_then_after(self):
        path = good(); path["steps"][4]["when"] = "before"
        self.named(path, "comes after a later part of the path")

    def test_ids_are_used_once(self):
        path = good(); path["steps"][3]["id"] = "say-it"
        self.named(path, "the id is used twice")
        path = good(); path["touches"][0]["id"] = "u00"
        self.named(path, "the id is used twice")

    def test_an_outside_link_says_it_is_not_checked(self):
        path = good(); del path["touches"][0]["checkedByUs"]
        self.named(path, '"checkedByUs": false')
        path = good(); path["touches"][0]["opens"] = "http://example.org/place"
        self.named(path, "must be https")

    def test_a_touch_sits_near_a_real_step(self):
        path = good(); path["touches"][0]["near"] = "u44"
        self.named(path, "is not a step of this path")

    def test_card_words_are_plain_english_and_carry_no_year(self):
        path = good(); path["steps"][2]["title"] = "Say ¿cómo estás?"
        self.named(path, "plain English letters")
        path = good(); path["goal"]["outcome"] = "Order a meal in March 2027"
        self.named(path, "a path carries no dates")

    def test_an_unlisted_assistant_is_a_hold_not_a_problem(self):
        path = good(); path["steps"][2]["opens"] = "assistant:travel"
        found, holds = check_path.check(path, GUIDES, AREAS, ASSISTANTS, folder="a-trip")
        self.assertEqual(found, [])
        self.assertTrue(any("not listed yet" in line for line in holds))
        path = good(); path["steps"][2]["opens"] = "assistant:nobody"
        self.named(path, "there is no assistant 'nobody'")

    def test_a_path_has_something_to_learn_and_something_to_do(self):
        path = good(); path["steps"] = path["steps"][:2]
        self.named(path, "at least one step that is something to do")
        path = good(); path["steps"] = [copy.deepcopy(path["steps"][4])]
        self.named(path, "at least one learn step")


if __name__ == "__main__":
    unittest.main()
