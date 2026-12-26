"""The app packs are reads: a script that names another app, runs a shell command, loads other code, or sets, makes,
moves or deletes something does not belong in one. The Mac app holds the same floor (MacAppRules.refusal); this keeps a
pull request honest before the app ever sees it.

Acts (Phase MB.3, 2026-12-21) have a floor of their own (MacAppRules.actRefusal): an act that changes nothing may bring its
app forward and press its buttons but sets, makes and copies nothing; an act that adds may set, make (app.Note({...})) and
copy, and waits on a card. No act deletes, moves, closes, saves, exports, prints, quits or opens a file.

    python3 -m unittest mac-apps/_tests/test_mac_app_packs.py
"""
import json
import pathlib
import re
import unittest

PACKS = pathlib.Path(__file__).resolve().parents[1] / "packs.json"
BANNED = ["doShellScript", "ObjC", "$.", "$(", "tandardAdditions", "currentApplication", "Library(", "eval(", "Function(",
          "require(", "import ", ".make(", ".delete(", ".move(", ".duplicate(", ".open(", ".quit(", ".activate(", "Path("]
SETS = re.compile(r"[\.\]]\s*[A-Za-z_]?\w*\s*=(?![=>])")
# What no act may do, whatever it changes; and what only an act that adds may.
ACT_BANNED = ["doShellScript", "ObjC", "$.", "$(", "tandardAdditions", "currentApplication", "Library(", "eval(", "Function(",
              "require(", "import ", "Path(", ".make(", ".delete(", ".move(", ".open(", ".quit(", ".close(", ".save(",
              ".export(", ".print(", ".add("]
ADDS_ONLY = [".duplicate("]
# A new thing is made only by the app's own maker, capitalised: app.Note({...}), app.Slide({...}). An array's push is not one.
MAKES = re.compile(r"\.\s*[A-Z]\w*\s*\(")
CHANGES = {"nothing", "adds"}
NAMED = re.compile(r"""Application\s*\(\s*["']([^"']*)["']\s*\)""")
ASKED = re.compile(r"Application\s*\(")


def refusal(read, pack):
    if (read.get("language") or "JavaScript").lower() != "javascript":
        return "only JavaScript reads are run"
    script = "\n".join(read["source"])
    if "function run(" not in script:
        return "no run function"
    for word in BANNED:
        if word in script:
            return f"uses {word}"
    if SETS.search(script):
        return "sets something"
    named = NAMED.findall(script)
    if not named or len(named) != len(ASKED.findall(script)):
        return "must name its app, in quotes"
    for name in named:
        if name.lower() not in (pack["name"].lower(), pack["id"].lower()):
            return f"asks {name}"
    return None


def names_its_app(script, pack):
    named = NAMED.findall(script)
    if not named or len(named) != len(ASKED.findall(script)):
        return "must name its app, in quotes"
    for name in named:
        if name.lower() not in (pack["name"].lower(), pack["id"].lower()):
            return f"asks {name}"
    return None


def act_refusal(act, pack):
    if (act.get("language") or "JavaScript").lower() != "javascript":
        return "only JavaScript acts are run"
    if act.get("changes") not in CHANGES:
        return "says nothing or adds in changes"
    script = "\n".join(act["source"])
    if "function run(" not in script:
        return "no run function"
    for word in ACT_BANNED:
        if word in script:
            return f"uses {word}"
    if act["changes"] == "nothing":
        for word in ADDS_ONLY:
            if word in script:
                return f"changes nothing, yet uses {word}"
        if MAKES.search(script):
            return "changes nothing, yet makes something"
        if SETS.search(script):
            return "changes nothing, yet sets something"
    return names_its_app(script, pack)


