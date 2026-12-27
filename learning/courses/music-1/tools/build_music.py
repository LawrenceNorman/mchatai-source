#!/usr/bin/env python3
"""Build a Learning Music book from its one course file: every unit's chapter, quiz set, day cards, sound specs
and figure specs, then the Guide's map, materials list and day program. The tools of every music book live here,
in music-1/tools; --course names the book (default music-1, or $MUSIC_COURSE).

    python3 mchatai-source/learning/courses/music-1/tools/build_music.py            # every unit, the map, the materials
    python3 mchatai-source/learning/courses/music-1/tools/build_music.py u04-major-scale
    python3 mchatai-source/learning/courses/music-1/tools/build_music.py --course music-2

The prose in course.json never spells a scale, a chord or an interval by hand. It asks for one with a
template, and theory.py computes it:

  inline   {{scale G major}}  {{scale+ G major}}  {{steps major}}  {{deg D major 7}}  {{sig D major}}
           {{chord Am}}  {{chordname Am}}  {{sym F#dim}}  {{size C E}}  {{iname C E}}  {{above C 2 4}}
           {{roman G major IV}}  {{romans G major I IV V}}  {{fret 6 5}}  {{secs 120}}  {{calc 12*4}}
           {{relminor C}}  {{relmajor A}}  {{note F#}}  {{song ode-to-joy}}
  block    {{keyboard C4 E4 G4}}  {{box C}}  {{boxes C G D}}  {{tab 6:0 5:2 |}}  {{tabnotes C3 D3 E3 bars=4}}
           {{tabscale C major}}  {{staff C4 D4 E4}}  {{rhythm 4/4 q:E q:E h:F}}  {{songrhythm ode-to-joy theme-a 0 4}}
           {{chart A major I7 I7 …}}  {{diatonic G major}}  {{diatonic7 C major}}  {{intervals C}}
           {{worked-scale G major}}  {{worked-chord Am}}  {{fretboard 6 5}}  {{listen u04-1}}

A block template is a paragraph by itself. A template that cannot be computed (a bar that does not add up, a
chord shape that does not sound its chord) stops the build.
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import theory as t  # noqa: E402
import pictures as p  # noqa: E402

SOURCE = HERE.parents[3]                                      # mchatai-source
PLATFORM = SOURCE.parent
SONGS = SOURCE / "frameworks/loopstar/songbook/songs"


def _course_id():
    """--course <id> (taken off argv, so a script's own arguments parse as before), else $MUSIC_COURSE, else music-1."""
    if "--course" in sys.argv:
        at = sys.argv.index("--course")
        chosen = sys.argv[at + 1]
        del sys.argv[at:at + 2]
        return chosen
    return os.environ.get("MUSIC_COURSE", "music-1")


COURSE_ID = _course_id()
COURSE_DIR = SOURCE / "learning/courses" / COURSE_ID
COURSE_FILE = COURSE_DIR / "course.json"
# One guide holds one book (learning/tools/check_guide.py): Book 1's is guides/music, a later book's guides/music-N.
GUIDE_ID = "music" if COURSE_ID == "music-1" else COURSE_ID
GUIDE_DIR = SOURCE / "learning/guides" / GUIDE_ID
OPEN = "https://mchatai.com/open/?to="                        # an app link a web page or a card can follow
READ_AROUND = PLATFORM / "_datasets/music-course/stories/music-course/chapters"
TEMPLATE = re.compile(r"\{\{([^{}]+)\}\}")
SONG_LINK = "com.sevenhillsstudio.mchatai://loopstar?song={}"
INSTRUMENTS = ["upright-piano", "spanish-guitar", "electric-guitar", "finger-bass"]


def load_course():
    return json.loads(COURSE_FILE.read_text())


def song(song_id):
    return json.loads((SONGS / f"{song_id}.json").read_text())


def listing(items, conj="and"):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return ", ".join(items[:-1]) + f" {conj} " + items[-1]


def note_list(notes):
    return ", ".join(n.name() for n in notes)


def song_bars(song_id, section, lo=0, hi=None):
    """A Song Book section's chords bar by bar: the chord sounding at the start of each bar, bars lo to hi."""
    s = song(song_id)
    beats = t.meter_beats(s["meter"])
    chords = t.song_chords(s, section)
    total = int(round(max(st + ln for st, ln, _ in chords) / beats))
    bars = [next(sym for st, ln, sym in chords if st <= b * beats < st + ln) for b in range(total)]
    return bars[lo:hi]


def walk_of(make):
    """A walk sound's chords, one per bar, and its bass line (theory.walk_line), from symbols or a Song Book cut."""
    if "song" in make:
        lo, hi = make.get("bars", [0, None])
        syms = song_bars(make["song"], make["section"], lo, hi)
    else:
        syms = make["symbols"]
    bars = t.walk_line(syms, make.get("pattern", ["R", "3", "5", "A"]), start=midi_of(make.get("start", "C2")),
                       then=make.get("then"))
    return syms, bars


def bass_role_words(n, role, next_root):
    """What a note of a bass line is doing, in words: its chord role, or how it leads to the next root."""
    words = {"R": "root", "3": "third", "5": "fifth", "7": "seventh", "2": "second", "4": "fourth", "6": "sixth"}
    if role in words:
        return words[role]
    if role == "D":
        return f"{next_root.name()}'s fifth"
    up = (next_root.pc - n.pc) % 12
    if role.startswith("A"):
        return f"half step below {next_root.name()}" if up == 1 else f"half step above {next_root.name()}"
    return f"step below {next_root.name()}" if up in (1, 2) else f"step above {next_root.name()}"


def unit_sound(ctx, sound_id):
    return next(s_ for s_ in ctx.unit.get("sounds", []) if s_["id"] == sound_id)["make"]


NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven"]
JOBS = {1: "home (tonic)", 2: "away (subdominant)", 3: "home, weakly (tonic)", 4: "away (subdominant)",
        5: "pull (dominant)", 6: "home (tonic)", 7: "pull (dominant)"}
ORDINALS = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh"}
# A chord's notes above its root, as (letters up, half steps up) within the octave: the colour tones and the notes
# they are told apart from
COLOUR_TONES = {"3": (2, 4), "5": (4, 7), "b6": (5, 8), "6": (5, 9), "7": (6, 10), "maj7": (6, 11), "b9": (1, 1),
                "9": (1, 2), "11": (3, 5), "b13": (5, 8), "13": (5, 9), "sus2": (1, 2), "sus4": (3, 5)}


def chord_scale_in(key, sym):
    """A chord's scale in a key: the key's notes from the chord's root, the mode of that degree. (mode, notes)"""
    root = t.parse_chord(sym)[0]
    letters = [n.letter for n in t.scale(key)]
    mode = t.MODES[letters.index(root.letter)]
    return mode, t.scale(f"{root.name(ascii=True)} {mode}")


def key_chord_scale(key, sym):
    """A chord's scale in a key, for any chord: the key's notes from the chord's root, each replaced by the chord's
    own note on the same letter. A7 in C major → A, B, C♯, D, E, F, G."""
    root = t.parse_chord(sym)[0]
    sc = t.scale(key)
    i = [n.letter for n in sc].index(root.letter)
    own = {n.letter: n for n in t.chord(sym)}
    return [own.get(n.letter, n) for n in sc[i:] + sc[:i]]


def avoid_notes(scale, sym):
    """Scale notes off the chord that sit a half step above one of its tones: they clash held or on a strong beat."""
    tones = {x.pc for x in t.chord(sym)}
    return [n for n in scale if n.pc not in tones and (n.pc - 1) % 12 in tones]


def down_beats(key):
    """Running down a scale from its tonic in eighth notes, eight notes: the four on the beats."""
    sc = t.scale(key)
    run = [sc[0]] + sc[::-1][:7]
    return run[0::2]


def mode_name(kind):
    """'dorian' → 'Dorian'; 'whole tone', 'major', 'melodic minor' stay as they are."""
    return kind.capitalize() if kind in t.MODES or kind == "phrygian dominant" else kind


def key_words(key):
    """'F# minor' → 'F♯ minor'."""
    tonic, kind = t.parse_key(key)
    return f"{tonic.name()} {kind}"


def bar_basses(sb, section, lo, hi):
    """[(bar, chord symbol, lowest note)] of a Song Book section, bar by bar: the bass its figuration states."""
    beats = t.meter_beats(sb["meter"])
    events = t.song_events(sb, section)
    chords = t.song_chords(sb, section)
    out = []
    for bar in range(lo, hi):
        inside = [x for b0, _, x in events if bar * beats <= b0 < (bar + 1) * beats]
        under = [sym for c0, ln, sym in chords if c0 <= bar * beats < c0 + ln]
        if inside and under:
            out.append((bar + 1, under[0], min(inside, key=lambda x: x.midi)))
    return out


def signature_words(key):
    sharps, flats = t.key_signature(key)
    marks = sharps or flats
    if not marks:
        return "no sharps or flats"
    kind = "sharp" if sharps else "flat"
    count = NUMBER_WORDS[len(marks)]
    return f"{count} {kind}{'s' if len(marks) > 1 else ''}, {listing(n.name() for n in marks)}"


def parse_opts(words):
    args, opts = [], {}
    for w in words:
        if "=" in w and not w.startswith("|") and not re.match(r"[A-G]", w):     # D/A=xxx232 is a chord and its shape
            k, v = w.split("=", 1)
            opts[k] = v
        else:
            args.append(w)
    return args, opts


# ── templates ────────────────────────────────────────────────────────────────

class Context:
    """What a unit's rendering collects besides text: figures, sounds placed, the paragraph before each."""

    def __init__(self, unit):
        self.unit = unit
        self.figures = []
        self.sounds_placed = {}


def inline(cmd, args, ctx):
    a = " ".join(args)
    if cmd == "scale":
        return note_list(t.scale(a))
    if cmd == "scale+":
        return note_list(t.scale(a, octave=True))
    if cmd == "steps":
        key = a if t.Note.PATTERN.match(args[0]) else f"C {a}"
        return ", ".join(t.step_words(t.scale_steps(key)))
    if cmd == "semis":
        return ", ".join(str(s) for s in t.scale_steps(a))
    if cmd == "deg":
        *key, n = args
        return t.degree(" ".join(key), int(n)).name()
    if cmd == "sig":
        return signature_words(a)
    if cmd == "chord":
        return note_list(t.chord(a))
    if cmd == "chordname":
        return t.chord_name(a)
    if cmd == "sym":
        return t.chord_symbol(a)
    if cmd == "size":
        return str(t.semitones(args[0], args[1]))
    if cmd == "iname":
        return t.interval_name(args[0], args[1])
    if cmd == "above":
        return t.above(args[0], int(args[1]), int(args[2])).name()
    if cmd == "roman":
        *key, numeral = args
        return t.chord_symbol(t.roman(" ".join(key[:2]), numeral))
    if cmd == "romans":
        key, numerals = " ".join(args[:2]), args[2:]
        return listing(t.chord_symbol(t.roman(key, n)) for n in numerals)
    if cmd == "fret":
        return t.fret_note(int(args[0]), int(args[1])).name()
    if cmd == "fretb":
        return t.fret_note(int(args[0]), int(args[1]), prefer="flat").name()
    if cmd == "secs":
        return t.fmt_number(t.seconds_per_beat(float(args[0])))
    if cmd == "calc":
        if not re.fullmatch(r"[0-9.+\-*/() ]+", a):
            raise ValueError(f"calc takes arithmetic only: {a!r}")
        return t.fmt_number(eval(a, {"__builtins__": {}}, {}))      # digits and + - * / ( ) only
    if cmd == "chromatic":
        start = t.note(args[0] if args else "C4")
        start = t.Note(start.letter, start.acc, start.octave or 4)
        return ", ".join(t.from_midi(start.midi + k, args[1] if len(args) > 1 else "sharp").name() for k in range(12))
    if cmd == "songnotes":
        s = song(args[0])
        beats = t.meter_beats(s["meter"])
        lo, hi = int(args[2]), int(args[3])
        notes = [n.name() for b_, d, n in t.song_events(s, args[1]) if lo * beats <= b_ < hi * beats]
        return ", ".join(notes[:int(args[4])] if len(args) > 4 else notes)      # a fifth word: only the first N
    if cmd == "songfirst":
        s = song(args[0])
        return ", ".join(n.name() for b_, d, n in t.song_events(s, args[1])[: int(args[2])])
    if cmd == "opening":
        # The first interval of a section's tune: its first two notes of different pitch.
        s = song(args[0])
        events = t.song_events(s, args[1])
        first = events[0][2]
        second = next(n for _, _, n in events[1:] if n.midi != first.midi)
        lo, hi = (first, second) if second.midi > first.midi else (second, first)
        way = "up" if second.midi > first.midi else "down"
        size = abs(second.midi - first.midi)
        return (f"{first.name()} {way} to {second.name()}, {size} half step{'s' if size != 1 else ''}, "
                f"a {t.interval_name(lo, hi)}")
    if cmd == "letters":
        # The letter names from one note up to another, both ends included (the count behind an interval's number).
        lo, hi = t.note(args[0]), t.note(args[1])
        n = (t.LETTERS.index(hi.letter) - t.LETTERS.index(lo.letter)) % 7
        names = [t.letter_up(lo.letter, k) for k in range(n + 1)]
        names[0], names[-1] = lo.name(), hi.name()
        return ", ".join(names)
    if cmd == "walk":
        # Every half step from one note up to another, the first left out, the last spelled as given.
        lo, hi = t.note(args[0]), t.note(args[1])
        size = t.semitones(lo, hi)
        start = t.Note(lo.letter, lo.acc, 4)
        names = [t.from_midi(start.midi + k).name() for k in range(1, size + 1)]
        names[-1] = hi.name()
        return ", ".join(names)
    if cmd == "ratio":
        import math
        return f"{12 * math.log2(float(args[0]) / float(args[1])):.2f}"
    if cmd == "songset":
        s = song(args[0])
        beats = t.meter_beats(s["meter"])
        lo, hi = (int(args[2]), int(args[3])) if len(args) > 3 else (0, 10 ** 6)
        seen = {}
        for b_, d, n in t.song_events(s, args[1]):
            if lo * beats <= b_ < hi * beats:
                seen.setdefault(n.midi, n)
        return listing(seen[m].name() for m in sorted(seen))
    if cmd == "pos":
        s_, f_ = t.first_position(args[0])
        return f"string {s_}, fret {f_}" if f_ else f"string {s_}, open"
    if cmd == "fretwalk":
        return ", ".join(t.fret_note(int(args[0]), k).name() for k in range(1, int(args[1]) + 1))
    if cmd == "calc4":
        if not re.fullmatch(r"[0-9.+\-*/() ]+", a):
            raise ValueError(f"calc takes arithmetic only: {a!r}")
        return f"{eval(a, {'__builtins__': {}}, {}):.4f}".rstrip("0").rstrip(".")
    if cmd == "relminor":
        return t.relative_minor(args[0]).name() + " minor"
    if cmd == "relmajor":
        return t.relative_major(args[0]).name() + " major"
    if cmd == "tuning":
        return listing(t.note(t.TUNING[k]).name() for k in (6, 5, 4, 3, 2, 1))
    if cmd == "note":
        return t.note(args[0]).name()
    if cmd == "song":
        s = song(args[0])
        return f"*{s['title']}*"
    if cmd == "lastnote":
        # The last melody note of bars LO to HI of a section: where a line comes to rest.
        sb, lo, hi = song(args[0]), float(args[2]), float(args[3])
        beats = t.meter_beats(sb["meter"])
        line = [n for b0, _, n in t.song_events(sb, args[1]) if lo * beats <= b0 < hi * beats]
        return line[-1].name()
    if cmd == "beatone":
        # How many of a song's notes on beat 1 belong to the chord under them, over the named sections: "13 of the 14".
        sb, hits, total = song(args[0]), 0, 0
        beats = t.meter_beats(sb["meter"])
        for section in args[1:]:
            chords = t.song_chords(sb, section)
            for start, _, n in t.song_events(sb, section):
                if abs(start % beats) > 1e-9:
                    continue
                under = [sym for c0, ln, sym in chords if c0 <= start < c0 + ln]
                total += 1
                hits += bool(under) and n.pc in {x.pc for x in t.chord(under[0])}
        return f"{hits} of the {total}"
    if cmd == "inv":
        # {{inv C 1}}: a chord with its nth note lowest, rising: E, G, C
        return note_list(t.inversion(args[0], int(args[1])))
    if cmd == "position":
        # {{position C/E}} or {{position Dm7 C}}: which inversion the bass note makes
        return t.position(args[0], args[1] if len(args) > 1 else None)
    if cmd == "arp":
        return note_list(t.arpeggio(args[0]))
    if cmd == "common":
        shared = t.common_tones(args[0], args[1])
        return listing(x.name() for x in shared) if shared else "no notes"
    if cmd == "lead":
        # {{lead C4 E4 G4 > Am}}: the voicing each voice reaches by the nearest way, low to high
        at = args.index(">")
        return note_list(t.lead([t.note(x) for x in args[:at]], args[at + 1]))
    if cmd == "pivots":
        a1, a2 = " ".join(args[:2]), " ".join(args[2:4])
        return listing(t.chord_symbol(sym) for sym, _, _ in t.pivots(a1, a2))
    if cmd == "related":
        return listing(key_words(k) for k in t.closely_related(a))
    if cmd == "parent":
        tonic, mode = args[0], " ".join(args[1:])
        return f"{t.mode_parent(tonic, mode).name()} major"
    if cmd == "charnote":
        tonic, mode = args[0], " ".join(args[1:])
        base, marks = t.characteristic(tonic, mode)
        return listing(f"{x.name()}, the {ORDINALS[d]} {how}" for d, x, how in marks)
    if cmd == "charbase":
        base, _ = t.characteristic(args[0], " ".join(args[1:]))
        return "natural minor" if base == "minor" else "major"
    if cmd == "fifths":
        n = t.fifths(a)
        return f"{abs(n)} {'sharp' if n > 0 else 'flat'}{'s' if abs(n) != 1 else ''}" if n else "none"
    if cmd == "songbass":
        # {{songbass ID SEC LO HI}}: the lowest note of each bar, LO to HI
        return ", ".join(x.name() for _, _, x in bar_basses(song(args[0]), args[1], int(args[2]), int(args[3])))
    if cmd == "circlekeys":
        # {{circlekeys C 4}}: four keys clockwise round the circle of fifths from C (a negative count goes anticlockwise)
        n, cur, out = int(args[1]), t.note(args[0]), []
        for _ in range(abs(n)):
            out.append(cur.name())
            cur = t.above(cur, 4, 7) if n > 0 else t.above(cur, 3, 5)
        return listing(out)
    if cmd == "keyscale":
        # {{keyscale C major A7}}: the key's notes from the chord's root, with the chord's own notes in place
        return note_list(key_chord_scale(" ".join(args[:-1]), args[-1]))
    if cmd == "syms":
        # {{syms D A/C# Bm}}: chord symbols as printed, in a list
        return listing(t.chord_symbol(x) for x in args)
    if cmd == "basses":
        # {{basses D A/C# Bm}}: each chord's lowest note, a slash chord's bass or else its root
        return ", ".join((t.chord_bass(x) or t.chord(x)[0]).name() for x in args)
    if cmd == "walkbar":
        # {{walkbar SOUND N}}: the notes of bar N (from 1) of a walk sound's bass line
        syms, bars = walk_of(unit_sound(ctx, args[0]))
        return listing(n.name() for n, _ in bars[int(args[1]) - 1])
    if cmd == "onbeats":
        # {{onbeats G bebop}}: running down the scale from its tonic in eighth notes, the notes that fall on the beats
        return listing(n.name() for n in down_beats(" ".join(args)))
    if cmd == "linebar":
        # {{linebar SOUND N}}: the notes of bar N (from 1) of a line sound
        make = unit_sound(ctx, args[0])
        return listing(n.name() for n, _, _, bar, _ in t.line_events(make["notes"]) if bar == int(args[1]) - 1)
    if cmd == "songlink":
        s = song(args[0])
        return f"[open *{s['title']}* in LoopStar]({SONG_LINK.format(args[0])})"
    if cmd == "songkey":
        s = song(args[0])
        key = s["key"][:-1] if s["key"].endswith("m") and len(s["key"]) > 1 else s["key"]
        return f"{t.note(key).name()} {s.get('mode', 'major')}"
    if cmd == "songmeter":
        return song(args[0])["meter"]
    if cmd == "songtempo":
        return str(song(args[0])["tempoBPM"])
    if cmd == "songchords":
        # The chords of a section, in order, each with its length in bars.
        s = song(args[0])
        beats = t.meter_beats(s["meter"])
        parts = []
        if all(abs(length - beats) < 1e-9 for _, length, _ in t.song_chords(s, args[1])):
            return listing(t.chord_symbol(symbol) for _, _, symbol in t.song_chords(s, args[1]))
        for _, length, symbol in t.song_chords(s, args[1]):
            bars = t.fmt_number(length / beats)
            parts.append(f"{t.chord_symbol(symbol)} ({bars} bar{'s' if bars != '1' else ''})")
        return ", ".join(parts)
    raise KeyError(cmd)


BLOCKS = {"durations", "keyboard", "box", "boxes", "tab", "tabnotes", "tabscale", "staff", "rhythm", "songrhythm", "chart",
          "diatonic", "diatonic7", "intervals", "worked-scale", "worked-chord", "fretboard", "listen", "songtab",
          "songstaff", "form", "voicelead", "pivottable", "circle", "modes", "songinversions", "arptab", "arpstaff",
          "inversions", "numerals", "functions", "shells", "walktable", "walktab", "linetable", "chordscales",
          "linerhythm"}


def block_template(cmd, args, ctx, before):
    args, opts = parse_opts(args)
    fig = None
    if cmd == "durations":
        rows = ["| Note | Beats in 4/4 | Counted |", "|---|---|---|"]
        for code in ("w", "h.", "h", "q.", "q", "e"):
            beats = t.DURATIONS[code]
            slots = int(beats / 0.5)
            counts = [x for i in range(4) for x in (str(i + 1), "+")][:slots]
            rows.append(f"| {t.DURATION_WORDS[code]} | {t.fmt_number(beats)} | {' '.join(counts)} |")
        return "\n".join(rows)
    if cmd == "keyboard":
        start = int(opts.get("start", 4))
        octaves = int(opts["octaves"]) if "octaves" in opts else None
        out = p.block(p.keyboard(args, octaves=octaves, start=start))
        fig = {"kind": "keyboard", "marks": args, "start": start}
    elif cmd == "box":
        sym, _, shape = args[0].partition("=")          # {{box D/A=xxx232}}: a shape of its own, checked the same way
        out = p.block(p.chord_box(sym, shape or None))
        fig = {"kind": "chord-box", "chord": sym, "shape": shape or t.SHAPES[sym]}
    elif cmd == "boxes":
        # Side by side, `per` to a row (default 2, so a row stays about 50 columns wide). The fret labels are
        # taken off every box and written once, after the last box of each row.
        label = re.compile(r"\s+(fret \d+|strings|sounds)$")
        rows = []
        per = int(opts.get("per", 2))
        pairs = [(a.partition("=")[0], a.partition("=")[2] or None) for a in args]
        width = max(len(label.sub("", line)) for a, sh in pairs for line in p.chord_box(a, sh).split("\n")) + 4
        for start in range(0, len(pairs), per):
            group = pairs[start:start + per]
            windows = [p.box_window(sh or t.SHAPES[a]) for a, sh in group]
            if len({lo for lo, _ in windows}) > 1:
                # Boxes on different frets cannot share one column of fret labels: one to a line, each its own
                for a, sh in group:
                    if rows:
                        rows.append("")
                    rows.extend(p.chord_box(a, sh).split("\n"))
                continue
            span = max(hi for _, hi in windows) - windows[0][0] + 1
            boxes = [p.chord_box(a, sh, span).split("\n") for a, sh in group]
            height = max(len(b) for b in boxes)
            boxes = [b + [""] * (height - len(b)) for b in boxes]
            bare = [[label.sub("", line) for line in b] for b in boxes]
            widths = [width] * len(bare)
            if rows:
                rows.append("")
            for i in range(height):
                m = label.search(boxes[0][i])
                row = "".join(b[i].ljust(widths[k]) for k, b in enumerate(bare))
                rows.append((row.rstrip().ljust(sum(widths) - 4) + "   " + m.group(1)) if m else row.rstrip())
        out = p.block("\n".join(rows))
        fig = {"kind": "chord-boxes", "chords": [a for a, _ in pairs], "shapes": [sh or t.SHAPES[a] for a, sh in pairs]}
    elif cmd == "tab":
        out = p.block(p.tab(args))
        fig = {"kind": "tab", "events": args}
    elif cmd == "tabnotes":
        out = p.block(p.tab_notes(args, bars=int(opts["bars"]) if "bars" in opts else None))
        fig = {"kind": "tab", "notes": args}
    elif cmd == "tabscale":
        key = " ".join(args[:2])
        octave = int(opts.get("octave", 3))
        notes = t.scale(key, octave=True)
        start = t.Note(notes[0].letter, notes[0].acc, octave)
        midi, run = start.midi, [start]
        for n, step in zip(notes[1:], t.scale_steps(key)):
            midi += step
            run.append(t.Note(n.letter, n.acc, (midi - t.LETTER_PC[n.letter] - n.acc) // 12 - 1))
        out = p.block(p.tab_notes(run, bars=int(opts["bars"]) if "bars" in opts else None))
        fig = {"kind": "tab", "scale": key, "octave": octave}
    elif cmd == "staff":
        out = p.block(p.staff(args))
        fig = {"kind": "staff", "notes": args}
    elif cmd == "form":
        # A Song Book song's form, part by part as it plays: its label, its length in bars, its chords. Then the total.
        sb = song(args[0])
        beats = t.meter_beats(sb["meter"])
        rows = ["| Part | Bars | Chords |", "|---|---|---|"]
        total = 0
        for part in sb["form"]:
            chords = t.song_chords(sb, part["section"])
            bars = round(sum(length for _, length, _ in chords) / beats)
            total += bars
            rows.append(f"| {part['label']} | {bars} | {', '.join(t.chord_symbol(c) for _, _, c in chords)} |")
        seconds = total * beats * 60 / (sb["tempoBPM"] * t.pulse_quarters(sb["meter"]))
        rows.append(f"| **Whole song** | **{total}** | about {round(seconds)} seconds at {sb['tempoBPM']} beats a minute |")
        out = "\n".join(rows)
        fig = {"kind": "form", "song": args[0]}
    elif cmd in ("songtab", "songstaff"):
        # A cut of a Song Book melody, bars LO to HI (a bar counted from the section's start), as tab or on the staff.
        sb, section, lo, hi = song(args[0]), args[1], float(args[2]), float(args[3])
        beats = t.meter_beats(sb["meter"])
        octave = int(opts.get("octave", 4 if cmd == "songstaff" else 3))     # guitar sounds an octave below its staff
        notes = [(b0, n) for b0, _, n in t.song_events(sb, section, octave)
                 if lo * beats <= b0 < hi * beats]
        names = [f"{n.name(ascii=True)}{n.octave}" for _, n in notes]
        if cmd == "songstaff":
            out = p.block(p.staff(names))
            fig = {"kind": "staff", "song": args[0], "section": section, "bars": [lo, hi], "notes": names}
        else:
            events, bar = [], None
            for b0, n in notes:
                if bar is not None and int(b0 // beats) != bar:
                    events.append("|")
                bar = int(b0 // beats)
                s0, f0 = t.first_position(n)
                events.append(f"{s0}:{f0}")
            out = p.block(p.tab(events, per_line=int(opts.get("per", 16))))   # per=N columns to a row
            fig = {"kind": "tab", "song": args[0], "section": section, "bars": [lo, hi], "events": events}
    elif cmd == "voicelead":
        # {{voicelead C4 E4 G4 : C Am F G7 C}}: each chord reached by the nearest way from the one before
        at = args.index(":")
        voices = [t.note(x) for x in args[:at]]
        symbols = args[at + 1:]
        if {x.pc for x in voices} != {x.pc for x in t.chord(symbols[0])}:
            raise ValueError(f"voicelead: {args[:at]} is not {symbols[0]}")
        rows = ["| Chord | Notes, low to high | What moves |", "|---|---|---|"]
        rows.append(f"| {t.chord_symbol(symbols[0])} | {note_list(voices)} | the start |")
        for sym in symbols[1:]:
            nxt = t.lead(voices, sym)
            moves, stays = [], []
            for x, y in zip(voices, nxt):
                if x.midi == y.midi:
                    stays.append(x.name())
                else:
                    step = y.midi - x.midi
                    moves.append(f"{x.name()} {'up' if step > 0 else 'down'} to {y.name()}")
            said = []
            if stays:
                said.append(f"{listing(stays)} {'stays' if len(stays) == 1 else 'stay'}")
            said += moves
            rows.append(f"| {t.chord_symbol(sym)} | {note_list(nxt)} | {'; '.join(said)} ({t.motion(voices, nxt)} half "
                        f"step{'s' if t.motion(voices, nxt) != 1 else ''} in all) |")
            voices = nxt
        out = "\n".join(rows)
        fig = {"kind": "voice-leading", "start": args[:at], "chords": symbols}
    elif cmd == "pivottable":
        a1, a2 = " ".join(args[:2]), " ".join(args[2:4])
        rows = [f"| Chord | In {key_words(a1)} | In {key_words(a2)} |", "|---|---|---|"]
        for sym, n1, n2 in t.pivots(a1, a2):
            rows.append(f"| {t.chord_symbol(sym)} | {n1} | {n2} |")
        out = "\n".join(rows)
    elif cmd == "circle":
        keys = ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]
        rows = ["| Major key | Sharps or flats | Relative minor | Its V | Its IV |", "|---|---|---|---|---|"]
        for k in keys:
            rows.append(f"| {t.note(k).name()} | {signature_words(k + ' major')} | {t.relative_minor(k).name()} minor | "
                        f"{t.chord_symbol(t.roman(k + ' major', 'V'))} | {t.chord_symbol(t.roman(k + ' major', 'IV'))} |")
        out = "\n".join(rows)
    elif cmd == "modes":
        # {{modes C}}: the seven modes on one note, brightest first; {{modes C major relative}}: on each degree of C major
        rows = ["| Mode | Notes | Third | Sets it apart from the plain scale |", "|---|---|---|---|"]
        if "relative" in args:
            key = " ".join(args[:2])
            pairs = [(t.degree(key, i + 1).name(ascii=True), m) for i, m in enumerate(t.MODES)]
        else:
            pairs = [(args[0], m) for m in t.BRIGHTNESS]
        for tonic, m in pairs:
            base, marks = t.characteristic(tonic, m)
            apart = listing(f"{x.name()} ({ORDINALS[d]} {how})" for d, x, how in marks) or "nothing: it is the plain scale"
            rows.append(f"| {t.note(tonic).name()} {mode_name(m)} | {note_list(t.scale(f'{tonic} {m}'))} | "
                        f"{'major' if base == 'major' else 'minor'} | {apart} |")
        out = "\n".join(rows)
        fig = {"kind": "mode-table", "args": args}
    elif cmd == "songinversions":
        sb = song(args[0])
        lo, hi = (int(args[2]), int(args[3])) if len(args) > 3 else (0, 64)
        rows = ["| Bar | Chord | Lowest note | Position | Written |", "|---|---|---|---|---|"]
        for bar, sym, low in bar_basses(sb, args[1], lo, hi):
            pos = t.position(sym, low) or "a bass outside the chord"
            root = t.chord(sym)[0]
            written = t.chord_symbol(sym) if low.pc == root.pc else f"{t.chord_symbol(sym)}/{low.name()}"
            rows.append(f"| {bar} | {t.chord_symbol(sym)} | {low.name()} | {pos} | {written} |")
        out = "\n".join(rows)
        fig = {"kind": "inversions", "song": args[0], "section": args[1]}
    elif cmd == "inversions":
        # {{inversions C}}: a chord in each position, its bass and its notes
        tones = t.chord(args[0])
        rows = ["| Position | Lowest note | Notes, low to high | Written |", "|---|---|---|---|"]
        for i in range(len(tones)):
            inv = t.inversion(args[0], i)
            written = t.chord_symbol(args[0]) + (f"/{inv[0].name()}" if i else "")
            rows.append(f"| {t.POSITION_WORDS[i]} | {inv[0].name()} | {note_list(inv)} | {written} |")
        out = "\n".join(rows)
    elif cmd == "functions":
        # {{functions C major}}: each chord of the key and the job it does
        key = " ".join(args[:2])
        rows = ["| Numeral | Chord | Notes | Its job |", "|---|---|---|---|"]
        for i, (numeral, sym) in enumerate(t.diatonic(key)):
            rows.append(f"| {numeral} | {t.chord_symbol(sym)} | {note_list(t.chord(sym))} | {JOBS[i + 1]} |")
        out = "\n".join(rows)
    elif cmd == "shells":
        # {{shells Dm7 G7 Cmaj7}}: each seventh chord's third and seventh, and how they move to the next
        rows = ["| Chord | Third | Seventh | Moving on |", "|---|---|---|---|"]
        prev = None
        for sym in args:
            tones = t.chord(sym)
            third, seventh = tones[1], tones[3]
            said = "the start"
            if prev:
                bits = []
                for x in prev:
                    near = min((third, seventh), key=lambda y: min((y.pc - x.pc) % 12, (x.pc - y.pc) % 12))
                    step = min((near.pc - x.pc) % 12, (x.pc - near.pc) % 12)
                    bits.append(f"{x.name()} stays" if step == 0 else f"{x.name()} to {near.name()}, a half step"
                                if step == 1 else f"{x.name()} to {near.name()}, {step} half steps")
                said = "; ".join(bits)
            rows.append(f"| {t.chord_symbol(sym)} | {third.name()} | {seventh.name()} | {said} |")
            prev = (third, seventh)
        out = "\n".join(rows)
    elif cmd == "walktable":
        # {{walktable SOUND}}: a walk sound's bass line bar by bar, each note with what it is doing;
        # bar=N numbers the first row N (a later section of a tune)
        make = unit_sound(ctx, args[0])
        syms, bars = walk_of(make)
        each = 4 // len(bars[0])
        rows = ["| Bar | Chord | " + " | ".join(f"Beat {1 + k * each}" for k in range(len(bars[0]))) + " |",
                "|---|---|" + "---|" * len(bars[0])]
        prev = None
        for i, (sym, bar) in enumerate(zip(syms, bars)):
            nroot = t.chord(syms[i + 1] if i + 1 < len(syms) else (make.get("then") or syms[0]))[0]
            cells = []
            for n, role in bar:
                way = "" if prev is None else ", same" if n.midi == prev else ", up" if n.midi > prev else ", down"
                cells.append(f"{n.name()}, {bass_role_words(n, role, nroot)}{way}")
                prev = n.midi
            first = int(opts["bar"]) - 1 if "bar" in opts else make.get("bars", [0])[0] if "song" in make else 0
            rows.append(f"| {first + i + 1} | {t.chord_symbol(sym)} | " + " | ".join(cells) + " |")
        out = "\n".join(rows)
    elif cmd == "walktab":
        # {{walktab SOUND}}: the same line as guitar tab on the four low strings, an octave above the bass,
        # four bars to a row
        make = unit_sound(ctx, args[0])
        syms, bars = walk_of(make)
        lo, hi = (int(opts["from"]) - 1, int(opts["to"])) if "from" in opts else (0, len(bars))
        rows, flat = [], []
        for k in range(lo, hi, 4):
            run = [t.Note(n.letter, n.acc, n.octave + 1) for bar in bars[k:min(k + 4, hi)] for n, _ in bar]
            flat += [f"{n.name(ascii=True)}{n.octave}" for n in run]
            per_bar = len(bars[0])
            rows.append(p.tab_notes(run, bars=per_bar, per_line=len(run) + len(run) // per_bar))
        out = p.block("\n\n".join(rows))
        fig = {"kind": "tab", "notes": flat}
    elif cmd == "linetable":
        # {{linetable SOUND}}: a line sound's notes bar by bar, each named against its chord; beats 1 and 3 in bold
        make = unit_sound(ctx, args[0])
        syms = make["symbols"]
        by_bar = {}
        events = t.line_events(make["notes"])
        for i, (n, start, length, bar, beat) in enumerate(events):
            kind, name = t.note_role(n, syms[bar])
            if opts.get("approach") and kind != "chord tone":
                # approach=1: a note off the chord is named by the chord tone it leads to, the first of the next two
                # notes that is a chord tone of its own bar, if that is a step or less away
                for m, _, _, mbar, _ in events[i + 1:i + 3]:
                    if t.note_role(m, syms[mbar])[0] == "chord tone":
                        gap = m.midi - n.midi
                        if 0 < abs(gap) <= 2:
                            name = f"{'half step' if abs(gap) == 1 else 'step'} {'below' if gap > 0 else 'above'} {m.name()}"
                        break
            if opts.get("early") and start + length > (bar + 1) * 4 + 1e-9 and bar + 1 < len(syms):
                # early=1: a note held over the bar line belongs to the next chord, an anticipation
                name = f"{t.note_role(n, syms[bar + 1])[1]} of {t.chord_symbol(syms[bar + 1])}, early"
            label = f"{n.name()} {name}"
            by_bar.setdefault(bar, []).append(f"**{label}**" if beat in (0, 2) else label)
        rows = ["| Bar | Chord | Notes, and what each is |", "|---|---|---|"]
        first = int(opts.get("bar", 1))       # bar=N numbers the first row N, for a line over a later part of a tune
        for i, sym in enumerate(syms):
            rows.append(f"| {first + i} | {t.chord_symbol(sym)} | {' · '.join(by_bar.get(i, ['rest']))} |")
        out = "\n".join(rows)
    elif cmd == "numerals":
        # {{numerals C major I V7/V V7 I}}: each numeral, its chord and its notes
        key, nums = " ".join(args[:2]), args[2:]
        rows = ["| Numeral | Chord | Notes |", "|---|---|---|"]
        for n in nums:
            sym = t.roman(key, n)
            rows.append(f"| {n} | {t.chord_symbol(sym)} | {note_list(t.chord(sym))} |")
        out = "\n".join(rows)
    elif cmd in ("arptab", "arpstaff"):
        # On guitar the arpeggio starts on the lowest root first position has: E2 up to B2, else C3 or D3.
        low_root = t.chord(args[0])[0].pc >= 4
        octave = int(opts.get("octave", (2 if low_root else 3) if cmd == "arptab" else 4))
        notes = t.arpeggio(args[0], octave, int(opts.get("octaves", 1)))
        names = [f"{x.name(ascii=True)}{x.octave}" for x in notes]
        if cmd == "arpstaff":
            out = p.block(p.staff(names))
            fig = {"kind": "staff", "arpeggio": args[0], "notes": names}
        else:
            out = p.block(p.tab_notes(notes))
            fig = {"kind": "tab", "arpeggio": args[0], "notes": names}
    elif cmd == "rhythm":
        meter, rest = args[0], " ".join(args[1:])
        out = p.block(p.rhythm(meter, rest, label=opts.get("label", "Play")))
        fig = {"kind": "count-grid", "meter": meter, "rhythm": rest}
    elif cmd == "songrhythm":
        s = song(args[0])
        lo, hi = int(args[2]), int(args[3])
        if opts.get("tie"):
            # tie=1: a note held over the bar line is drawn on into the next bar
            beats = t.meter_beats(s["meter"])
            text = tied_rhythm_text([(b, d, n.name(ascii=True)) for b, d, n in t.song_events(s, args[1])],
                                    lo, hi, beats)
        else:
            text = song_rhythm_text(s, args[1], lo, hi)
        out = p.block(p.rhythm(s["meter"], text, label=opts.get("label", "Tune")))
        fig = {"kind": "count-grid", "song": args[0], "section": args[1], "bars": [lo, hi]}
    elif cmd == "linerhythm":
        # {{linerhythm SOUND}}: a line sound's rhythm as a count grid, each note named, ties drawn over bar lines
        make = unit_sound(ctx, args[0])
        events = [(start, length, n.name(ascii=True)) for n, start, length, _, _ in t.line_events(make["notes"])]
        text = tied_rhythm_text(events, 0, len(make["symbols"]), 4)
        out = p.block(p.rhythm("4/4", text, label=opts.get("label", "Line")))
        fig = {"kind": "count-grid", "sound": args[0]}
    elif cmd == "chart":
        key, numerals = " ".join(args[:2]), args[2:]
        out = p.chart(key, numerals, per_line=int(opts.get("per", 4)))
        fig = {"kind": "chart", "key": key, "numerals": numerals}
    elif cmd == "diatonic":
        out = p.diatonic_table(" ".join(args))
    elif cmd == "chordscales":
        # {{chordscales C major}}: each seventh chord of the key, its chord scale and the scale's avoid notes
        key = " ".join(args)
        rows = ["| Chord | Chord scale | Notes | Avoid |", "|---|---|---|---|"]
        for numeral, sym in t.diatonic(key, True):
            mode, sc = chord_scale_in(key, sym)
            av = avoid_notes(sc, sym)
            rows.append(f"| {t.chord_symbol(sym)} | {t.parse_chord(sym)[0].name()} {mode_name(mode)} | {note_list(sc)} | "
                        f"{listing(n.name() for n in av) if av else 'none'} |")
        out = "\n".join(rows)
    elif cmd == "diatonic7":
        out = p.diatonic_table(" ".join(args), sevenths=True)
    elif cmd == "intervals":
        out = p.interval_table(args[0] if args else "C")
    elif cmd == "worked-scale":
        out = p.scale_steps_worked(" ".join(args))
    elif cmd == "worked-chord":
        out = p.chord_steps_worked(args[0])
    elif cmd == "fretboard":
        frets = int(opts.get("frets", 12))
        out = p.block(fretboard([int(a) for a in args], frets))
        fig = {"kind": "fretboard", "strings": [int(a) for a in args], "frets": frets}
    elif cmd == "listen":
        spec = next((s for s in ctx.unit.get("sounds", []) if s["id"] == args[0]), None)
        if spec is None:
            raise KeyError(f"no sound {args[0]}")
        ctx.sounds_placed[args[0]] = last_sentence(before)
        out = f"*Listen: {spec['caption']}*"
    else:
        raise KeyError(cmd)
    if fig:
        fig["id"] = f"{ctx.unit['id'].split('-')[0]}-fig{len(ctx.figures) + 1}"
        fig["text"] = out
        ctx.figures.append(fig)
    return out


def fretboard(strings, frets=12):
    """Note names along the given strings, fret 0 (open) to `frets`, sharps for the black keys."""
    head = "fret  " + "".join(str(f).ljust(4) for f in range(frets + 1))
    lines = [head.rstrip()]
    for s in strings:
        row = f"{p.STRING_NAMES[6 - s]} ({s})"
        row = row.ljust(6) + "".join(t.fret_note(s, f).name(ascii=True).ljust(4) for f in range(frets + 1))
        lines.append(row.rstrip())
    marks = "      " + "".join(("^" if f in (3, 5, 7, 9, 12) else " ").ljust(4) for f in range(frets + 1))
    lines.append(marks.rstrip() + "   (dots on the neck)")
    return "\n".join(lines)


def split_length(d):
    """A length in beats as count-grid lengths, longest first: 2.5 → h e."""
    out = []
    for code, v in sorted(t.DURATIONS.items(), key=lambda kv: -kv[1]):
        while d >= v - 1e-9:
            out.append(code)
            d -= v
    if d > 1e-9:
        raise ValueError(f"{d} beats will not split into note lengths")
    return out


def tied_rhythm_text(events, lo, hi, beats):
    """Count-grid tokens for events (start, length, label), bars lo to hi: a note held over a bar line goes on in the
    next bar as '-', a tie; a length the grid has no single sign for is written as tied pieces."""
    bars = []
    for bar in range(lo, hi):
        start, end = bar * beats, (bar + 1) * beats
        tokens, pos = [], start
        for b, d, label in events:
            if b + d <= start + 1e-9 or b >= end - 1e-9:
                continue
            if b < start:                         # held over from the bar before
                b, d, label = start, d - (start - b), "-"
            if b > pos + 1e-9:
                tokens += [f"{c}:r" for c in split_length(b - pos)]
            pieces = split_length(min(d, end - b))
            tokens += [f"{c}:{label if k == 0 else '-'}" for k, c in enumerate(pieces)]
            pos = b + min(d, end - b)
        if pos < end - 1e-9:
            tokens += [f"{c}:r" for c in split_length(end - pos)]
        bars.append(" ".join(tokens))
    return " | ".join(bars)


def song_rhythm_text(s, section, lo, hi):
    """A Song Book tune as count-grid tokens, bars lo to hi, rests filled in."""
    beats = t.meter_beats(s["meter"])
    by_length = {v: k for k, v in t.DURATIONS.items()}
    events = [(b, d, n) for b, d, n in t.song_events(s, section) if lo * beats <= b < hi * beats]
    bars = []
    for bar in range(lo, hi):
        start, end = bar * beats, (bar + 1) * beats
        tokens, pos = [], start
        for b, d, n in events:
            if not start <= b < end:
                continue
            if b > pos:
                tokens.append(f"{by_length[b - pos]}:r")
            d = min(d, end - b)
            tokens.append(f"{by_length[d]}:{n.name(ascii=True)}")
            pos = b + d
        if pos < end:
            tokens.append(f"{by_length[end - pos]}:r")
        bars.append(" ".join(tokens))
    return " | ".join(bars)


SENTENCE = re.compile(r"(?<=[.!?:])\s+")


def plain(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[*_`#>]", "", text).strip()


def last_sentence(paragraph):
    parts = [s for s in SENTENCE.split(plain(paragraph)) if s.strip()]
    return parts[-1] if parts else ""


def expand(text, ctx, before=""):
    """One paragraph: a block template alone, or prose with inline templates."""
    stripped = text.strip()
    m = TEMPLATE.fullmatch(stripped)
    if m:
        words = m.group(1).split()
        if words[0] in BLOCKS:
            return block_template(words[0], words[1:], ctx, before)

    def one(match):
        words = match.group(1).split()
        if words[0] in BLOCKS:
            raise ValueError(f"block template inside a paragraph: {match.group(0)}")
        return inline(words[0], words[1:], ctx)
    return TEMPLATE.sub(one, text)


def paragraphs(items, ctx, out, before=""):
    """Expand a list of paragraphs into `out`; returns the last one written (for a following {{listen}})."""
    for item in items:
        rendered = expand(item, ctx, before)
        out.append(rendered)
        before = rendered
    return before


# ── the chapter ──────────────────────────────────────────────────────────────

LETTERS = "abcd"


def arranged(question):
    """The options in a fixed order that depends only on the question id, so a rebuild never moves them."""
    opts = list(question["options"])
    salt = int(hashlib.sha256(question["id"].encode()).hexdigest(), 16)
    out = []
    while opts:
        out.append(opts.pop(salt % len(opts)))
        salt //= 7
    return out


def chapter(course, unit, ctx, questions):
    out = [f"<!-- Made from learning/courses/{course['id']}/course.json by tools/build_music.py. Do not edit. -->",
           f"# Unit {unit['order']} · {unit['title']}"]
    last = paragraphs(unit["problem"], ctx, out)
    out.append("**When you finish this unit, you can:**\n" + "\n".join(f"- {expand(c, ctx)}" for c in unit["canDo"]))
    out.append("## The idea")
    last = paragraphs(unit["idea"], ctx, out, last)
    out.append("## Worked example")
    last = paragraphs(unit["worked"], ctx, out, last)
    out.append("## Your turn")
    last = paragraphs(unit["yourTurn"]["lead"], ctx, out, last)
    out.append("\n".join(f"{i + 1}. {expand(q['q'], ctx)}" for i, q in enumerate(unit["yourTurn"]["problems"])))
    out.append("## Play it")
    last = paragraphs(unit["playIt"].get("lead", []), ctx, out, last)
    for instrument, title in (("guitar", "On guitar"), ("piano", "On piano")):
        part = unit["playIt"][instrument]
        out.append(f"### {title}")
        tempo = part["tempo"]
        line = [f"**Play:** {expand(part['what'], ctx)}", f"**Key:** {expand(part['key'], ctx)}",
                f"**Tempo:** {tempo[0]} beats a minute" + (f", then {tempo[1]}" if len(tempo) > 1 and tempo[1] != tempo[0] else "")]
        out.append(" · ".join(line))
        last = paragraphs(part["steps"], ctx, out, last)
        out.append(f"**What right sounds like:** {expand(part['right'], ctx)}")
    out.append("## Today")
    last = paragraphs(unit["today"], ctx, out, last)
    out.append("## Read around this")
    for ra in unit["readAround"]:
        out.append(f"*Play Through Time*, chapter {ra['chapter']}: *{ra['title']}*. “{ra['quote']}”")
        last = paragraphs(ra["text"], ctx, out, last)
    out.append("## Check yourself")
    lines = []
    for i, q in enumerate(questions):
        opts = "  \n".join(f"   {LETTERS[k]}) {o}" for k, o in enumerate(q["_order"]))
        lines.append(f"{i + 1}. {q['question']}  \n{opts}")
    out.append("\n\n".join(lines))
    out.append("## Your week")
    out.append("Five to ten minutes a day. A missed day is simply skipped: pick up at the next card.")
    out.append("\n".join(f"- **Day {d['day']}.** New: {expand(d['new'], ctx)} Review: {expand(d['review'], ctx)} "
                         f"Do: {expand(d['do'], ctx)}" for d in unit["days"]))
    out.append("## Answers")
    out.append("**Your turn**")
    out.append("\n".join(f"{i + 1}. {expand(q['a'], ctx)}" for i, q in enumerate(unit["yourTurn"]["problems"])))
    out.append("**Check yourself**")
    out.append("\n".join(f"{i + 1}. {LETTERS[q['_order'].index(q['correctAnswer'])]}) {q['correctAnswer']}. "
                         f"{q['explanation']}" for i, q in enumerate(questions)))
    return "\n\n".join(out) + "\n"


# ── the quiz set ─────────────────────────────────────────────────────────────

def distinct(key, candidates, n=3):
    out = []
    for c in candidates:
        if c != key and c not in out:
            out.append(c)
        if len(out) == n:
            break
    if len(out) < n:
        raise ValueError(f"not enough distinct wrong answers for {key!r}: {candidates}")
    return out


def generated(q):
    """A procedure question computed by theory.py: the question, its key, three wrong answers and the why."""
    gen, a = q["gen"], q["args"]
    if gen == "degree":
        key, n = a["key"], a["n"]
        right = t.degree(key, n)
        plainn = t.Note(right.letter, 0)
        wrong = [plainn.name() if right.acc else t.Note(right.letter, 1).name(),
                 t.Note(t.letter_up(right.letter, 1), 0).name(), t.Note(t.letter_up(right.letter, -1), 0).name(),
                 t.Note(right.letter, -1 if right.acc >= 0 else 1).name()]
        return (f"What is note {n} of the {t.note(key.split()[0]).name()} {' '.join(key.split()[1:])} scale?",
                right.name(), distinct(right.name(), wrong),
                f"{t.note(key.split()[0]).name()} {' '.join(key.split()[1:])} is {note_list(t.scale(key))}; note {n} is {right.name()}.")
    if gen == "signature":
        key = a["key"]
        right = signature_words(key)
        tonic = t.note(key.split()[0])
        neighbours = [f"{t.above(tonic, 4, 7).name(ascii=True)} {key.split()[1]}",
                      f"{t.above(tonic, 3, 5).name(ascii=True)} {key.split()[1]}",
                      f"{t.above(tonic, 1, 2).name(ascii=True)} {key.split()[1]}",
                      f"{t.above(tonic, 5, 9).name(ascii=True)} {key.split()[1]}"]
        wrong = []
        for k in neighbours:
            try:
                wrong.append(signature_words(k))
            except ValueError:
                pass
        return (f"How many sharps or flats does the {tonic.name()} {key.split()[1]} scale have?",
                right, distinct(right, wrong),
                f"{tonic.name()} {key.split()[1]} is {note_list(t.scale(key))}: {right}.")
    if gen == "size":
        lo, hi = a["from"], a["to"]
        right = t.semitones(lo, hi)
        wrong = [str(x) for x in (right + 1, right - 1, right + 2, right - 2) if x >= 0]
        return (f"How many half steps is it from {t.note(lo).name()} up to {t.note(hi).name()}?", str(right),
                distinct(str(right), wrong),
                f"Count the keys from {t.note(lo).name()} up to {t.note(hi).name()}: {right} half steps, a "
                f"{t.interval_name(lo, hi)}.")
    if gen == "iname":
        lo, hi = a["from"], a["to"]
        right = t.interval_name(lo, hi)
        size = t.semitones(lo, hi)
        wrong = [t.SIZE_NAMES.get(size + 1), t.SIZE_NAMES.get(size - 1), t.SIZE_NAMES.get(size + 2),
                 t.SIZE_NAMES.get(size - 2)]
        wrong = [w for w in wrong if w and w != "tritone"]
        return (f"What is the interval from {t.note(lo).name()} up to {t.note(hi).name()}?", right,
                distinct(right, wrong), f"{t.note(lo).name()} up to {t.note(hi).name()} is {size} half steps: a {right}.")
    if gen == "chord":
        sym = a["chord"]
        right = note_list(t.chord(sym))
        root, quality = t.parse_chord(sym)
        r = t.Note(root.letter, root.acc)
        flip = {"": "m", "m": "", "7": "maj7", "maj7": "7", "m7": "7", "dim": "m", "dim7": "m7b5", "m7b5": "dim7",
                "aug": "", "aug7": "7", "augmaj7": "maj7", "mmaj7": "m7", "6": "m6", "m6": "6", "sus2": "sus4",
                "sus4": "sus2", "7sus4": "7", "add9": "9", "9": "maj9", "maj9": "9", "m9": "9", "7b9": "9",
                "11": "9", "m11": "m9", "13": "9"}[quality]
        flipped = note_list(t.chord(r.name(ascii=True) + flip))
        third_wrong = note_list([r, t.Note(t.letter_up(r.letter, 2), 0), t.above(r, 4, 7)][:3])
        neighbour = note_list(t.chord(t.above(r, 1, 2).name(ascii=True) + quality))
        letters_wrong = note_list([r, t.above(r, 1, 2), t.above(r, 2, 4 if quality in ("", "7", "maj7") else 3)])
        return (f"Which notes make {t.chord_name(sym)} ({t.chord_symbol(sym)})?", right,
                distinct(right, [flipped, third_wrong, neighbour, letters_wrong]),
                f"Build it from the root: " + ", ".join(
                    f"{n.name()}" for n in t.chord(sym)) + f". {t.chord_name(sym).capitalize()} is {right}.")
    if gen == "roman":
        key, numeral = a["key"], a["numeral"]
        right = t.chord_symbol(t.roman(key, numeral))
        others = [t.chord_symbol(s) for _, s in t.diatonic(key)]
        nums = [n for n, _ in t.diatonic(key)]
        idx = t.NUMERALS.index(re.sub(r"[^IVX]", "", numeral.upper()))
        order = [others[(idx + d) % 7] for d in (1, -1, 2, 3, -2)]
        return (f"In {t.note(key.split()[0]).name()} {key.split()[1]}, which chord is {numeral}?", right,
                distinct(right, order),
                f"Note {idx + 1} of {t.note(key.split()[0]).name()} {key.split()[1]} is "
                f"{t.degree(key, idx + 1).name()}, and the chord built on it is {right}.")
    if gen == "secs":
        bpm = a["bpm"]
        right = f"{t.fmt_number(t.seconds_per_beat(bpm))} seconds"
        wrong = [f"{t.fmt_number(x)} seconds" for x in (bpm / 60, 2 * 60 / bpm, 60 / bpm / 2, 1.0, 0.25)]
        return (f"At {bpm} beats a minute, how long does one beat last?", right, distinct(right, wrong),
                f"A minute is 60 seconds, so one beat lasts 60 ÷ {bpm} = {right}.")
    if gen == "beats":
        meter, bars = a["meter"], a["bars"]
        per = t.meter_beats(meter)
        unit_word = "eighth notes" if meter.endswith("/8") else "beats"
        count = int(meter.split("/")[0]) if meter.endswith("/8") else per
        right = str(int(count * bars))
        wrong = [str(int(x)) for x in (count * bars + count, count * (bars - 1), bars * 3 if count != 3 else bars * 4,
                                       count + bars, bars * 2)]
        return (f"How many {unit_word} are in {bars} bars of {meter}?", right, distinct(right, wrong),
                f"Each bar of {meter} holds {t.fmt_number(count)} {unit_word}; {bars} bars hold "
                f"{t.fmt_number(count)} × {bars} = {right}.")
    if gen == "fret":
        s, f = a["string"], a["fret"]
        right = t.fret_note(s, f).name()
        wrong = [t.fret_note(s, f + d).name() for d in (1, -1, 2, -2)]
        string = {6: "low E", 5: "A", 4: "D", 3: "G", 2: "B", 1: "high E"}[s]
        walk = ", ".join(t.fret_note(s, k).name() for k in range(0, f + 1))
        return (f"Which note is fret {f} on the {string} string?", right, distinct(right, wrong),
                f"Walk up from the open string, one fret a half step: {walk}.")
    if gen == "fills":
        meter = a["meter"]
        beats = t.meter_beats(meter)
        words = lambda seq: " + ".join(t.DURATION_WORDS[c] for c in seq)
        total = lambda seq: sum(t.DURATIONS[c] for c in seq)
        if abs(total(a["right"]) - beats) > 1e-9:
            raise ValueError(f"fills: {a['right']} does not fill a bar of {meter}")
        for w in a["wrong"]:
            if abs(total(w) - beats) < 1e-9:
                raise ValueError(f"fills: the wrong answer {w} fills a bar of {meter} too")
        return (f"Which of these fills exactly one bar of {meter}?", words(a["right"]), [words(w) for w in a["wrong"]],
                " + ".join(t.fmt_number(t.DURATIONS[c]) for c in a["right"]) + f" = {t.fmt_number(beats)} beats, "
                f"one bar of {meter}. The others add up to " + ", ".join(t.fmt_number(total(w)) for w in a["wrong"]) + ".")
    if gen == "relminor":
        major = a["major"]
        right = f"{t.relative_minor(major).name()} minor"
        tonic = t.note(major)
        wrong = [f"{tonic.name()} minor", f"{t.degree(major + ' major', 5).name()} minor",
                 f"{t.degree(major + ' major', 2).name()} minor", f"{t.degree(major + ' major', 3).name()} minor"]
        return (f"What is the relative minor of {tonic.name()} major?", right, distinct(right, wrong),
                f"Note 6 of {tonic.name()} major is {t.relative_minor(major).name()}, so its relative minor is {right}: "
                f"the same notes, {note_list(t.scale(major + ' major'))}, with a different home.")
    if gen == "scale":
        key = a["key"]
        right = note_list(t.scale(key))
        tonic = t.note(key.split()[0])
        kind = " ".join(key.split()[1:])
        plainl = [t.Note(n.letter, 0) for n in t.scale(key)]
        # the scale with its accidentals dropped, unless that names a letter twice (a blues scale's two Gs)
        wrong = [note_list(plainl)] if len({n.letter for n in plainl}) == len(plainl) else []
        for other in ("minor" if kind == "major" else "major", "minor", "major pentatonic", "minor pentatonic", "major"):
            if other != kind:
                wrong.append(note_list(t.scale(f"{tonic.name(ascii=True)} {other}")))
        return (f"Which notes make the {tonic.name()} {mode_name(kind)} scale?", right, distinct(right, wrong),
                f"Walk its steps ({', '.join(t.step_words(t.scale_steps(key)))}) from {tonic.name()}: {right}.")
    if gen == "twofive":
        key = a["key"]
        minor = t.parse_key(key)[1] == "minor"
        nums = ["iiø7", "V7", "i"] if minor else ["ii7", "V7", "Imaj7"]
        say = lambda k, ns: ", ".join(t.chord_symbol(t.roman(k, n)) for n in ns)
        right = say(key, nums)
        tonic = t.parse_key(key)[0]
        kind = "minor" if minor else "major"
        near = [f"{t.above(tonic, 4, 7).name(ascii=True)} {kind}", f"{t.above(tonic, 3, 5).name(ascii=True)} {kind}"]
        wrong = [say(k, nums) for k in near]
        wrong.append(say(key, ["ii", "V", "I"] if not minor else ["ii°", "V", "i"]))
        wrong.append(say(key, ["II7", "V7", "Imaj7"]) if not minor else say(key, ["ii7", "v7", "i"]))
        return (f"What is ii, V, I in {key_words(key)}, in sevenths{'' if not minor else ', the minor way'}?", right,
                distinct(right, wrong),
                f"Degrees 2, 5 and 1 of {key_words(key)} are {t.degree(key, 2).name()}, {t.degree(key, 5).name()} and "
                f"{tonic.name()}. In sevenths, {' '.join(nums)} gives {right}.")
    if gen == "function":
        key, numeral = a["key"], a["numeral"]
        sym = t.roman(key, numeral)
        idx = t.NUMERALS.index(re.sub(r"[^IV]", "", numeral.upper()))
        right = JOBS[idx + 1].split(",")[0].replace(" (", ": the ").rstrip(")") if idx != 2 else "home: the tonic"
        jobs = ["home: the tonic", "away: the subdominant", "pull: the dominant", "none: it is outside the key"]
        return (f"In {key_words(key)}, which job does {t.chord_symbol(sym)}, the {numeral} chord, do?", right,
                distinct(right, jobs),
                f"{t.chord_symbol(sym)} is {numeral} in {key_words(key)}. I, iii and vi feel like home; ii and IV lead "
                f"away; V and vii° pull back to I. So {t.chord_symbol(sym)} is {right}.")
    if gen == "circle":
        key = a["key"]
        tonic, kind = t.parse_key(key)
        up = a.get("dir", "up") == "up"
        nxt = t.degree(key, 5 if up else 4)
        right = f"{nxt.name()} {kind}"
        wrong = [f"{t.degree(key, 4 if up else 5).name()} {kind}", f"{t.degree(key, 2).name()} {kind}",
                 f"{t.degree(key, 6).name()} {kind}", f"{t.degree(key, 3).name()} {kind}"]
        way = "clockwise, a fifth up" if up else "anticlockwise, a fifth down"
        return (f"Which key is one step {way} from {key_words(key)} on the circle of fifths?", right, distinct(right, wrong),
                f"A fifth {'up' if up else 'down'} from {tonic.name()} is {nxt.name()}. {right} has "
                f"{signature_words(nxt.name(ascii=True) + ' ' + kind)}; {key_words(key)} has {signature_words(key)}.")
    if gen == "common":
        x, y = a["a"], a["b"]
        shared = t.common_tones(x, y)
        right = listing(n.name() for n in shared) if shared else "no notes"
        pool = t.chord(x) + [n for n in t.chord(y) if n.pc not in {m.pc for m in t.chord(x)}]
        wrong = []
        for i in range(len(pool)):
            for j in range(i + 1, len(pool)):
                pair = listing([pool[i].name(), pool[j].name()])
                if pair != right:
                    wrong.append(pair)
        wrong.append("no notes")
        return (f"Which notes do {t.chord_symbol(x)} and {t.chord_symbol(y)} share?", right, distinct(right, wrong),
                f"{t.chord_symbol(x)} is {note_list(t.chord(x))} and {t.chord_symbol(y)} is {note_list(t.chord(y))}: "
                f"both hold {right}.")
    if gen == "lead":
        start, to = [t.note(n) for n in a["start"]], a["to"]
        moved = t.lead(start, to)
        right = note_list(moved)
        wrong = [note_list(t.inversion(to, i)) for i in range(len(t.chord(to)))]
        wrong += [note_list(t.lead(start, other)) for other in a.get("others", [])]
        return (f"Voiced {note_list(start)} from the bottom up, which notes reach {t.chord_symbol(to)} by the nearest way?",
                right, distinct(right, wrong),
                f"Keep any note {t.chord_symbol(to)} shares and move each other note to the nearest note of "
                f"{t.chord_symbol(to)}, {note_list(t.chord(to))}: {right}, {t.motion(start, moved)} half steps of movement in all.")
    if gen == "bass":
        sym, n = a["chord"], a["n"]
        tones = t.chord(sym)
        right = tones[n].name()
        wrong = [x.name() for x in tones if x.name() != right] + [t.above(tones[0], 1, 2).name(), t.above(tones[0], 3, 5).name()]
        return (f"Which note is lowest when {t.chord_symbol(sym)} is played in {t.POSITION_WORDS[n]}?", right,
                distinct(right, wrong),
                f"{t.chord_symbol(sym)} is {note_list(tones)}. In {t.POSITION_WORDS[n]} note {n + 1} of the chord, "
                f"{right}, is lowest: {note_list(t.inversion(sym, n))}.")
    if gen == "position":
        sym = a["chord"]
        right = t.position(sym)
        wrong = [w for w in t.POSITION_WORDS if w != right]
        return (f"Which position is {t.chord_symbol(sym)} in?", right, distinct(right, wrong),
                f"{t.chord_symbol(sym).split('/')[0]} is {note_list(t.chord(sym))}, and the bass note after the slash, "
                f"{t.chord_bass(sym).name()}, is note {[x.pc for x in t.chord(sym)].index(t.chord_bass(sym).pc) + 1} "
                f"of the chord: {right}.")
    if gen == "secondary":
        key, numeral = a["key"], a["numeral"]
        right = t.chord_symbol(t.roman(key, numeral))
        head, target = numeral.split("/")
        aim = t.roman(key, target)
        wrong = [t.chord_symbol(t.roman(key, head)), t.chord_symbol(aim)] + \
                [t.chord_symbol(t.roman(key, f"{head}/{w}")) for w in ("ii", "IV", "vi", "iii", "V") if w != target]
        return (f"In {key_words(key)}, which chord is {numeral}?", right, distinct(right, wrong),
                f"{target} in {key_words(key)} is {t.chord_symbol(aim)}. {head} of {t.chord_symbol(aim)}'s key is {right}: "
                f"{note_list(t.chord(t.roman(key, numeral)))}.")
    if gen == "borrowed":
        # A chord borrowed from the parallel minor: that key's own chord on the same degree
        key, numeral = a["key"], a["numeral"]
        tonic = t.parse_key(key)[0]
        minor = f"{tonic.name(ascii=True)} minor"
        shown = numeral.replace("b", "♭", 1) if numeral.startswith("b") else numeral
        right = t.chord_symbol(t.roman(key, numeral))
        idx = t.NUMERALS.index(re.sub(r"[^IV]", "", numeral.upper()))
        own = t.chord_symbol(t.diatonic(key)[idx][1])
        others = [t.chord_symbol(t.roman(key, n)) for n in ("iv", "bVI", "bVII", "bIII") if n != numeral]
        return (f"In {key_words(key)}, which chord is {shown}, borrowed from {key_words(minor)}?", right,
                distinct(right, [own] + others),
                f"{key_words(minor)[0].upper() + key_words(minor)[1:]}, the parallel minor, is {note_list(t.scale(minor))}. "
                f"Its chord on degree {idx + 1} is {right}: {note_list(t.chord(t.roman(key, numeral)))}. "
                f"{key_words(key)[0].upper() + key_words(key)[1:]}'s own chord there is {own}.")
    if gen == "chain":
        # A chain of dominants from `start` home to I: each root a fifth below the last, each chord a dominant seventh
        key, start = a["key"], a["start"]
        tonic = t.parse_key(key)[0]
        roots, r = [], t.parse_chord(start)[0]
        while True:
            r = t.above(r, 3, 5)
            if r.pc == tonic.pc:
                break
            roots.append(r)
        say = lambda syms: ", ".join(t.chord_symbol(x) for x in syms)
        right = say(f"{n.name(ascii=True)}7" for n in roots)
        own = dict((t.parse_chord(sym)[0].pc, sym) for _, sym in t.diatonic(key, sevenths=True))
        up, r = [], t.parse_chord(start)[0]
        for _ in roots:
            r = t.above(r, 4, 7)
            up.append(f"{r.name(ascii=True)}7")
        wrong = [say(own[n.pc] for n in roots), say(up), say(f"{n.name(ascii=True)}7" for n in reversed(roots)),
                 say(f"{n.name(ascii=True)}m7" for n in roots)]
        return (f"In {key_words(key)}, a chain of dominants starts on {t.chord_symbol(start)} and ends on "
                f"{tonic.name()}. Which chords come in between, in order?", right, distinct(right, wrong),
                f"Each chord is the V7 of the next, so each root is a fifth below the last: "
                f"{listing(n.name() for n in [t.parse_chord(start)[0]] + roots)}, then {tonic.name()}, home. "
                f"Every link is a dominant seventh, even where the key's own chord would be minor.")
    if gen == "lift":
        # The last chorus moved up a half or whole step, led in by the new key's V7
        key, up = a["key"], a["up"]
        tonic, kind = t.parse_key(key)
        new, other = t.above(tonic, 1, up), t.above(tonic, 1, 3 - up)
        v7 = lambda r: t.chord_symbol(f"{t.above(r, 4, 7).name(ascii=True)}7")
        right = v7(new)
        new_key = f"{new.name(ascii=True)} {kind}"
        step = "a whole step" if up == 2 else "a half step"
        return (f"A song in {key_words(key)} lifts its last chorus {step}. Which chord, played just before that "
                f"chorus, leads into the new key?", right,
                distinct(right, [v7(tonic), t.chord_symbol(f"{new.name(ascii=True)}7"), v7(other)]),
                f"The new key is {key_words(new_key)}, {step} above {tonic.name()}. Its V7 is {right}: "
                f"{note_list(t.chord(right.replace('♯', '#').replace('♭', 'b')))}. Played at the end of the old chorus, "
                f"it makes the new key arrive as a resolution. {v7(tonic)} would lead back to {tonic.name()} instead.")
    if gen == "mediant":
        # A chromatic mediant of a major chord: a major chord a third away that shares one note with it
        sym, move = a["chord"], a["move"]
        letters, semis = {"up a major third": (2, 4), "down a major third": (5, 8),
                          "up a minor third": (2, 3), "down a minor third": (5, 9)}[move]
        root = t.parse_chord(sym)[0]
        target = t.above(root, letters, semis)
        right = t.chord_symbol(target.name(ascii=True))
        key = f"{root.name(ascii=True)} major"
        own = {t.parse_chord(c)[0].letter: c for _, c in t.diatonic(key)}
        across_letter = "CDEFGAB"[("CDEFGAB".index(root.letter) + 7 - letters) % 7]
        same, across = own[target.letter], own[across_letter]
        fifth = t.roman(key, "V")
        common = [x for x in t.chord(target.name(ascii=True)) if x.pc in {y.pc for y in t.chord(sym)}]
        return (f"Which of these chords is a chromatic mediant of {t.chord_symbol(sym)}?", right,
                distinct(right, [t.chord_symbol(same), t.chord_symbol(across), t.chord_symbol(fifth)]),
                f"{right}'s root is a {move.split(' a ')[1]} {'above' if move.startswith('up') else 'below'} {root.name()}, and both chords "
                f"are major, so they share one note only, {listing(x.name() for x in common)}: {right} is "
                f"{note_list(t.chord(target.name(ascii=True)))}, and {t.chord_symbol(sym)} is {note_list(t.chord(sym))}. "
                f"{t.chord_symbol(same)} is {key_words(key)}'s own chord on {t.parse_chord(same)[0].name()}, and it shares two notes "
                f"with {t.chord_symbol(sym)}.")
    if gen == "rootfive":
        # The two-feel: the root on beat 1 and the fifth on beat 3
        sym = a["chord"]
        tones = t.chord(sym)
        root, fifth = tones[0], tones[2]
        right = f"{root.name()} and {fifth.name()}"
        own = t.chord_scale(sym)
        wrong = [f"{root.name()} and {tones[1].name()}", f"{root.name()} and {own[3].name()}",
                 f"{root.name()} and {(tones[3] if len(tones) > 3 else own[5]).name()}"]
        return (f"In a two-feel over {t.chord_symbol(sym)}, which two notes does the bass play in each bar?", right,
                distinct(right, wrong),
                f"The two-feel plays the root on beat 1 and the fifth on beat 3: {root.name()}, then {fifth.name()}, "
                f"a fifth above {root.name()} or a fourth below it.")
    if gen == "approach":
        # A note that leads into a target: a half step below or above, or the target's fifth
        target, side = t.note(a["target"]), a["side"]
        half_below, half_above = t.above(target, 6, 11), t.above(target, 1, 1)
        whole_below, whole_above = t.above(target, 6, 10), t.above(target, 1, 2)
        fifth = t.above(target, 4, 7)
        right, wrong, q = {
            "below": (half_below, [whole_below, half_above, whole_above], f"approaches {target.name()} from a half step below"),
            "above": (half_above, [whole_above, half_below, whole_below], f"approaches {target.name()} from a half step above"),
            "dominant": (fifth, [t.above(target, 3, 5), half_below, t.above(target, 2, 4)],
                         f"approaches {target.name()} as its dominant, from its fifth"),
        }[side]
        why = {"below": f"{right.name()} is one half step below {target.name()}: one fret lower on the same string.",
               "above": f"{right.name()} is one half step above {target.name()}: one fret higher on the same string.",
               "dominant": f"{right.name()} is the fifth of {target.name()}, seven half steps above it, so it falls to "
                           f"{target.name()} the way V falls to I."}[side]
        return (f"In a walking bass, which note {q}?", right.name(), distinct(right.name(), [x.name() for x in wrong]), why)
    if gen == "walkbar":
        # One bar of walking bass toward the next chord, against bars that each break one rule
        sym, nxt = a["chord"], a["next"]
        pattern = tuple(a.get("pattern", ["R", "3", "5", "A"]))
        bar = t.walk_line([sym], pattern, then=nxt)[0]
        names = [n.name() for n, _ in bar]
        tones, own = t.chord(sym), t.chord_scale(sym)
        right = ", ".join(names)
        nroot = t.chord(nxt)[0]

        def leads(n):
            # within two half steps of the next root, or its fifth: what Unit 3 allows on beat 4
            d = (nroot.pc - n.pc) % 12
            return min(d, 12 - d) <= 2 or d == 5

        # beat 4 that leads nowhere: the seventh if the chord has one, else the first chord tone that does not lead
        stray = next(n for n in ([tones[3]] if len(tones) > 3 else []) + list(tones) + list(own) if not leads(n))
        wrong = [", ".join(names[:3] + [stray.name()]),
                 ", ".join([tones[1].name(), tones[2].name(), names[2] if names[2] != tones[2].name() else tones[0].name(), names[3]]),
                 ", ".join(names[:2] + [own[5].name(), names[3]])]
        last, role = bar[3]
        d = (nroot.pc - last.pc) % 12
        lead = {1: f"a half step below {nroot.name()}", 11: f"a half step above {nroot.name()}",
                2: f"a step below {nroot.name()}", 10: f"a step above {nroot.name()}", 5: f"{nroot.name()}'s fifth"}[d]
        own_tone = last.pc in {x.pc for x in tones}
        return (f"Which bar walks {t.chord_symbol(sym)} into {t.chord_symbol(nxt)} by the rules: the root on beat 1, "
                f"a chord tone on beat 3, and beat 4 leading to {nroot.name()}?", right, distinct(right, wrong),
                f"{names[0]} is the root of {t.chord_symbol(sym)}, {names[2]} is its "
                f"{bass_role_words(bar[2][0], bar[2][1], nroot)}, and {names[3]} is "
                f"{'its ' + bass_role_words(last, role, nroot) + ', ' if own_tone and role in ('R', '3', '5', '7') else ''}{lead}.")
    if gen == "blue":
        # A blue note of a chord with a major third: the third or the fifth a half step flat, or (over a chord with
        # no seventh) the flat seventh
        sym, which = a["chord"], a["which"]
        root = t.parse_chord(sym)[0]
        plan = {"third": ((2, 3), (2, 4), [(1, 2), (3, 5)]), "fifth": ((4, 6), (4, 7), [(3, 5), (5, 8)]),
                "seventh": ((6, 10), (6, 11), [(5, 9), (0, 0)])}[which]
        right = t.above(root, *plan[0]).name()
        natural = t.above(root, *plan[1]).name()
        wrong = [natural] + [t.above(root, *x).name() for x in plan[2]]
        has = {x.pc for x in t.chord(sym)}
        own = "the chord's own" if t.above(root, *plan[1]).pc in has else "the scale's"
        return (f"Over {t.chord_symbol(sym)}, which note is the blue {which}?", right, distinct(right, wrong),
                f"The blue {which} is the {which} a half step flat: {right} against {own} {natural}, "
                f"{plan[0][1]} half steps above {root.name()} instead of {plan[1][1]}.")
    if gen == "sequence":
        # A motif moved along the scale: each note the same number of scale steps up or down, so the shape stays
        # and every note stays in the key. Wrong: moved by half steps (out of the key), a step too far, the wrong way.
        key, motif, by = a["key"], [t.note(x) for x in a["notes"]], int(a["by"])
        scale = t.scale(key)
        letters = [n.letter for n in scale]

        def along(k):
            return [scale[(letters.index(n.letter) + k) % 7] for n in motif]
        right = note_list(along(by))
        first = along(by)[0]
        semis = (first.pc - motif[0].pc) % 12 if by > 0 else -((motif[0].pc - first.pc) % 12)
        exact = [t.above(n, by % 7 if by > 0 else -((-by) % 7), semis) for n in motif]
        wrong = [note_list(exact), note_list(along(by + (1 if by > 0 else -1))), note_list(along(-by))]
        way = "up" if by > 0 else "down"
        steps = f"{['one', 'two', 'three', 'four'][abs(by) - 1]} step{'s' if abs(by) > 1 else ''}"
        return (f"In {key}, move the motif {note_list(motif)} {steps} {way} the scale, as a sequence.", right,
                distinct(right, wrong),
                f"Each note moves {steps} {way} the {key} scale: {motif[0].name()} becomes {first.name()}, and so on. "
                f"The shape stays, and every note stays in the key.")
    if gen == "guide":
        # A seventh chord's guide tones: its third and its seventh
        sym = a["chord"]
        c = t.chord(sym)
        right = f"{c[1].name()} and {c[3].name()}"
        wrong = [f"{c[0].name()} and {c[2].name()}", f"{c[0].name()} and {c[1].name()}", f"{c[2].name()} and {c[3].name()}"]
        return (f"Which two notes are the guide tones of {t.chord_symbol(sym)}?", right, distinct(right, wrong),
                f"The guide tones are the third and the seventh. {c[1].name()} says whether {t.chord_symbol(sym)} is "
                f"major or minor, and {c[3].name()} says what kind of seventh it has; the root and the fifth say neither.")
    if gen == "guidemove":
        # Where a guide tone of one chord goes in the next: the nearer of the next chord's third and seventh
        sym, nxt, which = a["chord"], a["next"], a["which"]
        c, d = t.chord(sym), t.chord(nxt)
        g = c[1] if which == "third" else c[3]
        guides = [(d[1], "third"), (d[3] if len(d) > 3 else None, "seventh")]
        guides = [(n, r) for n, r in guides if n is not None]

        def gap(n):
            up = (n.pc - g.pc) % 12
            return min(up, 12 - up), up
        target, role = min(guides, key=lambda x: gap(x[0])[0])
        dist, up = gap(target)
        other = [n for n, r in guides if r != role]
        wrong = [n.name() for n in other] + [d[0].name(), d[2].name(), g.name()]
        move = "stays" if dist == 0 else f"moves {['', 'a half step', 'a whole step'][dist] if dist < 3 else f'{dist} half steps'} " \
                                          f"{'up' if up == dist else 'down'}"
        return (f"Going from {t.chord_symbol(sym)} to {t.chord_symbol(nxt)}, which guide tone of {t.chord_symbol(nxt)} is "
                f"nearest to {t.chord_symbol(sym)}'s {which}, {g.name()}?", target.name(),
                distinct(target.name(), [w for w in wrong if w != target.name()]),
                f"{g.name()} {move} to {target.name()}, {t.chord_symbol(nxt)}'s {role}. Guide tones move by the smallest "
                f"steps, which is what makes them a line.")
    if gen == "onbeats":
        # Running down a scale from its tonic in eighth notes: which notes fall on the four beats
        key = a["key"]
        tonic, kind = key.split()[0], " ".join(key.split()[1:])
        other = f"{tonic} {'mixolydian' if kind == 'bebop' else 'bebop'}"
        sc = t.scale(key)
        run = [sc[0]] + sc[::-1][:7]
        right = note_list(down_beats(key))
        wrong = [note_list(down_beats(other)), note_list(run[1::2]), note_list(run[:4])]
        name = "bebop scale" if kind == "bebop" else f"{mode_name(kind)} scale"
        return (f"Running down the {t.note(tonic).name()} {name} from {t.note(tonic).name()} in eighth notes, which "
                f"notes fall on the beats?", right, distinct(right, wrong),
                f"Take every other note, starting from the first: {note_list(run)} puts {right} on the beats.")
    if gen == "chordscale":
        # The chord scale of a chord in a key: the mode on its degree
        key, sym = a["key"], a["chord"]
        mode, sc = chord_scale_in(key, sym)
        root = t.parse_chord(sym)[0].name()
        minorish = mode in ("dorian", "phrygian", "aeolian", "locrian")
        pool = ["dorian", "phrygian", "aeolian"] if minorish else ["ionian", "lydian", "mixolydian"]
        right = f"{root} {mode_name(mode)}"
        wrong = [f"{root} {mode_name(m)}" for m in pool if m != mode] + [f"{root} major" if minorish else f"{root} minor"]
        n = [x.name() for x in t.scale(key)]
        return (f"In {key_words(key)}, which scale goes with {t.chord_symbol(sym)}?", right, distinct(right, wrong),
                f"{t.chord_symbol(sym)} is built on the {ORDINALS[n.index(root) + 1]} note of {key_words(key)}, and the "
                f"key's notes from {root} make {right}: {note_list(sc)}.")
    if gen == "keyscale":
        # The scale for a chord from outside the key: the key's notes, with the chord's own notes in place
        key, sym = a["key"], a["chord"]
        sc = key_chord_scale(key, sym)
        root = t.parse_chord(sym)[0]
        plain = [x for x in t.scale(key) if x.letter == root.letter]
        i = [n.letter for n in t.scale(key)].index(root.letter)
        keys = t.scale(key)[i:] + t.scale(key)[:i]
        changed = [(k, n) for k, n in zip(keys, sc) if k.pc != n.pc]
        right = note_list(sc)
        wrong = [note_list(keys), note_list(t.chord_scale(sym)), note_list(t.scale(f"{root.name(ascii=True)} major"))]
        return (f"In {key_words(key)}, {t.chord_symbol(sym)} has a note from outside the key. Keep the key's notes from "
                f"{root.name()} and let the chord's own notes win: which scale do you get?", right, distinct(right, wrong),
                f"The key's notes from {root.name()} are {note_list(keys)}. {t.chord_symbol(sym)}'s "
                f"{listing(n.name() for _, n in changed)} takes the place of {listing(k.name() for k, _ in changed)}, "
                f"and every other note stays the key's.")
    if gen == "avoid":
        # The avoid note of a chord's scale in a key: off the chord, a half step above a chord tone
        key, sym = a["key"], a["chord"]
        mode, sc = chord_scale_in(key, sym)
        av = avoid_notes(sc, sym)
        right = av[0].name()
        tones = {x.pc for x in t.chord(sym)}
        others = [x.name() for x in sc if x.pc not in tones and x not in av]
        wrong = others + [x.name() for x in t.chord(sym)][1:]
        below = next(x for x in t.chord(sym) if x.pc == (av[0].pc - 1) % 12)
        return (f"Over {t.chord_symbol(sym)} in {key_words(key)}, which note of its scale is the avoid note?", right,
                distinct(right, wrong),
                f"{right} sits a half step above {below.name()}, a note of {t.chord_symbol(sym)}, so held or on a strong "
                f"beat it rubs against the chord. " + (f"{listing(x.name() for x in av[1:])} does the same, a half step above "
                f"{listing(next(c.name() for c in t.chord(sym) if c.pc == (x.pc - 1) % 12) for x in av[1:])}."
                if len(av) > 1 else "The other notes off the chord are each a whole step above a chord tone."))
    if gen == "tone":
        # One colour note of a chord: its sixth, ninth, eleventh or thirteenth, or the note a sus chord puts in
        # place of the third
        sym, tone = a["chord"], a["tone"]
        root = t.parse_chord(sym)[0]
        at = lambda name: t.above(root, *COLOUR_TONES[name]).name()
        right = at(tone)
        others = {"6": ["b6", "maj7", "9"], "9": ["b9", "13", "7"], "11": ["9", "13", "3"], "13": ["9", "11", "b13"],
                  "sus4": ["3", "sus2", "5"], "sus2": ["3", "sus4", "6"]}[tone]
        notes = note_list(t.chord(sym))
        if tone.startswith("sus"):
            return (f"In {t.chord_symbol(sym)}, which note takes the place of the third?", right,
                    distinct(right, [at(x) for x in others]),
                    f"{t.chord_symbol(sym)} is {notes}. {right}, the {'fourth' if tone == 'sus4' else 'second'} note of "
                    f"{root.name()}'s scale, stands where the third, {at('3')}, would be, and it usually moves to that "
                    f"third.")
        words = {"6": "sixth", "9": "ninth", "11": "eleventh", "13": "thirteenth"}[tone]
        simple = {"6": "sixth", "9": "second", "11": "fourth", "13": "sixth"}[tone]
        return (f"Which note is the {words} of {t.chord_symbol(sym)}?", right, distinct(right, [at(x) for x in others]),
                f"The {words} is the {simple} note of {root.name()}'s major scale"
                f"{'' if tone == '6' else ', an octave up'}: {right}, {COLOUR_TONES[tone][1] + (12 if tone != '6' else 0)} "
                f"half steps above {root.name()}. {t.chord_symbol(sym)} is {notes}.")
    if gen == "tritonesub":
        # The dominant seventh a tritone away, which holds the same third and seventh with their names swapped
        sym = a["chord"]
        root = t.parse_chord(sym)[0]
        sub, home = t.above(root, 4, 6), t.above(root, 3, 5)
        right = t.chord_symbol(f"{sub.name(ascii=True)}7")
        mine, theirs = t.chord(sym), t.chord(f"{sub.name(ascii=True)}7")
        wrong = [f"{t.above(root, 4, 7).name(ascii=True)}7", f"{home.name(ascii=True)}7", f"{t.above(root, 1, 1).name(ascii=True)}7"]
        return (f"Which chord is the tritone substitute for {t.chord_symbol(sym)}?", right,
                distinct(right, [t.chord_symbol(w) for w in wrong]),
                f"{sub.name()} is a tritone, six half steps, from {root.name()}. {t.chord_symbol(sym)}'s third and seventh "
                f"are {mine[1].name()} and {mine[3].name()}; {right}'s are {theirs[1].name()} and {theirs[3].name()}, the "
                f"same two pitches, so either chord leads to {home.name()}.")
    if gen == "pivot":
        k1, k2 = a["from"], a["to"]
        shared = t.pivots(k1, k2)
        tonics = {t.roman(k1, "I" if t.parse_key(k1)[1] == "major" else "i"),
                  t.roman(k2, "I" if t.parse_key(k2)[1] == "major" else "i")}
        pick = next(sym for sym, _, _ in shared if sym not in tonics)
        row = next(r for r in shared if r[0] == pick)
        only = [sym for _, sym in t.key_chords(k1) + t.key_chords(k2) if sym not in {x for x, _, _ in shared}]
        right = t.chord_symbol(pick)
        return (f"Which chord belongs to both {key_words(k1)} and {key_words(k2)}?", right,
                distinct(right, [t.chord_symbol(x) for x in only]),
                f"{right} is {row[1]} in {key_words(k1)} and {row[2]} in {key_words(k2)}: every note of it, "
                f"{note_list(t.chord(pick))}, is in both keys.")
    if gen == "parent":
        tonic, mode = a["tonic"], a["mode"]
        right = f"{t.mode_parent(tonic, mode).name()} major"
        others = [f"{t.note(tonic).name()} major"] + [f"{t.mode_parent(tonic, m).name()} major" for m in t.MODES if m != mode]
        return (f"{t.note(tonic).name()} {mode_name(mode)} uses the notes of which major scale?", right,
                distinct(right, others),
                f"{t.note(tonic).name()} {mode_name(mode)} is {note_list(t.scale(f'{tonic} {mode}'))}: the notes of {right}, "
                f"started from {t.note(tonic).name()}.")
    if gen == "charnote":
        tonic, mode = a["tonic"], a["mode"]
        base, marks = t.characteristic(tonic, mode)
        right = marks[0][1].name()
        plainn = t.scale(f"{tonic} {base}")
        wrong = [x.name() for x in plainn if x.pc != t.note(tonic).pc] + [x.name() for x in t.scale(f"{tonic} {mode}")]
        return (f"Which note sets {t.note(tonic).name()} {mode_name(mode)} apart from {t.note(tonic).name()} "
                f"{'major' if base == 'major' else 'natural minor'}?", right, distinct(right, wrong),
                f"{t.note(tonic).name()} {mode_name(mode)} is {note_list(t.scale(f'{tonic} {mode}'))}; "
                f"{t.note(tonic).name()} {'major' if base == 'major' else 'natural minor'} is {note_list(plainn)}. "
                f"They differ at {right}, the {ORDINALS[marks[0][0]]} note, {marks[0][2]}.")
    if gen == "related":
        key = a["key"]
        near = t.closely_related(key)
        right = key_words(near[a.get("pick", 0)])
        far = []
        for tonic in ("C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"):
            for kind in ("major", "minor"):
                k = f"{tonic} {kind}"
                try:
                    if abs(t.fifths(k) - t.fifths(key)) >= 3:
                        far.append(key_words(k))
                except ValueError:
                    pass
        far = sorted(far, key=lambda k: abs(t.fifths(k.replace("♯", "#").replace("♭", "b")) - t.fifths(key)))
        return (f"Which key is closely related to {key_words(key)}?", right, distinct(right, far),
                f"{right} differs from {key_words(key)} by at most one sharp or flat: its key signature is "
                f"{signature_words(near[a.get('pick', 0)])}, and {key_words(key)}'s is {signature_words(key)}.")
    raise KeyError(gen)


def quiz_set(course, unit):
    questions = []
    ctx = Context(unit)
    for q in unit["check"]:
        if "gen" in q:
            text, key, wrong, why = generated(q)
        else:
            text, key, why = expand(q["q"], ctx), expand(q["key"], ctx), expand(q["why"], ctx)
            wrong = [expand(o, ctx) for o in q["options"] if o != q["key"]]
        item = {"id": q["id"], "type": "mc", "question": text, "options": [key] + wrong, "correctAnswer": key,
                "explanation": why, "concept": q["concept"], "level": q.get("level", "apply" if "gen" in q else "understand"),
                "difficulty": q.get("difficulty", "easy"), "topic": unit["title"],
                "tags": [course["id"], unit["id"], q["kind"]] + ([q["gen"]] if "gen" in q else []),
                "source": {"chapter": unit["id"], "quote": plain(expand(q["quote"], ctx))},
                "validation": {"checks": ["computed" if "gen" in q else "written"],
                               "writer": "learning/courses/music-1/tools/build_music.py"}}
        if q.get("wrong"):
            item["x"] = {"commonWrongIdea": q["wrong"]}
        item["_order"] = arranged(item)
        item["options"] = list(item["_order"])
        questions.append(item)
    return questions


def public(questions):
    return [{k: v for k, v in q.items() if not k.startswith("_")} for q in questions]


# ── sounds ───────────────────────────────────────────────────────────────────

def midi_of(text, default_octave=4):
    n = t.note(text)
    if n.octave is None:
        n = t.Note(n.letter, n.acc, default_octave)
    return n.midi


def pattern_notes(symbol, start, length, pattern, make):
    """A comping or bass pattern over one chord, repeated to fill `length` beats from `start`. Each token is
    length:what, and what is a bass note (1, 3, 5 or 7, the chord's root, third, fifth or seventh, low), C (the chord
    in root position, octave 3), S (a shell: the third and seventh, rootless, round middle C), G (a guitar shape,
    make["shapes"] or theory.SHAPES), r (a rest), or several joined with +."""
    tones = t.chord(symbol)
    out, pos = [], start
    while pos < start + length - 1e-9:
        for token in pattern.split():
            dur, _, what = token.partition(":")
            d = t.DURATIONS[dur]
            for part in what.split("+"):
                if part in ("1", "3", "5", "7"):
                    n = t.place(tones[{"1": 0, "3": 1, "5": 2, "7": 3}[part]], 40)
                    out.append([n.midi, pos, d * 0.9, 84])
                elif part == "C":
                    for n in t.voicing(symbol.split("/")[0], make.get("octave", 3)):
                        out.append([n.midi, pos, d * 0.85, 70])
                elif part == "S":
                    if len(tones) < 4:
                        raise ValueError(f"a shell needs a seventh: {symbol}")
                    for x in (tones[1], tones[3]):
                        out.append([t.place(x, 58, 50, 66).midi, pos, d * 0.85, 70])
                elif part == "G":
                    shape = make.get("shapes", {}).get(symbol) or t.SHAPES[symbol]
                    for k, (_, _, n) in enumerate(t.shape_notes(shape)):
                        out.append([n.midi, pos + 0.02 * k, d * 0.8, 70 + (8 if round(pos) % 2 else 0)])
                elif part != "r":
                    raise ValueError(f"unknown pattern part {part!r} in {token}")
            pos += d
    return out


def make_notes(make):
    """A sound spec's notes, [midi, start beat, length in beats, velocity], computed from its `make`."""
    kind = make["kind"]
    notes = []
    if kind == "pulse":
        beats = t.meter_beats(make.get("meter", "4/4"))
        top = int(make.get("meter", "4/4").split("/")[0])
        m = midi_of(make.get("note", "C5"))
        for bar in range(make["bars"]):
            for b in range(top):
                accent = b + 1 in make["accents"] if "accents" in make else b == 0
                notes.append([m, bar * beats + b * beats / top, 0.5 * beats / top, 104 if accent else 70])
    elif kind == "rhythm":
        pos = 0.0
        for token in make["text"].replace("|", " ").split():
            dur, _, what = token.partition(":")
            d = t.DURATIONS[dur]
            if what != "r":
                notes.append([midi_of(what) if what not in ("*", "clap") else midi_of(make.get("note", "C5")),
                              pos, d * 0.95, 90])
            pos += d
        p.rhythm(make.get("meter", "4/4"), make["text"])       # refuses a bar that does not add up
    elif kind == "scale":
        # One scale, or several in turn ("then": more keys), each after two beats' rest, so two can be compared
        octave, beat, pos = make.get("octave", 4), make.get("beat", 1.0), 0.0
        for key in [make["key"]] + make.get("then", []):
            steps, start = t.scale_steps(key), t.scale(key)[0]
            m = t.Note(start.letter, start.acc, octave).midi
            up = [m]
            for s in steps:
                up.append(up[-1] + s)
            seq = up + (up[-2::-1] if make.get("updown") else [])
            for i, x in enumerate(seq):
                last = i == len(seq) - 1
                notes.append([x, pos + i * beat, beat * (2 if last else 0.95), 100 if i == 0 or last else 80])
            pos += len(seq) * beat + 2 * beat
    elif kind == "notes":
        beat = make.get("beat", 1.0)
        for i, x in enumerate(make["notes"]):
            notes.append([midi_of(x), i * beat, beat * 0.95, 88])
    elif kind == "intervals":
        pos = 0.0
        for lo, hi in make["pairs"]:
            notes.append([midi_of(lo), pos, 1.0, 90])
            notes.append([midi_of(hi), pos + 1, 1.0, 90])
            if make.get("together", True):
                notes.append([midi_of(lo), pos + 2, 1.8, 84])
                notes.append([midi_of(hi), pos + 2, 1.8, 84])
                pos += 4
            else:
                pos += 2.5
    elif kind == "chords":
        pos, beats = 0.0, make.get("beats", 2)
        for symbol in make["symbols"]:
            if make.get("guitar"):
                shaped = t.shape_notes(t.SHAPES[symbol])
                for k, (_, _, n) in enumerate(shaped):
                    notes.append([n.midi, pos + 0.04 * k, beats * 0.95, 84])
            else:
                for n in t.voicing(symbol, make.get("octave", 4)):
                    notes.append([n.midi, pos, beats * 0.95, 84])
                if make.get("bass", True):
                    root = t.voicing(symbol, make.get("octave", 4) - 1)[0]
                    notes.append([root.midi, pos, beats * 0.95, 92])
            pos += beats
    elif kind == "progression":
        key, per = make["key"], make.get("beats", 4)
        pos = 0.0
        for numeral in make["numerals"]:
            symbol = t.roman(key, numeral)
            if make.get("guitar"):
                shaped = t.shape_notes(t.SHAPES[symbol])
                strum = make.get("strum", per)
                for b in range(int(per / (per / strum))):
                    for k, (_, _, n) in enumerate(shaped):
                        notes.append([n.midi, pos + b * (per / strum) + 0.03 * k, per / strum * 0.9, 86 if b == 0 else 72])
            else:
                for n in t.voicing(symbol, make.get("octave", 4)):
                    notes.append([n.midi, pos, per * 0.95, 80])
                root = t.voicing(symbol, make.get("octave", 4) - 1)[0]
                notes.append([root.midi, pos, per * 0.95, 92])
            pos += per
    elif kind == "shuffle":
        # The guitar shuffle: on each bar's root, root and fifth for a beat, then root and sixth, two eighths a beat
        # (the spec's swing flag makes them long-short).
        pos = 0.0
        for root in make["roots"]:
            r = midi_of(root)
            for beat in range(4):
                upper = r + (7 if beat % 2 == 0 else 9)
                for half in (0.0, 0.5):
                    notes.append([r, pos + beat + half, 0.45, 92 if half == 0 else 76])
                    notes.append([upper, pos + beat + half, 0.45, 84 if half == 0 else 70])
            pos += 4
    elif kind == "lead":
        # Chords voiced the nearest way from a starting voicing, the root (or a slash chord's bass) below.
        voices = [t.note(x) for x in make["start"]]
        pos, beats = 0.0, make.get("beats", 2)
        for k, symbol in enumerate(make["symbols"]):
            if k:
                voices = t.lead(voices, symbol)
            for v in voices:
                notes.append([v.midi, pos, beats * 0.95, 82])
            if make.get("bass", True):
                low = t.chord_bass(symbol) or t.chord(symbol)[0]
                midi = t.Note(low.letter, low.acc, make.get("bassOctave", 3)).midi
                if make.get("bassNear") and k:
                    midi = min((midi + 12 * o for o in (-1, 0, 1)), key=lambda m: abs(m - last_bass))
                last_bass = midi
                notes.append([midi, pos, beats * 0.95, 92])
            pos += beats
    elif kind == "inversions":
        # A chord in each position in turn, block chords, from the octave given
        pos, beats = 0.0, make.get("beats", 2)
        for i in range(len(t.chord(make["symbol"]))):
            for x in t.inversion(make["symbol"], i, make.get("octave", 4)):
                notes.append([x.midi, pos, beats * 0.95, 84])
            pos += beats
    elif kind == "shell":
        # Root low, then the third and the seventh, each placed nearest the note it follows
        pos, beats, upper = 0.0, make.get("beats", 4), None
        for symbol in make["symbols"]:
            tones = t.chord(symbol)
            root = t.Note(tones[0].letter, tones[0].acc, make.get("bassOctave", 2))
            pair = [tones[1], tones[3]]
            if upper is None:
                placed = [t.Note(x.letter, x.acc, 4) for x in pair]
            else:
                placed = []
                for x in pair:
                    cands = [t.Note(x.letter, x.acc, o) for o in (3, 4, 5)]
                    placed.append(min(cands, key=lambda c: min(abs(c.midi - u.midi) for u in upper)))
            upper = placed
            notes.append([root.midi, pos, beats * 0.95, 92])
            for x in placed:
                notes.append([x.midi, pos, beats * 0.95, 82])
            pos += beats
    elif kind == "voiced":
        pos, beats = 0.0, make.get("beats", 2)
        for chord_notes in make["voicings"]:
            for x in chord_notes:
                notes.append([midi_of(x), pos, beats * 0.95, 84])
            pos += beats
    elif kind == "arpeggio":
        pos, beat = 0.0, make.get("beat", 0.5)
        for symbol in make["symbols"]:
            run = t.arpeggio(symbol, make.get("octave", 3), make.get("octaves", 1))
            if make.get("updown"):
                run = run + run[-2:0:-1]
            for x in run:
                notes.append([x.midi, pos, beat * 0.95, 84])
                pos += beat
    elif kind == "walk":
        # A walking bass line (theory.walk_line), `up` octaves higher for guitar or piano; `comp` adds the chords
        # on beats 2 and 4, short, an octave and more above
        syms, bars = walk_of(make)
        shift, pos = 12 * make.get("up", 0), 0.0
        for sym, bar in zip(syms, bars):
            each = 4 / len(bar)
            for k, (n, _) in enumerate(bar):
                notes.append([n.midi + shift, pos + k * each, each * 0.9, 96 if k == 0 else 84])
            if make.get("comp"):
                for b in (1, 3):
                    for n in t.voicing(sym, 4):
                        notes.append([n.midi, pos + b, 0.45, 58])
            pos += 4
    elif kind == "line":
        # A written line, "E4/1 G4/0.5 r/0.5 …" (lengths in beats), over chords one to a bar: the chords held soft
        # unless `comp` is false, and under them a walking bass if `walk` gives a pattern, else each bar's root
        syms = make["symbols"]
        for n, start, length, _, _ in t.line_events(make["notes"]):
            notes.append([n.midi, start, length * 0.95, 96])
        if make.get("compRhythm"):
            # the chords in a comping rhythm (pattern_notes) instead of held
            for i, sym in enumerate(syms):
                notes += pattern_notes(sym, i * 4, 4, make["compRhythm"], make)
        elif make.get("comp", True):
            for i, sym in enumerate(syms):
                for n in t.voicing(sym, 3):
                    notes.append([n.midi, i * 4, 4 * 0.95, 54])
        if make.get("bassRhythm"):
            for i, sym in enumerate(syms):
                notes += pattern_notes(sym, i * 4, 4, make["bassRhythm"], make)
        elif make.get("walk"):
            for i, bar in enumerate(t.walk_line(syms, tuple(make["walk"]), then=make.get("then"))):
                each = 4 / len(bar)
                for k, (n, _) in enumerate(bar):
                    notes.append([n.midi, i * 4 + k * each, each * 0.9, 80])
        elif make.get("bass", True):
            for i, sym in enumerate(syms):
                r = t.chord(sym)[0]
                notes.append([t.Note(r.letter, r.acc, 2).midi, i * 4, 4 * 0.95, 76])
    elif kind == "song":
        # One or more cuts of a Song Book song, played one after another: [section, first bar, end bar] and, if a
        # fourth value is given, moved that many half steps (the same tune in another key).
        s = song(make["id"])
        beats = t.meter_beats(s["meter"])
        segments = make.get("segments") or [[make["section"]] + make.get("bars", [0, 4])]
        offset = 0.0
        for index, segment in enumerate(segments):
            section, lo, hi = segment[:3]
            shift = segment[3] if len(segment) > 3 else make.get("transpose", 0)
            if "melody" in make.get("parts", ["melody"]):
                for b, d, n in t.song_events(s, section, make.get("octave", 4)):
                    if lo * beats <= b < hi * beats:
                        notes.append([n.midi + shift, offset + b - lo * beats, min(d, hi * beats - b) * 0.95, 92])
            if "chords" in make.get("parts", ["melody"]):
                # "swap": {"section:bar": symbol} plays another chord in that bar (bars counted from 0, as in
                # "bars"), for a sound that tries a different chord under the Song Book's tune; "swapSegments"
                # limits it to those segments, so one sound can play a passage as written, then changed
                swap = make.get("swap", {}) if index in make.get("swapSegments", [index]) else {}
                for start, length, symbol in t.song_chords(s, section):
                    symbol = swap.get(f"{section}:{int(start // beats)}", symbol)
                    if lo * beats <= start < hi * beats:
                        for n in t.voicing(symbol, 3):
                            notes.append([n.midi + shift, offset + start - lo * beats, min(length, hi * beats - start) * 0.95, 64])
            for key in ("bassRhythm", "compRhythm"):
                # "q.:1 e:5 q:1 q:5" or "q:1 q:C q:5 q:C" each bar, over the Song Book's chords (pattern_notes)
                if make.get(key):
                    for start, length, symbol in t.song_chords(s, section):
                        if lo * beats <= start < hi * beats:
                            for m, at, d, v in pattern_notes(symbol, start, length, make[key], make):
                                notes.append([m + shift, offset + at - lo * beats, d, v])
            offset += (hi - lo) * beats
    else:
        raise KeyError(kind)
    return [[int(n[0]), round(n[1], 4), round(n[2], 4), int(n[3])] for n in notes]


def sound_specs(unit, ctx):
    out = []
    for s in unit.get("sounds", []):
        notes = make_notes(s["make"])
        spec = {"id": s["id"], "after": ctx.sounds_placed.get(s["id"]), "caption": f"Listen: {s['caption']}",
                "instrument": s["instrument"], "tempo": s["tempo"], "notes": notes,
                "basis": s.get("basis") or f"computed by learning/courses/music-1/tools/theory.py from {json.dumps(s['make'])}"}
        if s.get("swing"):
            spec["swing"] = True
        if s["make"]["kind"] == "song":
            sb = song(s["make"]["id"])
            spec["basis"] = f"LoopStar Song Book '{sb['id']}' ({sb['pd']['basis']}): {sb['pd']['detail']}"
        out.append(spec)
    return {"chapter": unit["id"], "examples": out}


def sound_seconds(spec):
    end = max(n[1] + n[2] for n in spec["notes"])
    return end * 60.0 / spec["tempo"]


# ── the map and the materials ────────────────────────────────────────────────

def read_around_chapters():
    out = {}
    for f in sorted(READ_AROUND.glob("*.json")):
        c = json.loads(f.read_text())
        out[int(c["chapter"])] = c
    return out


def quiz_set_id(course, unit):
    """As the Spanish course names its sets (spanish-1-u00-sonidos): a map check is written <set id>/<question id>."""
    return f"{course['id']}-{unit['id']}"


def as_written(quote, text):
    """The quote as the chapter has it, its bold and italic marks kept, so it is found there word for word."""
    pattern = r"[*_]*".join(re.escape(ch) if not ch.isspace() else r"\s+" for ch in quote.strip())
    m = re.search(pattern, text)
    if not m:
        raise ValueError(f"quote not in the chapter: {quote[:60]!r}")
    return m.group(0)


def guide(course, built):
    ideas = []
    for unit in course["units"]:
        qs = built[unit["id"]]["questions"]
        for idea in unit["ideas"]:
            taught = [{"book": course["id"], "chapter": unit["id"],
                       "quote": as_written(idea["quote"], built[unit["id"]]["chapter"])}]
            for ra in unit["readAround"]:
                if idea["id"] in ra.get("ideas", [i["id"] for i in unit["ideas"]]):
                    taught.append({"book": course["readAround"]["library"],
                                   "chapter": f"Chapter {ra['chapter']}: {ra['title']}", "quote": ra["quote"]})
            ideas.append({"id": idea["id"], "kind": idea["kind"], "title": idea["title"], "canDo": idea["canDo"],
                          "needs": idea.get("needs", []), "taughtIn": taught,
                          "checks": [f"{quiz_set_id(course, unit)}/{q['id']}" for q in qs if q["concept"] == idea["id"]]})
    return {"schema": "mchatai.guide/1", "id": GUIDE_ID, "course": course["id"], "title": course["title"],
            "ideas": ideas}


def material_ids(course, unit):
    """The ids a unit's day cards open: its chapter, its quiz, its songs, its read-around chapters."""
    short = unit["id"].split("-")[0]
    ids = {"chapter": f"{short}.chapter", "quiz": f"{short}.quiz"}
    for instrument in ("guitar", "piano"):
        if unit["playIt"][instrument].get("song"):
            ids[f"song.{instrument}"] = f"{short}.song.{unit['playIt'][instrument]['song']}"
    for ra in unit["readAround"]:
        ids.setdefault("readAround", f"{short}.ptt{ra['chapter']:02d}")
    return ids


def materials(course, built):
    out = []
    chapters = read_around_chapters()
    for unit in course["units"]:
        ids = [i["id"] for i in unit["ideas"]]
        short = unit["id"].split("-")[0]
        made = f"learning/courses/{course['id']}/units/{unit['id']}"
        words = len(re.sub(r"```.*?```", "", built[unit["id"]]["chapter"], flags=re.S).split())
        out.append({"id": f"{short}.chapter", "kind": "book", "title": f"Unit {unit['order']} · {unit['title']}: the chapter",
                    "where": f"source:{made}/chapter.md", "covers": ids, "role": "teaches", "level": course["level"],
                    "minutes": round(words / 200)})
        out.append({"id": f"{short}.quiz", "kind": "quiz", "title": f"Unit {unit['order']} · {unit['title']}: check yourself",
                    "where": f"source:{made}/quiz.json", "covers": ids, "role": "tests", "level": course["level"],
                    "minutes": len(built[unit["id"]]["questions"])})
        seen = set()
        for instrument in ("guitar", "piano"):
            part = unit["playIt"][instrument]
            if part.get("song") and part["song"] not in seen:
                seen.add(part["song"])
                sb = song(part["song"])
                out.append({"id": f"{short}.song.{part['song']}", "kind": "song",
                            "title": f"{sb['title']}, in LoopStar's Song Book",
                            "where": OPEN + urllib.parse.quote(SONG_LINK.format(part["song"]), safe=""),
                            "covers": ids, "role": "practises", "level": course["level"], "minutes": 10,
                            "x": {"app": "LoopStar", "instruments": [i for i in ("guitar", "piano")
                                                                     if unit["playIt"][i].get("song") == part["song"]]}})
        by_chapter = {}
        for ra in unit["readAround"]:
            # two quotes from one chapter are one chapter to listen to: one material, covering both quotes' ideas
            if ra["chapter"] in by_chapter:
                covers = by_chapter[ra["chapter"]]["covers"]
                covers += [i for i in ra.get("ideas", ids) if i not in covers]
                continue
            ch = chapters[ra["chapter"]]
            by_chapter[ra["chapter"]] = {"id": f"{short}.ptt{ra['chapter']:02d}", "kind": "audio",
                        "title": f"Play Through Time, chapter {ra['chapter']}: {ra['title']}",
                        "where": f"library:{course['readAround']['library']}?chapter={ra['chapter']}",
                        "covers": list(ra.get("ideas", ids)), "role": "teaches", "level": "general reader",
                        "minutes": round(len(ch["text"].split()) / 160)}
            out.append(by_chapter[ra["chapter"]])
        for art in unit.get("articles", []):
            out.append({"id": f"{short}.wikipedia.{art['title'].replace(' ', '_')}", "kind": "article",
                        "title": f"Wikipedia: {art['title']}",
                        "where": f"https://en.wikipedia.org/wiki/{art['title'].replace(' ', '_')}",
                        "covers": art.get("ideas", ids), "role": "teaches", "level": "reference",
                        "minutes": art.get("minutes", 10)})
    return {"schema": "mchatai.materials/1", "guide": GUIDE_ID, "materials": out}


def program(course, built):
    """The day program the cards are made from: each unit's seven days, each part with what it opens."""
    units = []
    for unit in course["units"]:
        ctx = Context(unit)
        ids = material_ids(course, unit)
        days = []
        for d in unit["days"]:
            new, review, do = (plain(expand(d[k], ctx)) for k in ("new", "review", "do"))
            if new.startswith("Check yourself"):
                opens = ids["quiz"]
            elif new.startswith("Read around this") and "readAround" in ids:
                opens = ids["readAround"]
            elif " in LoopStar" in new:
                opens = ids.get("song.guitar") or ids.get("song.piano") or ids["chapter"]
            else:
                opens = ids["chapter"]
            days.append({"day": d["day"], "new": {"text": new, "material": opens},
                         "review": {"mode": "missing" if d["day"] == 7 else "due", "text": review},
                         "do": {"text": do}})
        units.append({"id": unit["id"], "order": unit["order"], "title": unit["title"],
                      "canDo": "; ".join(plain(expand(c, ctx)) for c in unit["canDo"]),
                      "quizSet": quiz_set_id(course, unit), "days": days})
    return {"_comment": f"Made from learning/courses/{course['id']}/course.json by "
                        f"learning/courses/music-1/tools/build_music.py. Do not edit.",
            "schema": "mchatai.program/1", "id": GUIDE_ID, "course": course["id"], "title": course["title"],
            "subtitle": course["subtitle"], "units": units}


# ── main ─────────────────────────────────────────────────────────────────────

def build_unit(course, unit):
    ctx = Context(unit)
    questions = quiz_set(course, unit)
    text = chapter(course, unit, ctx, questions)
    qset = {"schema": "quiz-set.v2", "id": quiz_set_id(course, unit), "title": f"{course['title']} · Unit "
            f"{unit['order']} · {unit['title']}", "work": course["id"], "chapter": unit["id"], "grounding": "source",
            "questions": public(questions)}
    days = [{"day": d["day"], "new": plain(expand(d["new"], ctx)), "review": plain(expand(d["review"], ctx)),
             "do": plain(expand(d["do"], ctx))} for d in unit["days"]]
    return {"chapter": text, "questions": questions, "quiz": qset, "days": days,
            "sounds": sound_specs(unit, ctx), "figures": ctx.figures}


def write_unit(course, unit, built):
    folder = COURSE_DIR / "units" / unit["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "chapter.md").write_text(built["chapter"])
    (folder / "quiz.json").write_text(json.dumps(built["quiz"], ensure_ascii=False, indent=1) + "\n")
    (folder / "days.json").write_text(json.dumps(built["days"], ensure_ascii=False, indent=1) + "\n")
    (folder / "sounds.json").write_text(json.dumps(built["sounds"], ensure_ascii=False, indent=1) + "\n")
    figs = [{k: v for k, v in f.items()} for f in built["figures"]]
    (folder / "figures.json").write_text(json.dumps({"unit": unit["id"], "figures": figs}, ensure_ascii=False,
                                                    indent=1) + "\n")


def build_all(only=None):
    course = load_course()
    built = {}
    for unit in course["units"]:
        built[unit["id"]] = build_unit(course, unit)
        if only is None or unit["id"] in only:
            write_unit(course, unit, built[unit["id"]])
    if only is None:
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        (GUIDE_DIR / "guide.json").write_text(json.dumps(guide(course, built), ensure_ascii=False, indent=1) + "\n")
        (GUIDE_DIR / "materials.json").write_text(json.dumps(materials(course, built), ensure_ascii=False,
                                                             indent=1) + "\n")
        (GUIDE_DIR / "program.json").write_text(json.dumps(program(course, built), ensure_ascii=False, indent=1) + "\n")
    return course, built


def main():
    only = sys.argv[1:] or None
    course, built = build_all(only)
    for unit in course["units"]:
        if only and unit["id"] not in only:
            continue
        b = built[unit["id"]]
        words = len(re.sub(r"```.*?```", "", b["chapter"], flags=re.S).split())
        print(f"{unit['id']}: {words} words, {len(b['questions'])} questions, {len(b['sounds']['examples'])} sounds, "
              f"{len(b['figures'])} figures")


if __name__ == "__main__":
    main()
