"""The app packs are reads: a script that names another app, runs a shell command, loads other code, or sets, makes,
moves or deletes something does not belong in one. The Mac app holds the same floor (MacAppRules.refusal); this keeps a
pull request honest before the app ever sees it.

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
            for key in ("id", "name", "summary", "reads"):
                self.assertTrue(pack.get(key), f'{pack.get("id")} has no {key}')
            reads = {read["id"]: read for read in pack["reads"]}
            self.assertEqual(len(reads), len(pack["reads"]))
            daily = pack.get("daily")
            if daily:
                self.assertIn(daily["pickFrom"], reads)
                self.assertEqual(reads[daily["read"]].get("args"), ["title"])
                self.assertFalse(reads[daily["pickFrom"]].get("args"))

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
