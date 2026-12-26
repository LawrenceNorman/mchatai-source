"""The acts, run (Phase MB.3, 2026-12-21). Each act's script runs under osascript with a stand-in where the app would be, as
the reads do, so nothing is asked of Notes, Music or Keynote and macOS asks the person nothing. The stand-in writes down
what the script asked of it (show this note, play that playlist, add a slide with these words), and the test reads that
back. Then every name an act uses is looked for in the real app's scripting dictionary, from its file on disk.

    python3 -m unittest mac-apps/_tests/test_mac_app_acts.py
"""
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("reads", HERE / "test_mac_app_reads.py")
reads = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reads)

PACKS = {p["id"]: p for p in json.loads((HERE.parent / "packs.json").read_text())["packs"]}
NOTES, MUSIC, KEYNOTE = "com.apple.Notes", "com.apple.Music", "com.apple.iWork.Keynote"

# A list that grows (push), answers length and [i] as JavaScript for Automation does, and gives everyone's field at once.
# A function call on the stand-in is written down in CALLS_, with the names of what it was given.
STAND_IN = reads.STAND_IN + """
var CALLS_ = [], MADE_ = [];
function label_(x) { return x && x.label_ ? x.label_ : (x && typeof x === "object" ? JSON.stringify(x, function (k, v) { return v && v.label_ ? v.label_ : v; }) : x); }
function call_(name, answer) { return function () { CALLS_.push([name].concat(Array.prototype.slice.call(arguments).map(label_))); return answer ? answer.apply(null, arguments) : undefined; }; }
function list_(items, fields) {
  var f = function () { return items; };
  Object.defineProperty(f, "length", {get: function () { return items.length; }});
  for (var i = 0; i < 64; i++) (function (i) { Object.defineProperty(f, i, {get: function () { return items[i]; }}); })(i);
  f.push = function (x) { items.push(x); CALLS_.push(["push", label_(x)]); };
  // defineProperty: a function's own name cannot be set by assignment, and `name` is the field asked for most.
  (fields || ["name"]).forEach(function (k) { Object.defineProperty(f, k, {configurable: true, value: function () { return items.map(function (item) { return item[k](); }); }}); });
  return f;
}
function thing_(label, fields) { var o = one_(fields); o.label_ = label; return o; }
"""

# Names the scripts give their own values, and what every Application answers to without its dictionary.
OWN = {"it", "error", "state", "song", "by", "line", "value", "done", "activate", "running", "delay", "parseInt", "isNaN"}


def act(pack, act_id, args=(), app="one_({})", closed=False):
    """Runs one act with the stand-in; its answer, with `calls_` (what it asked) and `made_` (what it made, as it was left)."""
    source = "\n".join(next(a for a in PACKS[pack]["acts"] if a["id"] == act_id)["source"])
    body = reads.stood_in(source).replace("function run(", "function act_(")
    script = (STAND_IN + "var FAKE = " + app + ";\nFAKE.running = function () { return " + ("false" if closed else "true") + "; };\n"
              + body + "\nfunction run(argv) { var raw = act_(argv), out = JSON.parse(raw); out.calls_ = CALLS_;"
              " out.made_ = MADE_.map(function (m) { return m.left_(); }); out.ascii_ = /^[\\x00-\\x7f]*$/.test(raw); return JSON.stringify(out); }")
    done = subprocess.run(["/usr/bin/osascript", "-l", "JavaScript", "-e", script, "--", *args], capture_output=True, text=True, timeout=20)
    if done.returncode:
        raise AssertionError(done.stderr)
    out = json.loads(done.stdout)
    assert out.pop("ascii_"), "an answer is plain ASCII"
    return out


NOTES_APP = """(function () {
  var notes = [thing_("old todo", {name: "ToDOs:", modificationDate: new Date(2026, 0, 1)}),
               thing_("todo", {name: "ToDOs:", modificationDate: new Date(2026, 11, 20)}),
               thing_("tech", {name: "ToDo Tech stuff", modificationDate: new Date(2026, 11, 1)}),
               thing_("trip", {name: "Trip <Paris> & more", modificationDate: new Date(2026, 5, 1)})];
  var folder = one_({name: "Notes", notes: {raw_: 1, it: list_(notes, ["name", "modificationDate"])}});
  var app = one_({notes: {raw_: 1, it: list_(notes, ["name", "modificationDate"])}, defaultAccount: {raw_: 1, it: one_({defaultFolder: {raw_: 1, it: folder}})}});
  app.show = call_("show"); app.activate = call_("activate");
  app.Note = function (props) { var made = {label_: "note " + props.body, left_: function () { return props; }}; MADE_.push(made); return made; };
  return app;
})()"""

