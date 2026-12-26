"""The reads, run. Each script runs under osascript with a stand-in where the app would be, so nothing is asked of any app
and macOS asks the person nothing; then every name a script uses is looked for in the real app's scripting dictionary, when
that app is on this Mac.

    python3 -m unittest mac-apps/_tests/test_mac_app_reads.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

PACKS = {p["id"]: p for p in json.loads((pathlib.Path(__file__).resolve().parents[1] / "packs.json").read_text())["packs"]}

# What JavaScript for Automation gives: `things()` is the list, `things[0]` one, `things.name()` everyone's name at once.
STAND_IN = """
function many_(items) {
  var f = function () { return items; };
  Object.defineProperty(f, "length", {value: items.length});
  items.forEach(function (item, i) { f[i] = item; });
  var names = {};
  items.forEach(function (item) { Object.keys(item).forEach(function (k) { names[k] = 1; }); });
  ["title", "url", "name", "objectText", "dueDate", "body"].forEach(function (k) { names[k] = 1; });
  Object.keys(names).forEach(function (k) {
    if (k === "length") return;
    Object.defineProperty(f, k, {configurable: true, value: function () { return items.map(function (item) { return item[k](); }); }});
  });
  f.whose = function (q) { return many_(items.filter(function (item) { return Object.keys(q).every(function (k) { return item[k]() === q[k]; }); })); };
  return f;
}
function one_(fields) {
  var o = {};
  Object.keys(fields).forEach(function (k) { var v = fields[k]; o[k] = typeof v === "function" || (v && v.raw_) ? (v.raw_ ? v.it : v) : function () { return v; }; });
  return o;
}
function tab_(t, u) { return one_({title: t, url: u}); }
function window_(mode, active, tabs) { return one_({mode: mode, activeTabIndex: active, tabs: many_(tabs)}); }
function folder_(title, items, inner) { return one_({title: title, bookmarkItems: many_(items), bookmarkFolders: many_(inner || [])}); }
function missing_() { throw new Error("Can't get object. (-1728)"); }
"""


def stood_in(source):
    """The script with the stand-in where its app was. JavaScript for Automation will not let a script replace `Application`:
    the first version of this file tried, and read the real Chrome. So the app is taken out of the text, and a script that
    still names one is never run."""
    script = re.sub(r"""Application\s*\(\s*["'][^"']*["']\s*\)""", "FAKE", source)
    if "Application" in script:
        raise AssertionError("this script would still ask a real app")
    return script


def run(pack, read, title=None, app="one_({})", closed=False):
    source = "\n".join(next(r for r in PACKS[pack]["reads"] if r["id"] == read)["source"])
    script = STAND_IN + "var FAKE = " + app + ";\nFAKE.running = function () { return " + ("false" if closed else "true") + "; };\n" + stood_in(source)
    command = ["/usr/bin/osascript", "-l", "JavaScript", "-e", script, "--"] + ([title] if title is not None else [])
    done = subprocess.run(command, capture_output=True, text=True, timeout=20)
    if done.returncode:
        raise AssertionError(done.stderr)
    assert done.stdout.isascii(), "an answer is plain ASCII"
    return json.loads(done.stdout)


BROWSER = """one_({
  windows: many_([
    window_("incognito", 1, [tab_("Secret", "https://secret.example/")]),
    window_("normal", 2, [tab_("Snow   report", "https://snow.example/today?me=lawrence#a"), tab_("Front page", "https://front.example/x"),
                          tab_("Settings", "chrome://settings"), tab_("Front page", "https://front.example/x?again")]),
    window_("normal", 1, [tab_("Other", "http://other.example/")])]),
  bookmarksBar: {raw_: 1, it: folder_("Bookmarks Bar", [tab_("Bank", "https://bank.example/in?token=1"), tab_("Trick", "javascript:alert(1)")],
      [folder_("Travel", [], [folder_("Café", [tab_("Map", "https://map.example/a")])])])},
  otherBookmarks: {raw_: 1, it: folder_("Other", [])}
})"""


# The language's own names, and the fields the scripts give their own objects.
LANGUAGE = set("""length indexOf push concat filter map forEach sort join split slice replace test trim toString charCodeAt stringify
  running getFullYear getMonth getDate getHours getMinutes toLowerCase toISOString whose lines says title note due modified""".split())


def names_used(source):
    script = "\n".join(line for line in source if not line.strip().startswith("//"))
    return set(re.findall(r"\.([a-zA-Z]\w*)", re.sub(r'"(\\.|[^"\\])*"', '""', script))) - LANGUAGE


def dictionary(bundle_id):
    """The app's scripting terms as JavaScript writes them ("presenter notes" -> presenterNotes), from its file on disk: the
    app is not started. Asking JavaScript for Automation for them instead starts the app."""
    place = subprocess.run(["/usr/bin/mdfind", f"kMDItemCFBundleIdentifier == '{bundle_id}'"], capture_output=True, text=True).stdout.split("\n")[0]
    words = subprocess.run(["/usr/bin/sdef", place], capture_output=True).stdout if place else b""
    terms = set()
    for node in ET.fromstring(words).iter() if words else []:
        # A class of the system's own suite (document) shows here only where the app extends it.
        name = node.get("name") or node.get("extends")
        if node.tag in ("property", "class", "command", "class-extension") and name:
            for term in (name, node.get("plural") or name + "s"):
                first, *rest = term.split()
                first = first.lower() if first.isupper() else first[0].lower() + first[1:]
                terms.add(first + "".join(word[0].upper() + word[1:] for word in rest))
    return terms


@unittest.skipUnless(shutil.which("osascript"), "reads run on a Mac")
class Reads(unittest.TestCase):
    def test_every_open_tab_the_one_in_front_first_and_never_a_private_one(self):
        for pack in ("com.google.Chrome", "com.microsoft.edgemac"):
            said = run(pack, "pages", "All open tabs", BROWSER)
            self.assertEqual(said["text"].split("\n"), [
                "- Front page (https://front.example/x) [the page in front]",
                "- Snow report (https://snow.example/today)",
                "- Other (http://other.example/)"])
            self.assertEqual(said["says"], "3 pages in 2 windows")
            self.assertEqual(run(pack, "pages", "Open tabs", BROWSER)["title"], "All open tabs", "the name it had on 12-16 still works")

    def test_a_bookmark_folder_is_read_by_its_path(self):
        items = run("com.google.Chrome", "lists", app=BROWSER)["items"]
        self.assertEqual([i["title"] for i in items], ["All open tabs", "Bookmarks bar", "Bookmarks bar › Travel › Café"])
        self.assertEqual([i["detail"] for i in items], ["Now 3 pages in 2 windows", "2 bookmarks", "1 bookmark"])
        self.assertEqual(run("com.google.Chrome", "pages", items[2]["title"], BROWSER)["text"], "- Map (https://map.example/a)")
        self.assertEqual(run("com.google.Chrome", "pages", "Bookmarks bar", BROWSER)["text"], "- Bank (https://bank.example/in)")
        self.assertIn("error", run("com.google.Chrome", "pages", "Bookmarks bar › Gone", BROWSER))

    def test_the_two_browsers_are_read_the_same_way(self):
        chrome, edge = (json.dumps(PACKS[i]["reads"]) for i in ("com.google.Chrome", "com.microsoft.edgemac"))
        self.assertEqual(chrome.replace("Google Chrome", "Microsoft Edge"), edge)

    def test_a_closed_app_is_asked_nothing(self):
        for pack in PACKS.values():
            # A pack with acts and no reads (Music) is held to this by its acts' own tests.
            if pack.get("openIfClosed") is not False or not pack.get("daily"):
                continue
            title = pack["daily"]["preset"][0]
            self.assertIn("is not open", run(pack["id"], pack["daily"]["read"], title, closed=True)["text"])
            self.assertEqual(run(pack["id"], pack["daily"]["pickFrom"], closed=True)["items"][0]["title"], title)

    def test_reminders_what_is_open_soonest_first(self):
        app = """one_({lists: many_([
          one_({name: "Home", reminders: many_([
            one_({name: "Paint", completed: false, dueDate: null, body: null}),
            one_({name: "Done", completed: true, dueDate: null, body: ""}),
            one_({name: "Dentist", completed: false, dueDate: new Date(2026, 11, 18, 15, 5), body: "Bring\\n the card"}),
            one_({name: "Bins", completed: false, dueDate: new Date(2026, 11, 17), body: ""})])}),
          one_({name: "Empty", reminders: many_([])}),
          one_({name: "Home", reminders: many_([one_({name: "Work copy", completed: false, dueDate: null, body: ""})])})])})"""
        said = run("com.apple.reminders", "list", "Home", app)
        self.assertEqual(said["text"], "- Bins (due 2026-12-17)\n- Dentist (due 2026-12-18 15:05)\n  Bring the card\n- Paint\n- Work copy")
        self.assertEqual(said["says"], "4 open reminders")
        self.assertEqual(run("com.apple.reminders", "list", "Empty", app)["text"], "Nothing is open on this list.")
        self.assertIn("error", run("com.apple.reminders", "list", "Gone", app))
        self.assertEqual([i["title"] for i in run("com.apple.reminders", "lists", app=app)["items"]], ["Home", "Empty", "Home"])

    def test_keynote_slides_with_and_without_a_title(self):
        app = """one_({documents: many_([
          one_({name: "Pitch", passwordProtected: false, slides: many_([
            one_({skipped: false, presenterNotes: "Say hello", defaultTitleItem: {raw_: 1, it: one_({objectText: "Why now"})},
                  defaultBodyItem: {raw_: 1, it: one_({objectText: missing_})}, textItems: many_([one_({objectText: "Why now"}), one_({objectText: "Three reasons"})])}),
            one_({skipped: true, presenterNotes: "", defaultTitleItem: {raw_: 1, it: one_({objectText: missing_})},
                  defaultBodyItem: {raw_: 1, it: one_({objectText: missing_})}, textItems: many_([])})])}),
          one_({name: "Private", passwordProtected: true, slides: missing_})])})"""
        said = run("com.apple.iWork.Keynote", "open", "Open presentations", app)
        self.assertEqual(said["text"], "# Pitch\nSlide 1: Why now\nThree reasons\nNotes: Say hello\n\nSlide 2 (skipped): (no words)\n\n"
                                       "# Private\n(It has a password, so it was not read.)")
        self.assertEqual(said["says"], "2 presentations open")
        self.assertIn("No presentation is open", run("com.apple.iWork.Keynote", "open", "Open presentations", "one_({documents: many_([])})")["text"])

    def test_pages_documents(self):
        app = """one_({documents: many_([
          one_({name: "Letter", passwordProtected: false, documentBody: true, bodyText: "Dear ’Roger’"}),
          one_({name: "Poster", passwordProtected: false, documentBody: false, bodyText: missing_})])})"""
        said = run("com.apple.iWork.Pages", "open", "Open documents", app)
        self.assertTrue(said["text"].startswith("# Letter\nDear ’Roger’\n\n# Poster\n(It is laid out page by page"))

    def test_every_name_a_read_uses_is_in_the_apps_own_dictionary(self):
        checked = 0
        for pack in PACKS.values():
            terms = dictionary(pack["id"])
            checked += 1 if terms else 0
            for read in pack["reads"] if terms else []:
                self.assertFalse(names_used(read["source"]) - terms, f'{pack["name"]} {read["id"]}')
        if not checked:
            self.skipTest("none of these apps is here")
        self.assertEqual(names_used(["var n = deck.slides.presenterNote();"]) - dictionary("com.apple.iWork.Keynote"),
                         {"presenterNote"} if dictionary("com.apple.iWork.Keynote") else {"slides", "presenterNote"}, "a misspelt name is caught")


if __name__ == "__main__":
    unittest.main()
