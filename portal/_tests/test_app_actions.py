"""home/app-actions.json (what Home's chat may do in mChatAI's applets) against portal/applet-verbs.json (what there is).

The Mac app tests the same rules with its own list of applets (HomeAppActionsTests); this one runs with no build.
"""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
RULES = json.loads((ROOT / "home" / "app-actions.json").read_text())
APPLETS = json.loads((ROOT / "portal" / "applet-verbs.json").read_text())["applets"]
# The registry's id for an applet whose descriptions sit under another of its names.
ALIASES = {"podcastcreator": "audiocast"}
RUNS = {"read", "create", "modify", "update", "edit", "write", "place", "propose", "produce", "ui"}


def verb(name):
    applet, _, action = name.lower().partition(".")
    verbs = APPLETS.get(applet) or APPLETS.get(ALIASES.get(applet, ""), {})
    if action == "*":
        return verbs or None
    return next((v for k, v in verbs.items() if k.lower() == action), None)


class AppActions(unittest.TestCase):
    def test_every_rule_names_an_action_there_is(self):
        for name in [*RULES["asks"], *RULES["askFirst"], *RULES["never"]]:
            self.assertIsNotNone(verb(name), name)

    def test_nobody_is_pointed_to_an_action_that_never_runs(self):
        for name in RULES["asks"]:
            self.assertIn(verb(name)["kind"], RUNS, name)
            self.assertNotIn(name.lower(), [n.lower() for n in RULES["never"]], name)

    def test_the_words_are_filled_in_and_the_steps_are_the_two(self):
        self.assertIn("{{ACTIONS}}", "\n".join(RULES["near"]))
        self.assertEqual([s["capability"] for s in RULES["steps"]], ["apps.findAction", "apps.doAction"])
        for step in RULES["steps"]:
            self.assertTrue(step["summary"] and step["whenToUse"], step["id"])

    def test_one_word_asks_are_few(self):
        # One word fits a lot of ordinary talk; each of these was chosen.
        single = {p for ways in RULES["asks"].values() for p in ways if len(p.split()) == 1}
        self.assertLessEqual(single, {"playlist", "deck", "presentation", "pptx", "audiocast", "cartoon", "toon", "jingle",
                                      "waves", "surf", "marine", "swell",
                                      # Web tools wave 2 (2026-12-21): each names one page and little else.
                                      "carpool", "potluck", "shortlist"})


if __name__ == "__main__":
    unittest.main()