MUSIC_APP = """(function () {
  var track = function (name, artist) { return thing_(name, {name: name, artist: artist}); };
  var songs = [track("Blue in Green", "Miles Davis"), track("So What", "Miles Davis"), track("So What", "A Cover Band"), track("Clocks", "Coldplay")];
  var lists = [thing_("Library", {name: "Library", smart: false}), thing_("Chill", {name: "Chill", smart: false}),
               thing_("Chill Mix", {name: "Chill Mix", smart: false}), thing_("Morning Workout", {name: "Morning Workout", smart: false}),
               thing_("Recently Added", {name: "Recently Added", smart: true})];
  var state = "playing", at = 0;
  var app = one_({playlists: {raw_: 1, it: list_(lists, ["name", "smart"])}, userPlaylists: {raw_: 1, it: list_(lists.slice(1), ["name", "smart"])},
                  libraryPlaylists: {raw_: 1, it: list_([thing_("library", {name: "Library"})])},
                  playerState: function () { return state; },
                  currentTrack: {raw_: 1, it: {name: function () { return songs[at].name(); }, artist: function () { return songs[at].artist(); }}}});
  app.play = call_("play", function () { state = "playing"; }); app.pause = call_("pause", function () { state = "paused"; });
  app.nextTrack = call_("nextTrack", function () { at += 1; }); app.previousTrack = call_("previousTrack", function () { at = Math.max(0, at - 1); });
  app.duplicate = call_("duplicate");
  app.search = call_("search", function (where, how) {
    var words = how.for.toLowerCase().split(" ");
    return songs.filter(function (s) {
      var text = (how.only === "names" ? s.name() : s.name() + " " + s.artist()).toLowerCase();
      return words.every(function (w) { return text.indexOf(w) >= 0; });
    });
  });
  return app;
})()"""

KEYNOTE_APP = """(function () {
  var layout = function (name, title, body, pictures) {
    return thing_(name, {name: name, titleShowing: title, bodyShowing: body, images: {raw_: 1, it: list_(new Array(pictures).fill(0).map(function () { return one_({}); }))}});
  };
  var layouts = [layout("Title", true, false, 0), layout("Title & Photo", true, true, 1), layout("Title & Bullets", true, true, 0), layout("Photo", false, false, 3)];
  var slide = function (n) { return thing_("slide " + n, {}); };
  var deck = function (name) {
    return thing_(name, {name: name, slides: {raw_: 1, it: list_([slide(1), slide(2), slide(3)])}, slideLayouts: {raw_: 1, it: list_(layouts)}});
  };
  var app = one_({documents: {raw_: 1, it: list_([deck("Q4 Plan"), deck("Board.key")])}});
  app.activate = call_("activate"); app.start = call_("start"); app.stop = call_("stop");
  app.showNext = call_("showNext"); app.showPrevious = call_("showPrevious");
  app.Slide = function (props) {
    var title = {objectText: ""}, body = {objectText: ""};
    var made = {label_: "slide on " + props.baseLayout.label_, defaultTitleItem: title, defaultBodyItem: body,
                left_: function () { return {layout: props.baseLayout.label_, title: title.objectText, body: body.objectText}; }};
    MADE_.push(made);
    return made;
  };
  return app;
})()"""