class MacAppPacks(unittest.TestCase):
    def setUp(self):
        self.packs = json.loads(PACKS.read_text())["packs"]

    def test_every_read_is_a_read(self):
        for pack in self.packs:
            for read in pack["reads"]:
                self.assertIsNone(refusal(read, pack), f'{pack["id"]} {read["id"]}')

    def test_a_pack_is_whole(self):
        ids = [pack["id"] for pack in self.packs]
        self.assertEqual(len(ids), len(set(ids)))
        for pack in self.packs:
            for key in ("id", "name", "summary"):
                self.assertTrue(pack.get(key), f'{pack.get("id")} has no {key}')
            self.assertTrue(pack.get("reads") or pack.get("acts"), f'{pack["id"]} reads nothing and does nothing')
            self.assertTrue(pack.get("reads") or not pack.get("daily"), f'{pack["id"]} shares daily with no read')
            reads = {read["id"]: read for read in pack.get("reads", [])}
            self.assertEqual(len(reads), len(pack["reads"]))
            daily = pack.get("daily")
            if daily:
                self.assertIn(daily["pickFrom"], reads)
                self.assertEqual(reads[daily["read"]].get("args"), ["title"])
                self.assertFalse(reads[daily["pickFrom"]].get("args"))

    def test_every_act_is_within_its_floor(self):
        for pack in self.packs:
            for act in pack.get("acts", []):
                self.assertIsNone(act_refusal(act, pack), f'{pack["id"]} {act["id"]}')

    def test_an_act_says_what_it_takes_and_what_its_card_shows(self):
        for pack in self.packs:
            acts = {act["id"]: act for act in pack.get("acts", [])}
            self.assertEqual(len(acts), len(pack.get("acts", [])), f'{pack["id"]}: two acts with one id')
            reads = {read["id"] for read in pack.get("reads", [])}
            self.assertFalse(reads & set(acts), f'{pack["id"]}: a read and an act share an id')
            for act in acts.values():
                where = f'{pack["id"]} {act["id"]}'
                args = act.get("args", [])
                self.assertTrue(act.get("title") and act.get("about"), where)
                self.assertEqual(set(act.get("takes", {})), set(args), f"{where}: takes names each value")
                self.assertTrue(set(act.get("optional", [])) <= set(args), where)
                card = act.get("card")
                if act["changes"] == "adds":
                    self.assertTrue(card and card.get("title") and card.get("button"), f"{where}: a change waits on a card")
                    named = set(re.findall(r"\{(\w+)\}", " ".join([card["title"]] + card.get("lines", []))))
                    self.assertTrue(named <= set(args), f"{where}: the card names {named - set(args)}")
                    # What the card says in its title is what the press does: a value it names may not be left empty.
                    in_title = set(re.findall(r"\{(\w+)\}", card["title"]))
                    self.assertFalse(in_title & (set(act.get("optional", [])) - set(act.get("fill", {}))), where)
                else:
                    self.assertIsNone(card, f"{where}: an act that changes nothing has no card")
                for value, by in act.get("fill", {}).items():
                    self.assertIn(value, args, where)
                    self.assertEqual(acts.get(by, {}).get("changes"), "nothing", f"{where}: fill runs an act that changes nothing")
            for word, act in pack.get("transport", {}).items():
                self.assertIn(word, {"pause", "resume", "next", "previous", "say"}, pack["id"])
                self.assertEqual(acts.get(act, {}).get("changes"), "nothing", f'{pack["id"]} transport {word}')
                self.assertFalse(acts[act].get("args"), f'{pack["id"]} transport {word} takes no value')

    def test_what_homes_model_is_told_names_every_act(self):
        """portal/applet-verbs.json mac.act lists the acts for the model, with (card) on each that only makes a card."""
        told = json.loads((PACKS.parents[1] / "portal" / "applet-verbs.json").read_text())["applets"]["mac"]["act"]["notes"]
        for pack in self.packs:
            for act in pack.get("acts", []):
                shown = re.search(r"\b%s\b( \{[^}]*\})?( \(card\))?" % re.escape(act["id"]), told)
                self.assertTrue(shown, f'{pack["name"]} {act["id"]} is not in mac.act notes')
                self.assertEqual(bool(shown.group(2)), act["changes"] == "adds", f'{act["id"]}: (card) says whether it waits on one')
                named = set(re.findall(r"(\w+)\??", shown.group(1) or ""))
                self.assertEqual(named, set(act.get("args", [])), f'{act["id"]}: the values the model is told')

    def test_the_act_floor(self):
        pack = {"id": "com.example.App", "name": "App"}
        def act(changes, *lines):
            return {"changes": changes, "source": ["function run(argv) {", 'var app = Application("App");', *lines, "}"]}
        self.assertIsNone(act_refusal(act("nothing", "app.activate();", "app.play(app.playlists[0]);", "var seen = []; seen.push(1);"), pack))
        self.assertIsNone(act_refusal(act("adds", "app.things.push(app.Thing({name: argv[0]}));", "app.things[0].body = argv[1];"), pack))
        for bad in [
            act("nothing", "app.things.push(app.Thing({}));"),
            act("nothing", "var made = app.Thing({});"),
            act("nothing", 'app.things[0].name = "x";'),
            act("nothing", "app.duplicate(app.things[0]);"),
            act("adds", "app.delete(app.things[0]);"),
            act("adds", "app.things[0].close();"),
            act("adds", "app.documents[0].save();"),
            act("adds", "app.make({new: 'thing'});"),
            act("adds", "app.open(argv[0]);"),
            act("adds", 'var other = Application("System Events");'),
            act("adds", 'app.doShellScript("ls");'),
            act("sometimes", "app.play();"),
        ]:
            self.assertIsNotNone(act_refusal(bad, pack), bad["source"])

    def test_the_floor_turns_writes_away(self):
        pack = {"id": "com.example.App", "name": "App"}
        def read(*lines):
            return {"language": "JavaScript", "source": ["function run(argv) {", *lines, "}"]}
        ok = read('var app = Application("App");', "return JSON.stringify({items: app.things.name()});")
        self.assertIsNone(refusal(ok, pack))
        for bad in [
            read('var app = Application("App");', 'app.things[0].body = "x";'),
            read('var app = Application("App");', "app.delete(app.things[0]);", "app.things[0].delete();"),
            read('var app = Application("System Events");'),
            read('var app = Application("App"), other = Application(argv[0]);'),
            read('var app = Application("App");', "app.includeStandardAdditions = true;"),
            read('var app = Application("App");', 'app.doShellScript("ls");'),
            read('ObjC.import("Foundation");', 'var app = Application("App");'),
        ]:
            self.assertIsNotNone(refusal(bad, pack), bad["source"])


if __name__ == "__main__":
    unittest.main()