@unittest.skipUnless(shutil.which("osascript"), "acts run on a Mac")
class Acts(unittest.TestCase):
    # Notes

    def test_a_note_is_shown_by_the_title_they_say_the_last_edited_first(self):
        said = act(NOTES, "show", ["todos"], NOTES_APP)
        self.assertEqual(said["calls_"], [["show", "todo"], ["activate"]])
        self.assertEqual(said["done"], "The note “ToDOs:” is open in Notes.")
        self.assertEqual(act(NOTES, "show", ["todo tech"], NOTES_APP)["calls_"][0], ["show", "tech"], "a title that starts with the words")
        for missing in (["Groceries"], [""]):
            said = act(NOTES, "show", missing, NOTES_APP)
            self.assertIn("error", said)
            self.assertEqual(said["calls_"], [], "nothing is shown")

    def test_a_new_note_is_made_with_its_title_as_heading_and_nothing_else_touched(self):
        said = act(NOTES, "newNote", ["Trip <Paris> & more", "Passport\n\nTickets\n"], NOTES_APP)
        self.assertEqual(said["made_"], [{"body": "<div><h1>Trip &lt;Paris&gt; &amp; more</h1></div><div>Passport</div><div><br></div><div>Tickets</div>"}])
        self.assertEqual([c[0] for c in said["calls_"]], ["push"], "one note pushed, nothing shown or changed")
        self.assertIn("in the folder “Notes”", said["done"])
        self.assertEqual(act(NOTES, "newNote", ["Just a title", ""], NOTES_APP)["made_"], [{"body": "<div><h1>Just a title</h1></div>"}])
        self.assertIn("error", act(NOTES, "newNote", ["  ", "words"], NOTES_APP))

    # Music

    def test_a_closed_music_app_is_not_started_by_pause_or_skip(self):
        for one in ("pause", "next", "previous", "resume"):
            said = act(MUSIC, one, app=MUSIC_APP, closed=True)
            self.assertIn("not open", said["error"])
            self.assertEqual(said["calls_"], [], one)
        self.assertIn("not open", act(MUSIC, "nowPlaying", app=MUSIC_APP, closed=True)["done"])

    def test_the_buttons_say_what_is_so_after_the_press(self):
        said = act(MUSIC, "next", app=MUSIC_APP)
        self.assertEqual(said["calls_"], [["nextTrack"]])
        self.assertEqual(said["done"], "Now playing “So What” by Miles Davis in the Music app.")
        self.assertEqual(act(MUSIC, "pause", app=MUSIC_APP)["done"], "Paused: “Blue in Green” by Miles Davis in the Music app.")
        self.assertEqual(act(MUSIC, "nowPlaying", app=MUSIC_APP)["song"], "Blue in Green")

    def test_a_playlist_by_its_name_then_by_its_start_then_by_a_word(self):
        self.assertEqual(act(MUSIC, "playPlaylist", ["chill"], MUSIC_APP)["calls_"], [["play", "Chill"]])
        self.assertEqual(act(MUSIC, "playPlaylist", ["Chill Mix playlist"], MUSIC_APP)["calls_"], [["play", "Chill Mix"]])
        self.assertEqual(act(MUSIC, "playPlaylist", ["workout"], MUSIC_APP)["calls_"], [["play", "Morning Workout"]])
        said = act(MUSIC, "playPlaylist", ["Evening chillout"], MUSIC_APP)
        self.assertIn("error", said)
        self.assertEqual(said["calls_"], [])
        self.assertEqual(said["candidates"], [], "no playlist holds 'evening' or 'chillout' whole")
        self.assertEqual(act(MUSIC, "playPlaylist", ["Mix of the week"], MUSIC_APP)["candidates"], ["Chill Mix"])

    def test_a_song_by_its_name_and_its_artist(self):
        said = act(MUSIC, "playSong", ["so what", "a cover band"], MUSIC_APP)
        self.assertEqual(said["calls_"][-1], ["play", "So What"])
        self.assertEqual(said["by"], "A Cover Band")
        self.assertEqual(act(MUSIC, "playSong", ["clocks", ""], MUSIC_APP)["song"], "Clocks")
        self.assertIn("error", act(MUSIC, "playSong", ["Yesterday", ""], MUSIC_APP))

    def test_a_song_goes_into_their_own_playlist_and_never_a_smart_one(self):
        said = act(MUSIC, "addSongToPlaylist", ["So What", "chill", "Miles Davis"], MUSIC_APP)
        self.assertEqual(said["calls_"][-1][0:2], ["duplicate", "So What"])
        self.assertIn("Chill", said["calls_"][-1][2])
        self.assertEqual(said["done"], "Added “So What” by Miles Davis to the playlist “Chill”.")
        for nope in (["So What", "Recently Added", ""], ["So What", "Gone", ""], ["Yesterday", "Chill", ""]):
            said = act(MUSIC, "addSongToPlaylist", nope, MUSIC_APP)
            self.assertIn("nothing was added", said["error"])
            self.assertFalse([c for c in said["calls_"] if c[0] == "duplicate"], nope)

    # Keynote

    def test_keynote_closed_is_not_started(self):
        for one, args in (("frontDeck", []), ("play", ["", ""]), ("stop", [""]), ("addSlide", ["Why now", "", "Q4 Plan"]), ("nextSlide", [])):
            said = act(KEYNOTE, one, args, KEYNOTE_APP, closed=True)
            self.assertIn("not open", said["error"], one)
            self.assertEqual(said["calls_"], [], one)

    def test_the_deck_in_front_and_by_its_name(self):
        self.assertEqual(act(KEYNOTE, "frontDeck", app=KEYNOTE_APP)["value"], "Q4 Plan")
        said = act(KEYNOTE, "play", ["2", "board"], KEYNOTE_APP)
        self.assertEqual(said["calls_"], [["activate"], ["start", "Board.key", json.dumps({"from": "slide 2"}, separators=(",", ":"))]])
        self.assertIn("from slide 2 of 3", said["done"])
        self.assertIn("has 3 slides", act(KEYNOTE, "play", ["9", ""], KEYNOTE_APP)["error"])
        self.assertIn("No presentation called", act(KEYNOTE, "play", ["", "Gone"], KEYNOTE_APP)["error"])
        self.assertIn("No presentation is open", act(KEYNOTE, "frontDeck", app="one_({documents: {raw_: 1, it: list_([])}})")["error"])

    def test_a_slide_is_added_at_the_end_on_a_title_and_body_layout(self):
        said = act(KEYNOTE, "addSlide", ["Why now", "Costs fell\nPeople asked", "Q4 Plan"], KEYNOTE_APP)
        self.assertEqual(said["made_"], [{"layout": "Title & Bullets", "title": "Why now", "body": "Costs fell\nPeople asked"}])
        self.assertEqual([c[0] for c in said["calls_"]], ["push"])
        self.assertEqual(said["done"], "Added slide 4, “Why now”, to “Q4 Plan” in Keynote.")
        self.assertEqual(act(KEYNOTE, "addSlide", ["Thanks", "", "Q4 Plan"], KEYNOTE_APP)["made_"][0]["body"], "", "no body, none set")
        for nope in (["", "x", "Q4 Plan"], ["Why now", "", "Gone"]):
            said = act(KEYNOTE, "addSlide", nope, KEYNOTE_APP)
            self.assertIn("error", said)
            self.assertEqual(said["made_"], [])

    def test_slideshow_buttons(self):
        self.assertEqual(act(KEYNOTE, "nextSlide", app=KEYNOTE_APP)["calls_"], [["showNext"]])
        self.assertEqual(act(KEYNOTE, "previousSlide", app=KEYNOTE_APP)["calls_"], [["showPrevious"]])
        self.assertEqual(act(KEYNOTE, "stop", [""], KEYNOTE_APP)["calls_"], [["stop", "Q4 Plan"]])

    # Every app

    def test_every_name_an_act_uses_is_in_the_apps_own_dictionary(self):
        checked = 0
        for pack in PACKS.values():
            terms = reads.dictionary(pack["id"]) if pack.get("acts") else set()
            checked += 1 if terms else 0
            for one in pack.get("acts", []) if terms else []:
                used = {name[0].lower() + name[1:] for name in reads.names_used(one["source"])}
                self.assertFalse(used - terms - OWN - {w.lower() for w in reads.LANGUAGE}, f'{pack["name"]} {one["id"]}')
        if not checked:
            self.skipTest("none of these apps is here")

    def test_each_act_is_tried_here(self):
        """A new act gets a test in this file: one that is never run here is one whose script nobody has seen work."""
        here = (HERE / "test_mac_app_acts.py").read_text()
        for pack in PACKS.values():
            for one in pack.get("acts", []):
                self.assertTrue(re.search(r'"%s"' % re.escape(one["id"]), here), f'{pack["name"]} {one["id"]} is not tried')


if __name__ == "__main__":
    unittest.main()
